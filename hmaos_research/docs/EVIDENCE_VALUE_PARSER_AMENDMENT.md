# Parser-only amendment after the first external run

The 14 October 2026 frozen run produced a Karnataka score and excluded Germany because `2020SoilMoisture.xlsx` sheet `01_5` contained a `2021-01-01` boundary row. The original adapter required every row's year to equal its annual filename. Its report and all original frozen files remain unchanged.

The repair skips adjacent-year rows in each annual workbook. It retains the same five plot sheets, `Moisture - T1` column, percent-to-fraction conversion, calibration/test split, decision method, baselines, declared costs, bootstrap, and success rule. German numeric scores were not produced or inspected before this amendment was written. The annual-file boundary behaviour was the sole reported exclusion triggering the repair. This is a **post-freeze parser amendment** and must be disclosed as such; the amended German result is not presented as untouched confirmatory evidence. Karnataka's original score is the first-run result. Any Karnataka score in the amended run is a consistency check.

The amendment is frozen separately before executing the German score. It records hashes of the original report and manifest plus this amendment and its adapter. It does not overwrite the first run.
