# HMAOS SAT evidence package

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
