"""Publication-style figures built only from saved empirical result files."""

from __future__ import annotations

import json
from pathlib import Path


def build_figures(root: Path, destination: Path) -> list[Path]:
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError as exc:
        raise RuntimeError("Install `pip install -e '.[figures]'` to generate figures") from exc
    destination.mkdir(parents=True, exist_ok=True)
    created = []

    prediction = json.loads((root / "results" / "preplant_prediction" / "preplant_benchmark.json").read_text())
    crops = sorted(prediction["results"])
    labels = [("crop_mean_prediction", "Crop mean", "#9aa6b2"),
              ("treatment_history_prediction", "Treatment history", "#176b87"),
              ("full_ridge_prediction", "Full ridge", "#de7c33"),
              ("selected_prediction", "Selected model", "#27864b")]
    fig, axes = plt.subplots(1, len(crops), figsize=(12, 3.8), constrained_layout=True)
    for axis, crop in zip(axes, crops):
        metrics = prediction["results"][crop]["mae_kg_m2"]
        axis.bar(range(len(labels)), [metrics[key] for key, _, _ in labels],
                 color=[color for _, _, color in labels])
        axis.set_title(crop.capitalize())
        axis.set_xticks(range(len(labels)), [label for _, label, _ in labels], rotation=35, ha="right")
        axis.set_ylabel("Rolling-year MAE (fresh kg/m²)")
        axis.grid(axis="y", alpha=.2)
        axis.set_axisbelow(True)
    fig.suptitle("Retrospective prediction; lower is better", fontsize=12)
    path = destination / "preplant_mae.svg"
    fig.savefig(path, bbox_inches="tight")
    created.append(path)
    fig.savefig(destination / "preplant_mae.png", dpi=200, bbox_inches="tight")
    created.append(destination / "preplant_mae.png")
    plt.close(fig)

    sunflower = json.loads((root / "results" / "sunflower_transfer" / "report.json").read_text())
    fig, axis = plt.subplots(figsize=(6.5, 3.8), constrained_layout=True)
    keys = ("every_measurement", "never")
    centers = (0, 1)
    width = .33
    axis.bar([value - width / 2 for value in centers],
             [sunflower["schedules"][key]["mae_mm"] for key in keys], width,
             label="Water twin", color="#176b87")
    axis.bar([value + width / 2 for value in centers],
             [sunflower["schedules"][key]["persistence_mae_mm"] for key in keys], width,
             label="Same-observation persistence", color="#de7c33")
    axis.set_xticks(centers, ["Every measurement", "Never update"])
    axis.set_ylabel("Sunflower measured deficit MAE (mm)")
    axis.set_title("Cross-crop retrospective transfer at the same research farm")
    axis.grid(axis="y", alpha=.2)
    axis.set_axisbelow(True)
    axis.legend()
    path = destination / "sunflower_transfer.svg"
    fig.savefig(path, bbox_inches="tight")
    created.append(path)
    fig.savefig(destination / "sunflower_transfer.png", dpi=200, bbox_inches="tight")
    created.append(destination / "sunflower_transfer.png")
    plt.close(fig)

    replay = json.loads((root / "results" / "digital_twin_replay" / "report.json").read_text())
    schedules = replay["schedules"]
    keys = ("every_measurement", "7_days", "14_days", "30_days", "never")
    fig, axis = plt.subplots(figsize=(8, 4), constrained_layout=True)
    positions = range(len(keys))
    axis.plot(positions, [schedules[key]["mae_mm"] for key in keys], "o-", label="Water twin")
    axis.plot(positions, [schedules[key]["persistence_mae_mm"] for key in keys], "s--",
              label="Same-observation persistence")
    axis.set_xticks(list(positions), ["Every\nmeasurement", "7 days", "14 days", "30 days", "Never"])
    axis.set_ylabel("2013 measured deficit MAE (mm)")
    axis.set_title("Retrospective USDA maize water-state replay")
    axis.grid(axis="y", alpha=.2)
    axis.legend()
    path = destination / "digital_twin_replay.svg"
    fig.savefig(path, bbox_inches="tight")
    created.append(path)
    fig.savefig(destination / "digital_twin_replay.png", dpi=200, bbox_inches="tight")
    created.append(destination / "digital_twin_replay.png")
    plt.close(fig)

    water = json.loads((root / "results" / "water_validation" / "water_validation.json").read_text())
    fig, axis = plt.subplots(figsize=(6.5, 3.5), constrained_layout=True)
    names = ("Persistence", "Fixed water balance", "2012-fitted balance")
    values = (water["mae_mm"]["persistence"], water["mae_mm"]["unit_coefficients"],
              water["mae_mm"]["calibrated"])
    axis.bar(names, values, color=["#9aa6b2", "#176b87", "#de7c33"])
    axis.set_ylabel("2013 measured deficit MAE (mm)")
    axis.set_title("USDA maize: 2012 calibration, 2013 validation")
    axis.tick_params(axis="x", labelrotation=20)
    axis.grid(axis="y", alpha=.2)
    axis.set_axisbelow(True)
    path = destination / "usda_water_validation.svg"
    fig.savefig(path, bbox_inches="tight")
    created.append(path)
    fig.savefig(destination / "usda_water_validation.png", dpi=200, bbox_inches="tight")
    created.append(destination / "usda_water_validation.png")
    plt.close(fig)

    audit = json.loads((root / "results" / "source_audit" / "source_audit.json").read_text())
    variables = ("ph_h2o", "nitrate_mg_kg", "ammonium_mg_kg",
                 "available_p_mg_kg", "exchangeable_k_cmol_kg", "organic_c_g_kg")
    years = sorted(audit["soil_missing_by_year"])
    values = []
    for variable in variables:
        row = []
        for year in years:
            counts = audit["soil_missing_by_year"][year][variable]
            row.append(counts["measured"] / (counts["measured"] + counts["missing"]))
        values.append(row)
    fig, axis = plt.subplots(figsize=(9, 3.5), constrained_layout=True)
    chart = axis.imshow(values, vmin=0, vmax=1, cmap="viridis", aspect="auto")
    axis.set_xticks(range(len(years)), years)
    axis.set_yticks(range(len(variables)),
                    ["pH", "Nitrate", "Ammonium", "Available P", "Exchangeable K", "Organic C"])
    axis.set_title("Proportion of recorded soil samples with a measured value")
    fig.colorbar(chart, ax=axis, label="Measured fraction")
    path = destination / "soil_measurement_coverage.svg"
    fig.savefig(path, bbox_inches="tight")
    created.append(path)
    fig.savefig(destination / "soil_measurement_coverage.png", dpi=200, bbox_inches="tight")
    created.append(destination / "soil_measurement_coverage.png")
    plt.close(fig)
    return created
