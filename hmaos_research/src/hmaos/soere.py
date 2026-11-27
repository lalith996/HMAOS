"""Read measured SOERE-PRO Sénégal workbooks without fabricating missing values."""

from __future__ import annotations

from collections import defaultdict
from datetime import date, datetime
import json
import math
from pathlib import Path
from typing import Any

from .sources import SOERE_DOI, SOERE_FILE_IDS, sha256


def _number(value: Any) -> float | None:
    if value is None or isinstance(value, bool) or str(value).strip().upper() in {"", "NA", "NAN"}:
        return None
    try:
        result = float(value)
        return result if math.isfinite(result) else None
    except (ValueError, TypeError):
        return None


def _date(value: Any) -> str | None:
    return value.date().isoformat() if isinstance(value, datetime) else (value.isoformat() if isinstance(value, date) else None)


def _records(path: Path, sheet: str):
    try:
        import openpyxl
    except ImportError as exc:
        raise RuntimeError("Install the package with `pip install -e .` to read source workbooks") from exc
    workbook = openpyxl.load_workbook(path, read_only=True, data_only=True)
    try:
        rows = workbook[sheet].values
        headers = [str(value).strip() if value is not None else "" for value in next(rows)]
        for cells in rows:
            record = dict(zip(headers, cells))
            if (record.get("Year") is not None and
                    (record.get("Plot") is not None or sheet in {"data_AMOUNT", "data_MANAGEMENT"})):
                yield record
    finally:
        workbook.close()


def _path(directory: Path, role: str) -> Path:
    result = directory / SOERE_FILE_IDS[role][1]
    if not result.exists():
        raise FileNotFoundError(f"Missing {result}; run `hmaos download-soere`")
    return result


def soil_observations(directory: Path) -> list[dict]:
    output = []
    for row in _records(_path(directory, "soil"), "data_SOIL"):
        depth = str(row["Depth_soil"])
        if depth not in {"0_10", "10_20", "0_20", "20_40", "40_60"}:
            continue
        depth_cm = [int(part) for part in depth.split("_")]
        output.append({
            "year": int(row["Year"]), "cycle": str(row["Cycle"]),
            "treatment": str(row["Treatment"]), "plot": str(row["Plot"]),
            "date": _date(row["Date_sampling"]), "depth_cm": depth_cm,
            "ph_h2o": _number(row["pH_H2O"]),
            "nitrate_mg_kg": _number(row["N_NO3"]),
            "ammonium_mg_kg": _number(row["N_NH4"]),
            "available_p_mg_kg": _number(row["P_avail"]),
            "exchangeable_k_cmol_kg": _number(row["K_exch"]),
            "organic_c_g_kg": _number(row["C_org"]),
            "source": SOERE_DOI, "kind": "measured_plot_sample",
        })
    return output


def fertilizer_observations(directory: Path) -> list[dict]:
    output = []
    for row in _records(_path(directory, "fertilization"), "data_AMOUNT"):
        output.append({"year": int(row["Year"]), "cycle": str(row["Cycle"]),
                       "crop": str(row["Crop"]).strip().lower(), "treatment": str(row["Treatment"]),
                       "type": str(row["Fertilizer_type"]),
                       "organic_amount_raw": _number(row["Amount_applied_OWP"]),
                       "chemical_10_10_20_raw": _number(row["Amount_applied_chem_10_10_20"]),
                       "urea_raw": _number(row["Amount_applied_chem_urea"]),
                       "k2so4_raw": _number(row["Amount_applied_chem_K2SO4"]),
                       "source": SOERE_DOI, "kind": "recorded_application"})
    return output


def management_observations(directory: Path) -> list[dict]:
    output = []
    for row in _records(_path(directory, "management"), "data_MANAGEMENT"):
        output.append({"year": int(row["Year"]), "cycle": str(row["Cycle"]),
                       "crop": str(row["Crop"]).strip().lower(),
                       "sowing_date": _date(row["Date_sowing"]),
                       "harvest_date": _date(row["Harvest_date"]),
                       "source": SOERE_DOI, "kind": "recorded_management_schedule"})
    return output


def harvest_observations(directory: Path) -> list[dict]:
    """Aggregate recorded mass by plot, crop, and cycle. No area normalization is assumed."""
    specs = [
        ("tomato", "data_TOMATO_harvest", ["Cat1_tot_weight", "Cat2_weight", "Cat3_weight", "Cat4_weight", "Cat5_weight"], 5),
        ("lettuce", "data_LETTUCE_harvest ", ["Tot_weight_lettuce"], 6),
        ("carrot", "data_CARROT_harvest", ["Tot_weight_carrots"], 6),
    ]
    aggregate: dict[tuple, dict] = {}
    for crop, sheet, mass_columns, expected_rows in specs:
        for row in _records(_path(directory, crop), sheet):
            key = (crop, int(row["Year"]), str(row["Cycle"]), str(row["Treatment"]), str(row["Plot"]))
            item = aggregate.setdefault(key, {"crop": crop, "year": key[1], "cycle": key[2],
                                              "treatment": key[3], "plot": key[4], "mass_kg": 0.0,
                                              "observed_rows": 0, "missing_rows": 0,
                                              "first_harvest": None, "last_harvest": None,
                                              "expected_rows": expected_rows})
            values = [_number(row.get(column)) for column in mass_columns]
            if any(value is None for value in values):
                item["missing_rows"] += 1
                continue
            item["mass_kg"] += sum(values)
            item["observed_rows"] += 1
            when = _date(row.get("Date_harvest"))
            if when:
                item["first_harvest"] = min(filter(None, (item["first_harvest"], when)), default=when)
                item["last_harvest"] = max(filter(None, (item["last_harvest"], when)), default=when)
    results = []
    management_year = {(row["cycle"], row["crop"]): row["year"]
                       for row in management_observations(directory)}
    for item in aggregate.values():
        source_year = item["year"]
        documented_year = management_year.get((item["cycle"], item["crop"]), source_year)
        item["recorded_year"] = source_year
        item["year"] = documented_year
        item["year_discrepancy"] = source_year != documented_year
        item["year_rule"] = "analysis year from management cycle; source harvest year retained"
        item["complete_record"] = (item["observed_rows"] == item["expected_rows"]
                                   and item["missing_rows"] == 0)
        # Each plot contains six 8 m² cropped beds. Tomato harvests are plot-level;
        # lettuce/carrot masses are summed across all six beds.
        item["cropped_area_m2"] = 48
        item["fresh_yield_kg_m2"] = item["mass_kg"] / 48 if item["complete_record"] else None
        item["source"] = SOERE_DOI
        item["kind"] = "measured_fresh_harvest; derived_kg_m2_over_48m2_cropped_beds"
        results.append(item)
    return sorted(results, key=lambda row: (row["crop"], row["year"], row["cycle"], row["plot"]))


def export_observations(directory: Path, destination: Path) -> dict:
    destination.mkdir(parents=True, exist_ok=True)
    tables = {"soil": soil_observations(directory), "fertilization": fertilizer_observations(directory),
              "management": management_observations(directory),
              "harvest": harvest_observations(directory)}
    for name, rows in tables.items():
        with (destination / f"{name}.jsonl").open("w") as stream:
            for row in rows:
                stream.write(json.dumps(row, sort_keys=True) + "\n")
    summary = {"source_doi": SOERE_DOI,
               "raw_sha256": {role: sha256(_path(directory, role)) for role in SOERE_FILE_IDS},
               "rows": {name: len(rows) for name, rows in tables.items()},
               "complete_harvest_records": sum(row["complete_record"] for row in tables["harvest"]),
               "excluded_incomplete_harvest_records": sum(not row["complete_record"] for row in tables["harvest"]),
               "harvest_year_discrepancies": sum(row["year_discrepancy"] for row in tables["harvest"]),
               "note": "Plot observations; no 1 m2 measurements or historic agent decisions."}
    (destination / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    return summary
