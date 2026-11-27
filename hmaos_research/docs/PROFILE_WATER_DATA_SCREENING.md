# Replacement-site metadata screening

3 October 2026. Repository descriptions only were inspected for the candidates below. No candidate numerical outcome files were downloaded or scored, and none has yet been accepted as a primary validation dataset. Dataset suitability must be decided from independent metadata, not model errors.

| Candidate | What its authors document | Unresolved eligibility / decision |
| --- | --- | --- |
| [Bulindi, Uganda maize experiment, version 2](https://data.mendeley.com/datasets/p5dwgpcx3c/2), DOI 10.17632/p5dwgpcx3c.2 | Three maize seasons, seven management treatments, four replications, climate, harvest/biomass observations and soil field capacity, wilting point and saturation. Planting dates are documented. | Strong crop/domain match. The description mentions cumulative soil moisture but does not establish timestamped depth-specific observations, independent irrigation/rain forcing or raw plot records. Inspect dictionaries/schema first. Aggregate or previously simulated outputs cannot replace measured soil-water targets. |
| [SPIKE II, EPFL Switzerland](https://zenodo.org/records/4037240), DOI 10.5281/zenodo.4037240 | High-resolution weather, soil moisture/tension, event chronology and root information for a vegetated lysimeter. Separate variable metadata file is advertised. | Willow trees, not maize. Possible future hydrology-only study; the maize root-growth/crop-coefficient assumptions cannot be transferred without a separately specified vegetation model. Independent soil hydraulic parameters, sensor depth support and irrigation timing still need verification. |
| [EPFL 2016 tracer lysimeter](https://zenodo.org/records/3457960), DOI 10.5281/zenodo.3457960 | Hourly precipitation, irrigation, measured ET and bottom drainage; soil volume and vegetation information. | Useful flux experiment, but the description does not establish the needed independent soil-water profile targets and weather-based potential demand. Measured ET must not be fed to the primary model when validating its water-demand predictions. Not accepted for the current primary test. |

## Eligibility before outcome access

For a primary site test, record and checksum source metadata; establish sensor/depth geometry, field and tube identity, time zone, event interval convention, soil-property measurement or estimation pedigree, planting/crop details and the status of management gaps. Confirm that complete matched prediction windows can exist. Freeze the site adapter and comparison protocol before inspecting numerical targets. Failures remain in the source ledger. Do not relax timing requirements after seeing model errors.

The Uganda repository is the most relevant next **metadata investigation**, not an already validated replacement dataset. The two EPFL records are secondary options for a different hydrology question. No reliable farm-outcome or HMAOS intervention claim follows from their repository descriptions.
