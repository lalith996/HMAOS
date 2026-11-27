"""Create the fixed reserved-result figure from the saved report only."""

from __future__ import annotations

import json
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np

OUT = Path(__file__).resolve().parents[1] / "output/sat_cotton_reserved"
r = json.loads((OUT / "reserved_report.json").read_text())
methods = ("persistence", "cost", "query_abstain", "query_all", "near_threshold", "value_of_record")
labels = ("Persistence", "Cost rule", "Query if abstain", "Query all", "Near threshold", "Value of record")
years = ("2009_F033_CO_RSIS", "2002_F105_CO_FISE", "2003_F105_CO_FISE")
names = ("F033 · 2009", "F105 · 2002", "F105 · 2003")
colors = ("#8694a5", "#416b95", "#6f9cac", "#c3a461", "#9a88ab", "#cb5e52")

fig, ax = plt.subplots(figsize=(11.2, 5.4), dpi=160)
x = np.arange(len(years))
width = .125
for j, (method, label, color) in enumerate(zip(methods, labels, colors)):
    vals = [r["by_experiment"][year][method]["loss_per_decision"] for year in years]
    ax.bar(x + (j-2.5)*width, vals, width=.114, color=color, label=label)
ax.set_xticks(x, names)
ax.set_ylabel("Stated loss per measured plot-date (lower is better)")
ax.set_ylim(0, .72)
ax.grid(axis="y", alpha=.18)
ax.set_axisbelow(True)
ax.legend(ncol=3, loc="upper center", bbox_to_anchor=(.5, 1.17), frameon=False)
ax.set_title("Reserved cotton-site test: candidate does not beat the best simple rule", pad=46)
fig.text(.01, .01, "Simulated 10-day receipt delay; 40–120 cm subprofile alert; no intervention outcomes.", fontsize=9)
fig.tight_layout(rect=(0, .04, 1, .96))
target = OUT / "reserved_loss_by_experiment.png"
fig.savefig(target, dpi=250, bbox_inches="tight")
fig.savefig(OUT / "reserved_loss_by_experiment.svg", bbox_inches="tight")
print(target)
