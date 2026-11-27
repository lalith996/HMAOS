# Source provenance for the reserved SAT advisory replay

This ledger describes the public measured inputs used for the 17 October 2026 local freeze. It is distinct from the **constructed** observation-arrival and archive-query scenarios.

| Source | Citable record and original file | Local pinned file | Selected data | Observed span in selected file | License on source page |
|---|---|---|---|---|---|
| Rothamsted Research Highfield continuous-wheat/arable plots | Xiaoxian Zhang, [Soil moisture data, DOI 10.6084/m9.figshare.28536032.v1](https://doi.org/10.6084/m9.figshare.28536032.v1), Figshare file ID `52794158`, original `sensor moisture data.xlsx` | `data/raw/sat_reserved/rothamsted_sensor_moisture.xlsx`, SHA-256 `a9d88f35214366b16cfbf6aa29d0e0bbd3eabeb936a0cbdca36c6d8680d0ac39` | Sheet ` Arable Summary`; timestamp in first column; `Mean (15cm)` sensor summary. The [associated field paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC12177284/) identifies 15, 30 and 45 cm sensor depths. | 2021-11-04 to 2022-07-27, 266 calendar days, 265 with eligible daily averages | CC BY 4.0 |
| Virginia corn and cotton irrigation treatments | Suman Budhathoki and Julie Shortridge, [Supplemental soil-moisture data, DOI 10.13031/25371214.v1](https://doi.org/10.13031/25371214.v1), Figshare file ID `44939737`, original `SM_Data.zip`; [associated study](https://elibrary.asabe.org/abstract.asp?aid=55290&dabs=Y&redir=&redirType=&t=3) | `data/raw/sat_reserved/virginia_sm.zip`, SHA-256 `9078fbd00072b659cbd25dabb1d1bb17436879a84acb2c1ca542fee4ef1f5875` | Six `SM_Data/2021/` corn/cotton full, non-irrigated and precision CSVs; timestamp `date`, channel `SM_1`. The associated study identifies hourly volumetric soil moisture, but the particular depth of `SM_1` was not established. | 2021-05-27 to 2021-10-07 at most; 58–134 calendar dates depending on treatment | CC BY 4.0 |

The selected channels have different apparent numeric scales. No cross-source unit conversion or pooling was performed. The Rothamsted workbook unit row is blank; Virginia's `SM_1` depth mapping remains open. Raw files should be cited through the source DOIs, not represented as newly collected HMAOS measurements.

`tools/acquire_sat_sources.py` downloads the two original Figshare file IDs only when absent and verifies the pinned byte counts and SHA-256 hashes. Run it with `--verify-only` to check cached files without network access. Raw archives and generated results are Git-ignored; the source DOIs and acquisition tool are the portable record.

## Fixed transformation

1. Parse source timestamps as written, with no time-zone conversion. Preserve all calendar days between the first and last parseable timestamp, including days with no valid daily target.
2. Retain finite source values in the inclusive numeric range 0–100. Remove duplicate timestamp copies; conflicting duplicate values stop the parser.
3. Rothamsted: daily arithmetic average of at least 48 distinct valid 15-minute readings. Virginia: daily arithmetic average of at least 12 distinct valid readings from the hourly file. Otherwise the daily value is missing.
4. Split each series by sorted calendar days: first 35% calibration, remainder evaluation. The calibration 25th percentile defines only a **within-series low-value proxy**. It is not a crop-water-stress threshold.
5. At the start of evaluation date `t`, the value for date `t` is hidden. The replay assumes an ordinary past reading arrives on `s+1+delay` and an archive request can reveal the newest eligible past record. These delivery times and request results are simulated from the archive; the sources do not contain observed receipt or request logs.

The exact parsed series, calibration fits, individual decisions and exclusions are reproducible from the pinned sources and [protocol](SAT_RESERVED_ADVISORY_PROTOCOL.md). [Freeze hashes](../results/sat_reserved/freeze_manifest.json) protect the scored inputs and code. [First report](../results/sat_reserved/report.json) and [independent audit](../results/sat_reserved/independent_audit.json) preserve the initial outcomes.
