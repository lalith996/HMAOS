# India source and architecture review — 29 September 2026

## Source decision

The official [data.gov.in mandi-price resource](https://data.gov.in/resource/current-daily-price-various-commodities-various-markets-mandi) is a daily wholesale market feed from the Directorate of Marketing and Inspection/AGMARKNET. It is relevant to the proposed market layer. During this review, the portal and API timed out, and no API key was configured in the project environment. **No mandi observations were downloaded or analysed.** The optional `fetch-india-mandi` command is ready to cache a raw response and a key-free source manifest after `HMAOS_DATA_GOV_IN_API_KEY` is set locally or a key is placed in the Git-ignored `secrets/data_gov_in_api_key.txt`. A catalogue update date must not be treated as the latest market arrival date; the connector records the latter from the returned rows. If the source omits its price unit, the value remains unit-unknown and is not converted into farm revenue.

The [data.gov.in soil-moisture catalogue](https://data.gov.in/catalog/daily-data-soil-moisture) describes district-level model output. It is neither measured 1 m² soil moisture nor a substitute for the prospective field protocol. We did not import it as an HMAOS sensor.

**Historical market-data extension:** The user supplied a [Kaggle archive](https://www.kaggle.com/datasets/arjunyadav99/indian-agricultural-mandi-prices-20232025), whose uploader says it was downloaded from and modified from Agmarknet. We downloaded the published version 1 and saved the archive, metadata and SHA-256. The uploader lists CC0 and describes daily prices from 6 June 2023 to 6 June 2025; the actual file runs to **11 June 2025**. It contains **737,392 rows**, **30 distinct state/UT labels**, and **1,860 rows** with a price-order or numeric-value problem. Pune tomato has **333 rows on 69 distinct dates**. These are sparse observations, not a complete daily Pune tomato series. No raw Agmarknet extract or row-level transformation record is included, so the claimed original provenance remains unverified. This archive is fit for a limited historical market-data audit, not live pricing, profit estimation or a price-forecast performance claim without further validation. Full result: `results/india_market_archive/audit.json`.

The 2023–2025 market dates do not overlap the 2016–17 to 2021–22 CIMMYT wheat field seasons, so these datasets cannot establish observed field-level revenue from wheat harvests.

For the independent Indian weather check, [NASA POWER daily API](https://power.larc.nasa.gov/docs/services/api/temporal/daily/) returned 31 August 2025 rows at 18.5204°N, 73.8567°E near Pune. The cached raw response, exact request URL, retrieval time and SHA-256 are in `data/raw/nasa_power/pune/`. It is gridded historical weather, not a local real-time instrument. The location and source digest are verified before the stress check runs.

## Methodology review

Four equal-area 1 m² cells are scenario units. Initial water is assumed at 30, 34, 38 and 42 mm; capacity is assumed at 100 mm and ET at 4 mm/day. Only dated rainfall and temperature come from the public weather source. The same cell state and each day's weather generate raw irrigation requests, then the HMAOS coordinator caps the summed request at 8 mm across the four cells. This tests a software resource invariant. It does not estimate crop benefit or compare real farm policies.

On 31 usable weather days, the raw requests exceeded that cap on 8 days. Approved actions exceeded it on 0 days, and the calculated water-balance residual was 0 mm. Four invalid-input probes were rejected: missing weather provenance, non-finite rain, negative budget and field advice without evidence. The exact trace and summary are in `results/india_reliability/`.

## Architecture review and changes

The previous coordinator could accept non-finite resource requests or duplicate spatial actions. It now rejects these inputs. Field-advisory mode previously accepted declared source labels alone. It now also requires dated evidence for each cell's measured moisture and calibrated capacity, plus a dated ET record matching the supplied numeric inputs. Evidence IDs are user supplied and **do not authenticate a physical sensor**. Until real records and a local validation study exist, this is a stronger software gate, not proof of advisory safety on farms.

The 18-role roster remains an architecture proposal. A wholesale price feed alone cannot activate the demand agent: that role still requires real orders. This review does not establish a novel algorithm over published agricultural decision systems. The next laptop-only methods step is a predeclared, independent comparison of this gate against a basic rule engine using the same missingness and latency cases. An efficacy claim still requires a measured HMAOS intervention.
