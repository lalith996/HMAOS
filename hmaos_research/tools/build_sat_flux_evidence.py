"""Build tables and scientific figures from the frozen JSON outputs."""
from collections import defaultdict
import csv
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import numpy as np
from run_sat_flux import OUT, verify

LABELS = {"persistence": "Persistence", "cost": "Cost rule", "query_abstain": "Request if abstaining",
          "query_all": "Request all", "near_threshold": "Near-threshold request", "value_of_record": "Earlier value-of-record",
          "fixed_flux": "Fixed-coefficient flux", "flux_no_abstention": "Fitted flux, no selection",
          "training_climatology": "Training frequency", "always_abstain": "Always abstain",
          "flux": "Fitted flux", "flux_online_10_45": "Selected online flux"}


def csvfile(path, rows):
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main():
    verify()
    report = json.loads((OUT/"reserved_report.json").read_text())
    dev = json.loads((OUT/"development.json").read_text())
    audit = json.loads((OUT/"independent_audit.json").read_text())
    if audit["status"] != "PASS":
        raise RuntimeError("Audit must pass before export")
    figures = OUT/"figures"
    tables = OUT/"tables"
    figures.mkdir(exist_ok=True)
    tables.mkdir(exist_ok=True)
    rows = [json.loads(s) for s in (OUT/"reserved_decisions.jsonl").read_text().splitlines()]
    selected = report["candidate"]
    exps = list(report["by_experiment"])
    plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
                         "svg.fonttype": "none", "pdf.fonttype": 42})
    def save(fig, name):
        for suffix in ("png", "svg", "pdf"):
            fig.savefig(figures/f"{name}.{suffix}", dpi=220, bbox_inches="tight", facecolor="white")
        plt.close(fig)

    csvfile(tables/"reserved_metrics.csv", [{"experiment": e, "method": m, **v}
            for e, methods in report["by_experiment"].items() for m, v in methods.items()])
    csvfile(tables/"development_metrics.csv", [{"experiment": e, "method": m, **v}
            for e, methods in dev["by_experiment"].items() for m, v in methods.items()])
    csvfile(tables/"matched_coverage.csv", [{"experiment": e, "method": m,
              "common_cases": doc["common_cases"], **p} for e, doc in report["matched_coverage"].items()
              for m, points in doc["curves"].items() for p in points])
    csvfile(tables/"cost_sensitivity.csv", [{"experiment": e, "costs": c, "method": m, **v}
          for e, configs in report["cost_sensitivity"].items() for c, methods in configs.items()
          for m, v in methods.items()])
    groups = defaultdict(list)
    for r in rows:
        groups[(r["case"]["experiment"], r["case"]["plot"], r["method"])].append(r)
    plot_table = []
    for (e, p, m), records in groups.items():
        n = len(records)
        fp = sum(r["decision"]["advice"] == 1 and r["case"]["target"] < .65 for r in records)
        fn = sum(r["decision"]["advice"] == 0 and r["case"]["target"] >= .65 for r in records)
        ab = sum(r["decision"]["advice"] is None for r in records)
        q = sum(r["decision"]["queried"] for r in records)
        plot_table.append({"experiment": e, "plot": p, "method": m, "decisions": n,
                 "false_alerts": fp, "missed_alerts": fn, "abstentions": ab,
                 "queries": q, "loss_per_decision": (2*fp+4*fn+.6*ab+.12*q)/n})
    csvfile(tables/"per_plot_metrics.csv", plot_table)

    fig, ax = plt.subplots(figsize=(12, 5))
    ax.set(xlim=(0, 12), ylim=(0, 5)); ax.axis("off")
    boxes = [(0.1, 3.1, 2.5, 1.25, "Observed archive\nSoil profiles + crop dates\nWeather + irrigation"),
             (3.1, 3.1, 2.5, 1.25, "Development only\n8 inspected experiments\n6,330 plot-dates"),
             (6.1, 3.1, 2.5, 1.25, "Freeze\nModel + thresholds\nSources + code hashes"),
             (9.1, 3.1, 2.5, 1.25, "One reserved score\n2 experiments in 2023\n683 plot-dates"),
             (0.1, .4, 3.2, 1.35, "Decision-time boundary\n10-day delayed soil observation\nOnly prior-day forcing"),
             (4.2, .4, 3.2, 1.35, "Predict and select\nAlert / no alert / abstain\n10 simple comparators"),
             (8.3, .4, 3.2, 1.35, "Audit and interpretation\nLoss, coverage, failures\nNo measured intervention effect")]
    for x, y, w, h, txt in boxes:
        ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle="round,pad=0.04",fc="#edf3f5",ec="#567386"))
        ax.text(x+w/2,y+h/2,txt,ha="center",va="center",fontsize=10,linespacing=1.7)
    for a, b, y in ((2.65,3.05,3.73),(5.65,6.05,3.73),(8.65,9.05,3.73),(3.4,4.1,1.07),(7.5,8.2,1.07)):
        ax.annotate("",xy=(b,y),xytext=(a,y),arrowprops={"arrowstyle":"->","lw":1.5})
    ax.text(6,2.4,"Retrospective alert benchmark • same research centre • simulated receipt delay",ha="center",color="#52606d")
    ax.set_title("Study design and evidence boundary",pad=15,fontsize=15)
    save(fig,"01_methodology")

    names = ["cost","query_abstain","value_of_record","fixed_flux","flux",selected]
    experiments = list(dev["by_experiment"])
    matrix = np.array([[dev["by_experiment"][e][m]["loss_per_decision"] for m in names] for e in experiments])
    fig, ax = plt.subplots(figsize=(10,6))
    im=ax.imshow(matrix, cmap="YlOrRd",vmin=0,vmax=.6)
    ax.set_xticks(range(len(names)),[LABELS[m] for m in names],rotation=23,ha="right")
    ax.set_yticks(range(len(experiments)),[e.replace("_CO_"," ") for e in experiments])
    for i in range(len(experiments)):
        for j in range(len(names)):
            ax.text(j,i,f"{matrix[i,j]:.3f}",ha="center",va="center",color="black")
    fig.colorbar(im,ax=ax,label="Stated loss per plot-date (lower is better)")
    ax.set_title("Development resampling: inspected experiments, not new validation",pad=15)
    save(fig,"02_development")

    methods = ["persistence","cost","query_abstain","query_all","near_threshold","value_of_record",
               "fixed_flux","flux_no_abstention",selected,"training_climatology","always_abstain"]
    fig, axes = plt.subplots(2,2,figsize=(12,9),sharey=True)
    for i,e in enumerate(exps):
        metrics=report["by_experiment"][e]
        for j,(key,label) in enumerate((("loss_per_decision","Stated loss / plot-date"),("coverage","Advice coverage"))):
            ax=axes[i,j]
            ax.barh(range(len(methods)),[metrics[m][key] for m in methods],
                color=["#bb4b3c" if m==selected else "#57809a" for m in methods])
            ax.set_yticks(range(len(methods)),[LABELS[m] for m in methods]); ax.invert_yaxis()
            ax.set_xlim(0,.65 if j==0 else 1.03);ax.set_xlabel(label)
            ax.set_title(e.replace("_CO_"," "))
            for k,m in enumerate(methods):
                v=metrics[m][key]
                ax.text(v+.008,k,f"{v:.3f}" if j==0 else f"{v:.1%}",va="center",fontsize=8)
    fig.suptitle("Reserved 2023 experiments: all comparators and all abstentions retained",fontsize=14)
    fig.tight_layout()
    save(fig,"03_reserved_loss_and_coverage")

    fig, axes=plt.subplots(1,2,figsize=(11,4.6))
    for ax,e in zip(axes,exps):
        doc=report["matched_coverage"][e]
        for m,pts in doc["curves"].items():
            ax.plot([p["coverage_fraction_of_common"] for p in pts],[p["error_rate"] for p in pts],marker="o",label=LABELS[m])
        ax.set_title(e.split("_CO_")[-1]+f" • {doc['common_cases']} common cases")
        ax.set_xlabel("Fraction issued among common available cases");ax.set_ylabel("Error rate among issued alerts")
        ax.set_ylim(bottom=0);ax.grid(alpha=.2);ax.legend(fontsize=8)
    fig.suptitle("Retrospective matched-coverage diagnostic • query costs excluded",fontsize=13)
    fig.tight_layout()
    save(fig,"04_matched_coverage")

    fig, axes=plt.subplots(1,2,figsize=(11,5.5))
    for ax,e in zip(axes,exps):
        configs=report["cost_sensitivity"][e]
        vals=np.array([[v["cost"]["loss"]-v[selected]["loss"],v["fixed_flux"]["loss"]-v[selected]["loss"]]
                      for v in configs.values()])
        im=ax.imshow(vals,cmap="RdBu",vmin=-.15,vmax=.15,aspect="auto")
        ax.set_yticks(range(9),[s.replace("false_alarm=2,","").replace(",",", ") for s in configs])
        ax.set_xticks((0,1),("vs cost rule","vs fixed flux"));ax.set_title(e.split("_CO_")[-1])
        for i in range(9):
            for j in range(2):ax.text(j,i,f"{vals[i,j]:+.3f}",ha="center",va="center",fontsize=9)
    fig.suptitle("Cost sensitivity: positive difference favors selected model",fontsize=13)
    fig.tight_layout(rect=(0,0,.94,1))
    cax=fig.add_axes([.95,.2,.015,.6]);fig.colorbar(im,cax=cax,label="Baseline loss − selected-model loss")
    save(fig,"05_cost_sensitivity")

    # Source-linked captions are copied alongside figures, never embedded as invented data.
    (figures/"CAPTIONS.md").write_text("""# Figure captions

All numerical figures are generated from development.json or reserved_report.json; Table CSV files provide their underlying values. Soil measurements are from USDA-ARS Maricopa, DOI 10.15482/USDA.ADC/33213621.v1. Receipt delays and costs are hypothetical study settings.

1. Study design. Eight previously inspected development experiments precede a locally hashed freeze and two later 2023 experiments at the same research centre. The 18-role HMAOS architecture is implementation context and is not a tested causal factor.
2. Development loss. Leave-one-experiment-out resampling of already inspected data. Lower is better; this figure is not an independent test. The shown methods are a readable subset; all 19 configurations are in development_metrics.csv.
3. Reserved loss and coverage. Eleven methods on identical eligible plot-dates. Red identifies the development-selected candidate. All initial missing-history abstentions are included. IRATE contains 75 positive proxy targets; TILL contains zero, so its false-negative sensitivity cannot be estimated.
4. Matched-coverage errors. Probability-ranked retrospective comparison on the common forecast-available subset (351 IRATE, 276 TILL). The ranking does not use labels; the selected coverage uses the full batch and is not a live policy. Methods can issue advice on different records at equal counts. Query costs are omitted from this diagnostic and included in primary loss. Lines summarize observed rates; they are not confidence intervals or independent-farm estimates.
5. Cost sensitivity. Frozen probability forecasts with advice reissued under each declared cost combination. Positive values mean lower selected-model loss than the named comparator. False-alert cost remains 2; missed-alert and abstention costs vary. These are utility assumptions, not money or actual crop damage. No model is retuned using these panels.
""")
    print(f"Exported five figures in PNG/SVG/PDF and five detailed CSV tables to {OUT}")


if __name__ == "__main__":
    main()
