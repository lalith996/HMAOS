# BonaRes files to download for HMAOS

Open the [IOSDV Rauischholzhausen dataset](https://doi.org/10.20387/bonares-9vjf-7h07).

1. Close the welcome message if it appears, then click **Download** in the dataset window.
2. Click **Check all** to include the related trial tables. The catalog screen inspected for this project offered 24 dataset selections.
3. Choose **CSV (Comma Separated Value)**. Keep the original units, filenames, metadata and documentation.
4. Enter your own email, read the **Access** terms, and complete the required acknowledgement yourself. The repository lists CC BY and requests acknowledgement of the data centre and trial.
5. Download the complete archive. Place it in `/Users/lalithmachavarapu/Downloads/hmaos/hmaos_research/data/raw/cea_inputs_20261027/bonares/` or tell me its local path. Keep the original archive intact.
6. You do not need to inspect or edit the values. I will inventory the files and partition measured outcomes before analysis.

These are public observed agricultural trial records, not HMAOS intervention results. The source does not establish certified organic management.

## Exact table checklist

Downloading all related tables is simplest. This checklist is generated from verified catalog metadata; a map/WMS service is not a substitute for these tables.

| Table | Intended use |
|---|---|
| [AUSSAAT](https://maps.bonares.de/mapapps/resources/apps/bonares/index.html?lang=en&mid=85280548-b79d-4ad5-8546-9b03aedc3943) | Sowing records |
| [BEMERKUNGEN](https://maps.bonares.de/mapapps/resources/apps/bonares/index.html?lang=en&mid=88233c11-a269-48a5-bb87-e4fcc78b626a) | Notes; may reveal crop failures, so handle with the outcome partition |
| [BODENBEARBEITUNG](https://maps.bonares.de/mapapps/resources/apps/bonares/index.html?lang=en&mid=38ba9cc9-348a-4721-ab72-cf0eb0dbc6e6) | Tillage records |
| [BODENBEARBEITUNG_MASSNAHME](https://maps.bonares.de/mapapps/resources/apps/bonares/index.html?lang=en&mid=6b534803-ce1d-48b3-b330-a8b68cf68234) | Tillage definitions |
| [BODENLABORWERTE](https://maps.bonares.de/mapapps/resources/apps/bonares/index.html?lang=en&mid=f371b76f-c0da-4bd1-b430-935b0dd86a0f) | Soil measurements: separate baseline inputs from later outcomes |
| [DUENGEMITTEL](https://maps.bonares.de/mapapps/resources/apps/bonares/index.html?lang=en&mid=b3734a61-39d9-4f88-8b86-d4afb46f1566) | Fertilizer definitions |
| [DUENGUNG](https://maps.bonares.de/mapapps/resources/apps/bonares/index.html?lang=en&mid=cf2d204e-4e32-4209-8cf2-03053947d913) | Fertilizer application records |
| [ERNTE](https://maps.bonares.de/mapapps/resources/apps/bonares/index.html?lang=en&mid=7b9c9ed5-c15c-4c46-bdea-f5d157213e82) | Harvest records; may mix dates and outcomes, so partition before inspection |
| [ERTRAG](https://maps.bonares.de/mapapps/resources/apps/bonares/index.html?lang=en&mid=23fc5638-f569-403d-9e8e-fbca87ae7792) | Yield targets: retain reserved values unopened |
| [FAKTOR](https://maps.bonares.de/mapapps/resources/apps/bonares/index.html?lang=en&mid=fd6c0880-37a0-415e-abed-f0c02774c425) | Factor definitions |
| [FAKTOR1_STUFE](https://maps.bonares.de/mapapps/resources/apps/bonares/index.html?lang=en&mid=b3dde24b-7b05-4109-ab36-d0b84558ba03) | First-factor levels |
| [FAKTOR2_STUFE](https://maps.bonares.de/mapapps/resources/apps/bonares/index.html?lang=en&mid=14e6f2ad-3f9d-4abe-9fb5-deb1b1e48415) | Second-factor levels |
| [FRUCHTFOLGE](https://maps.bonares.de/mapapps/resources/apps/bonares/index.html?lang=en&mid=a29cd923-9b90-4b7e-b283-8f62fbea08c8) | Rotation history |
| [KLIMADATEN](https://maps.bonares.de/mapapps/resources/apps/bonares/index.html?lang=en&mid=6fc63955-5258-4b7f-ab68-618cb73df03a) | Climate records; frequency and variable coverage still require inspection |
| [KULTUR](https://maps.bonares.de/mapapps/resources/apps/bonares/index.html?lang=en&mid=b19f1f32-b607-48af-b4d0-745c1954285c) | Crop definitions |
| [PARZELLE](https://maps.bonares.de/mapapps/resources/apps/bonares/index.html?lang=en&mid=5e0ffb95-6283-45f4-b1da-806d44d916bf) | Plot identifiers and locations |
| [PFLANZENLABORWERTE](https://maps.bonares.de/mapapps/resources/apps/bonares/index.html?lang=en&mid=51902559-e79e-4a31-aace-64abd85a9e5e) | Plant measurements: partition before inspection |
| [PROBENAHME_BODEN](https://maps.bonares.de/mapapps/resources/apps/bonares/index.html?lang=en&mid=05abfa4d-110f-45cc-aabb-b1074b9c4809) | Soil sampling identifiers/dates/depths |
| [PROBENAHME_PFLANZEN](https://maps.bonares.de/mapapps/resources/apps/bonares/index.html?lang=en&mid=f31376f2-54ca-45d2-a063-b054a6df9386) | Plant sampling identifiers/dates |
| [PRUEFGLIED](https://maps.bonares.de/mapapps/resources/apps/bonares/index.html?lang=en&mid=23c58fdc-0d3c-4e44-a79a-3e98c01767f5) | Treatment mapping |
| [SAAT_PFLANZGUT](https://maps.bonares.de/mapapps/resources/apps/bonares/index.html?lang=en&mid=575e4b95-5eeb-4351-a79f-f67a23260dfb) | Seed/planting material |
| [SORTE](https://maps.bonares.de/mapapps/resources/apps/bonares/index.html?lang=en&mid=a1151b7e-ce8d-4e01-a8d7-721900509fb2) | Cultivar definitions |
| [TECHNIK](https://maps.bonares.de/mapapps/resources/apps/bonares/index.html?lang=en&mid=10c2694a-69f2-4039-b33c-d15155b43e60) | Equipment definitions |
| [VERSUCHSAUFBAU](https://maps.bonares.de/mapapps/resources/apps/bonares/index.html?lang=en&mid=17516ce1-6df0-4297-891d-572a42e221c3) | Experimental design |

## What happens next

I will verify table identities, checksums, relationships, units and missingness. Winter-wheat outcomes from harvest years 2016–2020 are reserved; development uses 1984–2012 and model selection uses 2013–2015, subject to documented input eligibility. No test values have been viewed. Calibration can start only after compatible weather, soil, management and observation definitions are established.

The metadata do not prove that all required inputs exist. If the climate or soil tables are incomplete for this model, I will identify the exact missing fields rather than fill them to match test yields.
