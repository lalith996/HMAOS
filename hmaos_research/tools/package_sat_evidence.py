"""Assemble a local reviewer-inspection package; does not publish or submit."""
from datetime import datetime, timezone
import hashlib
import html
import importlib.metadata
import json
from pathlib import Path
import platform
import zipfile
from run_sat_flux import BASE, OUT, RAW, DEV, RESERVED, SOURCE, raw_paths, sha, write, verify


def main():
    verify()
    report=json.loads((OUT/"reserved_report.json").read_text())
    dev=json.loads((OUT/"development.json").read_text())
    for file in ("independent_audit.json","replication.json","service_verification.json"):
        if json.loads((OUT/file).read_text())["status"]!="PASS":
            raise RuntimeError(f"Required evidence check failed: {file}")
    selected=report["candidate"]
    lines=[]
    for e,c in report["primary_comparison"].items():
        m=report["by_experiment"][e][selected]
        lines.append(f"| {e.split('_CO_')[-1]} | {m['decisions']} | {m['positive_targets']} | {m['loss_per_decision']:.4f} | {c['best_baseline']} ({c['best_baseline_loss']:.4f}) | {m['coverage']:.1%} | Failed |")
    review=f"""# HMAOS: SAT project and evidence review

Date: 22 October 2026. The reproducibility package is ready for technical inspection and development of a **narrow retrospective benchmark paper**. A claim of superior HMAOS advice or farm outcomes is unsupported. This is not a declaration of SAT submission readiness or acceptance.

## Completed in this stage

- Completed weather/irrigation model development on **6,330 plot-dates in eight already-inspected experiments**. Retained 19 configurations, including rejected request corrections and blend weights.
- Selected `{selected}` among four candidate configurations using equal-experiment development loss. Its development mean loss was {dev['equal_experiment_mean_loss'][selected]:.4f}; the simple fixed-coefficient comparator achieved {dev['equal_experiment_mean_loss']['fixed_flux']:.4f}. These are development figures, not independent validation.
- Froze the method, sources, thresholds, costs and primary failure rule before acquiring two unused 2023 soil-profile experiments. No tuning followed their results.
- Scored **683 unique plot-dates and 7,513 method-decisions**, using ten comparators. Audited all saved losses, common targets, delayed feedback and frozen hashes with zero violations.
- Refit the frozen model from raw development files and reproduced all 22 method/experiment metric sets. The comparison is a reproducibility check, not a new test.
- Added a separate immutable evidence interface and target-free advice service. The evaluator alone holds the current target. All 683 candidate decisions matched the frozen implementation within the stated numerical tolerance.
- The full project suite passed **103 tests**. The portable cotton package includes 12 focused tests; it does not claim to contain the entire research repository.
- Exported five figures in PNG/SVG/PDF, five detailed CSV tables, individual decisions, cost sensitivity, matched-coverage curves and a documented source screen. No manuscript or old test was rewritten.
- Extracted the local ZIP into a clean temporary folder and successfully ran its complete reproduction workflow and 12 focused tests. This used existing installed Python dependencies; a fresh dependency installation on another machine has not been tested.

## New reserved results

Lower loss is better. Loss weights are declared assumptions, not money. Success required at least 0.02 lower loss than the best comparator in **each** experiment.

| 2023 experiment | Plot-dates | Positive proxy targets | Candidate loss | Best comparator and loss | Candidate coverage | Criterion |
|---|---:|---:|---:|---|---:|---|
{chr(10).join(lines)}

IRATE compares almost equal coverage: the candidate issued advice on 285/383 cases and made nine false alerts; request-if-abstaining issued advice on 284/383 and made three false alerts, with 12 requests. Neither missed a positive target among issued advice. The candidate's additional errors outweighed its saved request costs under the primary weights.

TILL contains **no positive targets**. Persistence made no classification errors and abstained only on 24 initial missing-history cases. The candidate made seven false alerts and abstained on 78 cases. This identifies an unnecessary-alert/abstention failure in this observed regime; it cannot estimate detection sensitivity for drought or crop stress.

The secondary cost analysis changes some rankings. These panels remain sensitivity results; they do not replace the failed primary criterion. Matched-coverage curves are retrospective diagnostics, not operating guarantees. Both reserved experiments share Maricopa, a field identifier and 2023 weather, so their records are correlated and do not constitute 683 independent farms.

## What the architecture change accomplishes

The new service separates received evidence, inference, proxy alerts, source identity and evaluation. It rejects unavailable or invalid evidence, duplicated feedback, incomplete forcing and live-irrigation mode. Explicit method selection prevents a hidden switch to whichever method won the test. The original 18-role architecture remains implementation context; its contribution has not been established.

See [architecture](SAT_ARCHITECTURE_20261022.md), [frozen protocol](SAT_FLUX_PROTOCOL_20261022.md) and [paper claim/source map](SAT_PAPER_CLAIM_MAP_20261022.md).

## What still prevents a confident SAT recommendation

1. **Scientific contribution:** the new method failed the stated comparison. A transparent failure-mode benchmark can be scientifically useful, but its novelty and practical importance still need a convincing paper-level argument. More architectural complexity is not evidence of benefit.
2. **Agronomic endpoint:** 0.65 is extrapolated to a fixed 40–120 cm subprofile. It is not a validated crop-stress or whole-root-zone decision threshold. The paper must retain “proxy alert”, or a future study must independently justify a stronger endpoint before testing it.
3. **External and operational validity:** the new tests share one centre and year; receipt delay, instantaneous requests, prior-day management access and costs are assumed. A compatible different-region dataset or actual receipt logs would strengthen the corresponding claims. The screened Texas calendar provides irrigation dates but lacks amounts; this does not prove amounts are unavailable elsewhere.
4. **Submission completion:** the current release supplies project evidence, not a rewritten SAT manuscript. The old IPA drafts contain different studies. A focused benchmark manuscript needs a fresh sentence-level claim/reference audit, author-approved declarations and a permanent code/data release before submission.

No field trial is required to honestly report these retrospective measurements and software checks. Measured yield, delivered irrigation, water savings or profit improvements require different evidence. Neither software repairs nor a journal change can manufacture that evidence.

## Files to inspect

- `output/sat_flux_20261022/reserved_report.json`: source of all new primary results.
- `output/sat_flux_20261022/figures/`: five figures and explicit captions.
- `output/sat_flux_20261022/tables/`: method/experiment, per-plot, development, sensitivity and matched-coverage tables.
- `output/sat_flux_20261022/independent_audit.json`, `replication.json`, `service_verification.json`: checks and their limits.
- `output/sat_cotton_reserved/`: earlier failed cotton test retained for transparency.
- `scripts/reproduce_sat_flux.sh`: verify, reproduce, audit, test and regenerate figures without replacing the original reserved result.
"""
    (BASE/"docs/SAT_PROJECT_REVIEW_20261022.md").write_text(review)
    readme="""# HMAOS SAT evidence package

This local package supports inspection of a retrospective cotton proxy-alert benchmark. **The tested candidate failed both new reserved comparisons.** It is not a successful irrigation-controller or yield-improvement paper, and SAT acceptance is not established.

Start with `docs/SAT_PROJECT_REVIEW_20261022.md`. The archive includes the focused cotton software, source records, frozen model, decisions, audits, tables and five figures, plus the previous failed cotton test. It does not include the full older HMAOS manuscript or every project module.

## Reproduce

Create a Python environment, install `requirements-cotton.txt`, and run:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-cotton.txt
sh scripts/reproduce_sat_flux.sh
```

Python 3.14.7 was used locally; the model source uses Python 3.10+ syntax. Exact installed package versions are recorded, but other platforms have not been tested. `HMAOS_PYTHON` can select another interpreter. The reproduction script uses packaged raw files and does not need a fresh download. It verifies the freeze and repeats calculations on already consumed data; it is not a new independent experiment. Never remove the unblinding marker or relabel replication as untouched validation.

The data are the USDA-ARS Maricopa archive (DOI 10.15482/USDA.ADC/33213621.v1), identified as CC0 in its source record. Retain attribution. The screened Bushland calendar is DOI 10.15482/USDA.ADC/1529368. No code license has been newly assigned and no public release DOI has been created; authors should choose those before public distribution. This ZIP is for local review and reproducibility preparation.

`PACKAGE_MANIFEST.json` lists SHA-256 hashes. The model's `freeze.json` protects pre-test inputs; `reserved_report.json` also hashes the test inputs and saved decisions. Scientific claim limits are in `docs/SAT_PAPER_CLAIM_MAP_20261022.md`.
"""
    (OUT/"PACKAGE_README.md").write_text(readme)
    versions={p:importlib.metadata.version(p) for p in ("numpy","matplotlib","requests","remotezip")}
    write(OUT/"environment.json",{"python":platform.python_version(),"platform":platform.platform(),"packages":versions})
    (OUT/"requirements-cotton.txt").write_text("\n".join(f"{p}=={v}" for p,v in versions.items())+"\n")
    figure_names=[p.name for p in sorted((OUT/"figures").glob("*.png"))]
    cards="".join(f'<figure><img src="figures/{html.escape(n)}" alt="{html.escape(n)}"><figcaption>{html.escape(n)}</figcaption></figure>' for n in figure_names)
    (OUT/"index.html").write_text(f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>HMAOS evidence review</title><style>body{{font:17px/1.6 system-ui;background:#f5f6f7;color:#1d2a31;max-width:1100px;margin:40px auto;padding:0 24px}}h1{{font-size:36px}}.status{{border-left:5px solid #b64c3e;background:#fff;padding:20px}}figure{{margin:32px 0;background:white;padding:16px}}img{{width:100%;height:auto}}a{{color:#1c607b}}figcaption{{font-size:13px;color:#52616b}}</style><h1>HMAOS · SAT evidence review</h1><p>22 October 2026 · Public-data retrospective benchmark</p><div class="status"><strong>Scientific result: the selected model failed both reserved comparisons.</strong><p>103 project tests passed. The saved arithmetic audit passed. The revised target-free service reproduced all 683 candidate decisions. These checks establish reproducibility; they do not establish superior farming advice.</p></div><p><a href="../../docs/SAT_PROJECT_REVIEW_20261022.md">Full readiness review</a> · <a href="../../docs/SAT_ARCHITECTURE_20261022.md">Architecture</a> · <a href="../../docs/SAT_PAPER_CLAIM_MAP_20261022.md">Paper claim and source map</a> · <a href="tables/reserved_metrics.csv">Full result table</a> · <a href="figures/CAPTIONS.md">Figure captions</a></p>{cards}</html>''')
    extra=["src/hmaos/__init__.py","src/hmaos/cotton_advisory_service.py",
        "tests/test_cotton_decision.py","tests/test_cotton_advisory_service.py",
        "tools/audit_sat_flux.py","tools/build_sat_flux_evidence.py","tools/replicate_sat_flux.py",
        "tools/verify_sat_service.py","tools/package_sat_evidence.py","scripts/reproduce_sat_flux.sh",
        "tools/run_cotton_reserved.py","tools/acquire_cotton_archive.py","tools/audit_cotton_reserved.py","tools/plot_cotton_reserved.py",
        "docs/SAT_COTTON_RESERVED_PROTOCOL.md","docs/SAT_COTTON_RESERVED_REVIEW_20261017.md",
        "docs/SAT_ARCHITECTURE_20261022.md","docs/SAT_PROJECT_REVIEW_20261022.md","docs/SAT_PAPER_CLAIM_MAP_20261022.md"]
    paths=set([BASE/p for p in (*SOURCE,*extra)] + raw_paths((*DEV,*RESERVED)) +
         [RAW/"geojson/Weather/AZMET_Maricopa_station.geojson"])
    paths.update(p for p in OUT.rglob("*") if p.is_file() and p.suffix!=".zip" and p.name not in {"PACKAGE_MANIFEST.json","package_check.json"})
    paths.update(p for p in (BASE/"output/sat_cotton_reserved").rglob("*") if p.is_file())
    paths.update(p for p in (BASE/"data/raw/sat_external_screen_20261022").glob("*") if p.is_file())
    mapping={str(p.relative_to(BASE)):p for p in paths}
    mapping["README.md"]=OUT/"PACKAGE_README.md"
    mapping["requirements-cotton.txt"]=OUT/"requirements-cotton.txt"
    manifest={"created_utc":datetime.now(timezone.utc).isoformat(),
              "scope":"Focused cotton evidence package; local review, no publication or submission",
              "sha256":{name:sha(p) for name,p in sorted(mapping.items())}}
    write(OUT/"PACKAGE_MANIFEST.json",manifest)
    dest=OUT/"HMAOS_SAT_evidence_20261022.zip"
    with zipfile.ZipFile(dest,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for name,p in sorted(mapping.items()):z.write(p,"HMAOS_SAT_evidence_20261022/"+name)
        z.write(OUT/"PACKAGE_MANIFEST.json","HMAOS_SAT_evidence_20261022/PACKAGE_MANIFEST.json")
    errors=[]
    with zipfile.ZipFile(dest) as z:
        for name,digest in manifest["sha256"].items():
            if hashlib.sha256(z.read("HMAOS_SAT_evidence_20261022/"+name)).hexdigest()!=digest:errors.append(name)
    write(OUT/"package_check.json",{"status":"PASS" if not errors else "FAIL","files_checked":len(mapping),
           "mismatches":errors,"zip_sha256":sha(dest),"size_bytes":dest.stat().st_size})
    print(json.dumps({"package":str(dest),"files":len(mapping),"size_mb":round(dest.stat().st_size/1e6,1),"mismatches":errors},indent=2))


if __name__ == "__main__":main()
