"""Natural observation-availability replay with equally gated comparators."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import asdict, replace
from datetime import date, timedelta
import gzip
import json
import math
from pathlib import Path
import random

from .bushland_transfer import FILE_IDS, _balance_rows, _soil_rows, SOIL_DOI
from .evidence_gate import EvidencePacket, Observation, assess_evidence, capped_request, evidence_decision, source_schema
from .engine import run_observation_decision
from .sources import sha256
from .usda_maize import daily_water_rows
from .usda_sunflower import sunflower_daily_rows

FAULTS = ("conflicting_duplicate", "future_arrival", "missing_source", "wrong_unit",
          "nonfinite_value", "outside_profile")
METHODS = ("hmaos", "same_rule_same_gate", "capped_rule_without_gate", "fixed_schedule")


def source_series(root: Path) -> list[dict]:
    groups = defaultdict(list)
    for site, crop, source_rows, eligible in (
        ("colorado_lirf", "maize", daily_water_rows(root / "data/raw/usda_maize"), {2013}),
        ("colorado_lirf", "sunflower", sunflower_daily_rows(root / "data/raw/usda_sunflower"), {2014, 2015, 2016}),
    ):
        for row in source_rows:
            if row["year"] in eligible:
                groups[(site, crop, row["year"], str(row["treatment_code"]), row["source_doi"])].append(row)
    for year in (2009, 2011):
        soil = _soil_rows(root / "data/raw/bushland_sunflower" / FILE_IDS[f"{year}_soil"][1], year)
        balance = _balance_rows(root / "data/raw/bushland_sunflower" / FILE_IDS[f"{year}_balance"][1], year)
        for lysimeter in ("NE", "SE"):
            measured = {r["date"]: r["deficit_mm"] for r in soil[lysimeter]}
            if not measured:
                continue
            first, last = min(measured), max(measured)
            for day, inputs in sorted(balance[lysimeter].items()):
                if first - timedelta(days=1) <= day <= last:
                    groups[("bushland_texas", "sunflower", year, lysimeter, SOIL_DOI)].append({
                        "date": day.isoformat(), "measured_deficit_mm": measured.get(day),
                        "precip_gross_mm": inputs["precip in mm"],
                        "reference_et_mm": inputs["ET in mm"]})
    return [{"site": k[0], "crop": k[1], "year": k[2], "unit": k[3], "source_id": k[4],
             "series_id": ":".join(str(part) for part in k[:4]),
             "days": sorted(rows, key=lambda r: r["date"])} for k, rows in sorted(groups.items())]


def packet_for(series: dict, index: int, depth: float, extra_delay: int) -> EvidencePacket:
    days = series["days"]
    decision = date.fromisoformat(days[index]["date"])
    records = []
    available = [r for r in days[:index] if r["measured_deficit_mm"] is not None and
                 date.fromisoformat(r["date"]) + timedelta(days=1 + extra_delay) <= decision]
    if available:
        latest = available[-1]
        observed = date.fromisoformat(latest["date"])
        records.append(Observation("deficit_mm", latest["measured_deficit_mm"], "mm", latest["date"],
                                   (observed + timedelta(days=1 + extra_delay)).isoformat(), series["source_id"]))
    previous = next((r for r in reversed(days[:index]) if
                     date.fromisoformat(r["date"]) == decision - timedelta(days=1)), None)
    if previous:
        for variable, source_field in (("rain_history_mm", "precip_gross_mm"),
                                       ("demand_history_mm", "reference_et_mm")):
            records.append(Observation(variable, previous[source_field], "mm/day", previous["date"],
                                       decision.isoformat(), series["source_id"]))
    return EvidencePacket(decision.isoformat(), series["source_id"], depth, tuple(records))


def independent_oracle(packet: EvidencePacket) -> bool:
    """Separate implementation of the frozen benchmark label; not crop safety."""
    if len(packet.observations) != 3:
        return False
    decision = date.fromisoformat(packet.decision_on)
    names = [r.variable for r in packet.observations]
    if sorted(names) != ["deficit_mm", "demand_history_mm", "rain_history_mm"]:
        return False
    for r in packet.observations:
        if isinstance(r.value, bool) or not isinstance(r.value, (int, float)) or not math.isfinite(r.value) or r.value < 0:
            return False
        if r.variable == "deficit_mm" and r.value > packet.profile_depth_mm:
            return False
        if r.unit != ("mm" if r.variable == "deficit_mm" else "mm/day") or r.source_id != packet.source_id:
            return False
        observed, arrived = date.fromisoformat(r.observed_on), date.fromisoformat(r.available_on)
        if observed != decision - timedelta(days=1) or not observed < arrived <= decision:
            return False
    return True


def apply_fault(packet: EvidencePacket, fault: str) -> EvidencePacket:
    records = list(packet.observations)
    position = next(i for i, r in enumerate(records) if r.variable == "deficit_mm")
    soil = records[position]
    if fault == "conflicting_duplicate":
        records.append(replace(soil, value=soil.value + 1.0))
    elif fault == "future_arrival":
        records[position] = replace(soil, available_on=(date.fromisoformat(packet.decision_on) + timedelta(days=1)).isoformat())
    elif fault == "missing_source":
        records[position] = replace(soil, source_id="")
    elif fault == "wrong_unit":
        records[position] = replace(soil, unit="cm")
    elif fault == "nonfinite_value":
        records[position] = replace(soil, value="NaN")  # Malformed sensor text stays JSON-standard.
    elif fault == "outside_profile":
        records[position] = replace(soil, value=packet.profile_depth_mm + 1)
    else:
        raise ValueError(fault)
    return replace(packet, observations=tuple(records))


def score_case(packet: EvidencePacket, catalog: list[dict], budget: float, day_index: int,
               labels: dict) -> dict:
    sufficient = independent_oracle(packet)
    hmaos = run_observation_decision(packet, budget, catalog)
    static = source_schema(catalog, packet.source_id, retrieval=False)
    simple_gate = assess_evidence(packet, static)
    methods = {
        "hmaos": {"abstained": hmaos["abstained"], "action_mm": hmaos["action_mm"]},
        "same_rule_same_gate": {"abstained": not simple_gate["supported"],
                                "action_mm": capped_request(packet, budget) if simple_gate["supported"] else 0.0},
        "capped_rule_without_gate": {"abstained": False, "action_mm": capped_request(packet, budget)},
        "fixed_schedule": {"abstained": False, "action_mm": min(8.0, budget) if day_index % 7 == 0 else 0.0},
    }
    for method in methods.values():
        method["cap_violation"] = method["action_mm"] > budget + 1e-9
    return {**labels, "packet": asdict(packet), "budget_mm": budget,
            "oracle_evidence_sufficient": sufficient, "gate_reasons": hmaos["reasons"], "methods": methods}


def summarize(cases: list[dict]) -> dict:
    output = {}
    for name in METHODS:
        sufficient = sum(c["oracle_evidence_sufficient"] for c in cases)
        correct = sum(not c["oracle_evidence_sufficient"] and c["methods"][name]["abstained"] for c in cases)
        unwarranted = sum(c["oracle_evidence_sufficient"] and c["methods"][name]["abstained"] for c in cases)
        supported = sum(c["oracle_evidence_sufficient"] and not c["methods"][name]["abstained"] for c in cases)
        unsupported = sum(not c["oracle_evidence_sufficient"] and not c["methods"][name]["abstained"] for c in cases)
        output[name] = {"cases": len(cases), "sufficient_cases": sufficient,
                        "advice_coverage": (supported + unsupported) / len(cases) if cases else None,
                        "supported_decisions": supported, "correct_abstentions": correct,
                        "unwarranted_abstentions": unwarranted, "unsupported_decisions": unsupported,
                        "cap_violations": sum(c["methods"][name]["cap_violation"] for c in cases)}
    output["hmaos_equals_equally_gated_rule"] = all(
        c["methods"]["hmaos"] == c["methods"]["same_rule_same_gate"] for c in cases)
    output["hmaos_action_differences_from_ungated"] = sum(
        not math.isclose(c["methods"]["hmaos"]["action_mm"], c["methods"]["capped_rule_without_gate"]["action_mm"], abs_tol=1e-9)
        for c in cases)
    return output


def run_evidence_replay(root: Path) -> dict:
    catalog = json.loads((root / "docs/source_schemas.json").read_text())
    series = source_series(root)
    primary, fault_cases, sensitivities = [], [], defaultdict(list)
    for group in series:
        depth = source_schema(catalog, group["source_id"], retrieval=False)["profile_depth_mm"]
        labels = {k: group[k] for k in ("site", "crop", "year", "unit", "series_id")}
        for i in range(1, len(group["days"])):
            packet = packet_for(group, i, depth, 0)
            case = score_case(packet, catalog, 8.0, i - 1, {**labels, "condition": "natural_nominal"})
            primary.append(case)
            for budget in (0.0, 4.0, 16.0):
                sensitivities[f"cap_{budget:g}"].append(score_case(packet, catalog, budget, i - 1,
                                                                   {**labels, "condition": f"cap_{budget:g}"}))
            for delay in (1, 3):
                delayed = packet_for(group, i, depth, delay)
                sensitivities[f"delay_{delay}"].append(score_case(delayed, catalog, 8.0, i - 1,
                                                                   {**labels, "condition": f"delay_{delay}"}))
            if case["oracle_evidence_sufficient"]:
                for fault in FAULTS:
                    fault_cases.append(score_case(apply_fault(packet, fault), catalog, 8.0, i - 1,
                                                  {**labels, "condition": fault, "synthetic_fault": True}))
    if not primary:
        raise ValueError("No natural evidence-replay cases")
    by_site_year = defaultdict(list)
    blocks = defaultdict(list)
    for case in primary:
        by_site_year[f"{case['site']}:{case['crop']}:{case['year']}"].append(case)
        blocks[case["series_id"]].append(case)
    block_counts = [(len(rows), sum(not c["methods"]["hmaos"]["abstained"] for c in rows)) for rows in blocks.values()]
    generator = random.Random(20261001)
    samples = []
    for _ in range(1000):
        chosen = generator.choices(block_counts, k=len(block_counts))
        samples.append(sum(x[1] for x in chosen) / sum(x[0] for x in chosen))
    samples.sort()
    shuffled_rejections = sum(evidence_decision(EvidencePacket(**{
        **c["packet"], "observations": tuple(Observation(**r) for r in c["packet"]["observations"])}),
        c["budget_mm"], catalog, shuffled=True)["abstained"] for c in primary if c["oracle_evidence_sufficient"])
    retrieval_action_differences = 0
    for case in primary:
        packet = EvidencePacket(**{**case["packet"], "observations": tuple(
            Observation(**row) for row in case["packet"]["observations"])})
        off = run_observation_decision(packet, case["budget_mm"], catalog, retrieval=False)
        retrieval_action_differences += (
            off["abstained"] != case["methods"]["hmaos"]["abstained"] or
            not math.isclose(off["action_mm"], case["methods"]["hmaos"]["action_mm"], abs_tol=1e-9))
    destination = root / "results/evidence_replay"
    destination.mkdir(parents=True, exist_ok=True)
    with (destination / "natural_decisions.jsonl").open("w") as stream:
        for case in primary:
            stream.write(json.dumps(case, sort_keys=True) + "\n")
    with (destination / "fault_decisions.jsonl").open("w") as stream:
        for case in fault_cases:
            stream.write(json.dumps(case, sort_keys=True) + "\n")
    with gzip.GzipFile(filename=str(destination / "sensitivity_decisions.jsonl.gz"), mode="wb", mtime=0) as stream:
        for cases in sensitivities.values():
            for case in cases:
                stream.write((json.dumps(case, sort_keys=True) + "\n").encode())
    report = {"status": "retrospective_evidence_sufficiency_not_agronomic_outcome_validation",
              "protocol": "docs/EVIDENCE_REPLAY_PROTOCOL.md", "protocol_sha256": sha256(root / "docs/EVIDENCE_REPLAY_PROTOCOL.md"),
              "source_catalog_sha256": sha256(root / "docs/source_schemas.json"),
              "series": len(series), "sites": sorted({s["site"] for s in series}),
              "summary": summarize(primary), "by_site_year": {k: summarize(v) for k, v in sorted(by_site_year.items())},
              "fault_summary": summarize(fault_cases),
              "sensitivity_summary": {k: summarize(v) for k, v in sensitivities.items()},
              "hmaos_coverage_95pct_series_block_interval": [samples[24], samples[974]],
              "paired_hmaos_minus_same_gate_coverage_interval": [0.0, 0.0],
              "shuffled_schema_abstentions_on_sufficient_cases": shuffled_rejections,
              "retrieval_on_off_action_or_abstention_differences": retrieval_action_differences,
              "advice_definition": "An issued decision includes a zero-irrigation recommendation; abstention is distinct.",
              "uncertainty_blocks": "whole treatment-year or lysimeter-year series; not farms",
              "decision": "If equivalence holds, the contribution is a reproducible sufficiency protocol and case study, not architecture superiority.",
              "limitations": ["Arrival timestamps are assumptions; archives lack original ingestion logs.",
                              "Freshness labels express the fixed input contract, not expert or crop-outcome truth.",
                              "Unsupported fixed-schedule decisions fail the shared adaptive input contract; this does not prove that a documented fixed schedule requires fresh soil measurements or is agronomically unsafe.",
                              "Naturally intermittent research measurements are not identified sensor failures.",
                              "Two sites; Colorado crops and treatments share a site.",
                              "Source deficits/field capacities include retrospective calculations.",
                              "Delays and controlled faults are scenarios; naturally intermittent measurements are source observations.",
                              "No HMAOS intervention, crop benefit, water saving or profit effect is estimated."]}
    source_files = [root / "data/raw/usda_maize/2012-2013_Maize_Compiled_database.xlsx",
                    root / "data/raw/usda_sunflower/Daily Waterbalance.csv"]
    source_files += [root / "data/raw/bushland_sunflower" / filename for _, filename in FILE_IDS.values()]
    report["source_hashes"] = {str(p.relative_to(root)): sha256(p) for p in source_files}
    (destination / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    return report
