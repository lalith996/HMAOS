"""Render descriptive figures from the audited, preserved external report."""

from __future__ import annotations

import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parents[1]
RESULT = ROOT / "results/evidence_value_external_parser_amendment"
FIGURES = RESULT / "figures"
METHODS = ("persistence", "age_one", "interval_stable", "loss_no_query", "query_every_abstention", "cev")
LABELS = ("Persistence", "Age ≤ 1 day", "90% interval", "Cost, no query", "Query every abstention", "Evidence value")
COLORS = ("#8a9ba8", "#9db2bd", "#7798a5", "#557c6b", "#d17b53", "#24658a")


def main() -> None:
    audit = json.loads((RESULT / "audit.json").read_text())
    if audit["status"] != "passed":
        raise ValueError("Run the independent accounting audit first")
    report = json.loads((RESULT / "report.json").read_text())
    FIGURES.mkdir(exist_ok=True)
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.4), constrained_layout=True)
    for ax, source in zip(axes, ("Karnataka", "Germany")):
        values = report["source_results"][source]["delay_1"]
        losses = [values[m]["mean_declared_loss_measured_dates"] for m in METHODS]
        bars = ax.barh(range(len(METHODS)), losses, color=COLORS)
        ax.set_yticks(range(len(METHODS)), LABELS)
        ax.invert_yaxis()
        ax.set_title(f"{source}: 1 extra day")
        ax.set_xlabel("Declared loss per measured date ↓")
        ax.grid(axis="x", alpha=.2)
        ax.set_axisbelow(True)
        ax.set_xlim(0, max(losses) * 1.16)
        for bar, loss in zip(bars, losses):
            ax.text(loss + max(losses) * .015, bar.get_y() + bar.get_height() / 2, f"{loss:.4f}", va="center", fontsize=8)
    fig.suptitle("Public-data advisory comparison (parser amendment disclosed)", fontsize=12)
    fig.savefig(FIGURES / "primary_loss_by_source.png", dpi=200)
    plt.close(fig)

    rows = list(csv.DictReader((RESULT / "primary_by_year.csv").open()))
    fig, axes = plt.subplots(1, 2, figsize=(10, 4), constrained_layout=True)
    for ax, source in zip(axes, ("Karnataka", "Germany")):
        years = sorted({r["year"] for r in rows if r["source"] == source})
        for method, label, color in (("cev", "Evidence value", COLORS[-1]),
                                     ("query_every_abstention", "Query every abstention", COLORS[-2]),
                                     ("loss_no_query", "Cost, no query", COLORS[-3])):
            losses = []
            for year in years:
                selected = [r for r in rows if r["source"] == source and r["year"] == year and r["method"] == method and r["measured_targets"] != "0"]
                n = sum(int(r["measured_targets"]) for r in selected)
                losses.append(sum(float(r["declared_loss_per_measured_date"]) * int(r["measured_targets"]) for r in selected) / n if n else float("nan"))
            ax.plot(years, losses, marker="o", label=label, color=color)
        ax.set_title(source)
        ax.set_ylabel("Declared loss per measured date ↓")
        ax.set_xlabel("Evaluation year")
        ax.grid(alpha=.2)
        ax.legend(fontsize=7)
    fig.suptitle("Descriptive year breakdown; repeated dates within each site", fontsize=11)
    fig.savefig(FIGURES / "primary_loss_by_year.png", dpi=200)
    plt.close(fig)
    print(FIGURES)


if __name__ == "__main__":
    main()
