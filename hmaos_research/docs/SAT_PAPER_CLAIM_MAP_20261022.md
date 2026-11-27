# Evidence and claim map for a possible SAT benchmark paper

This is a planning and verification document, not a manuscript. The project currently supports an honest retrospective benchmark with negative findings. It does not establish the competitiveness or acceptance of that article in Smart Agricultural Technology.

## Defensible focus

Possible working title: **Selective cotton soil-water alerts under delayed observations: a reproducible benchmark of simple rules and weather-assisted models**.

Research question: when do added weather, irrigation and delayed-feedback inputs improve or worsen selective alerts relative to equally informed simple alternatives? The measured endpoint is a 40–120 cm soil-water profile; the 0.65 alert threshold and reporting delays are declared study assumptions. HMAOS is the implementation framework.

| Paper section | What the evidence can support | Source and restriction |
|---|---|---|
| Introduction | Motivation for transparent evidence timing and strong baselines in agricultural advice | Related work below; do not claim the first reliable agricultural agent or digital twin |
| Contribution | Reproducible delayed-observation benchmark, explicit target separation, source hashes and retained failures | Protocol, service architecture, individual decisions; implementation novelty is not a new theoretical algorithm |
| Data | Eight consumed development experiments and two reserved 2023 experiments at Maricopa | Parser counts and source hashes; both reserved experiments share a site and year |
| Methods | Clipped two-coefficient regression, empirical error probabilities, cost-based abstention and delayed bias correction | Frozen source and protocol; empirical probabilities are not guaranteed calibrated |
| Evaluation | Ten comparators, equal eligible targets/access permissions, prespecified losses and secondary sensitivity | Once-scored report, matched-coverage counts; no post-test choice of favorable primary cost |
| Results | Prespecified superiority failed in both reserved experiments | Report every method, missing-history abstention and the zero-positive TILL regime |
| Discussion | Complexity and added forcing did not assure lower alert loss in these experiments | Generalize only to tested settings; distinguish exploratory diagnoses from primary evidence |
| Conclusion | The benchmark exposes transfer and abstention-cost failure modes | Do not claim improved farm yield, water savings, profitability, a validated crop-stress alarm or field deployment |
| Data/code availability | Public USDA data plus a local reproducibility package | Choose a code license and permanent release location before a public submission; no DOI for our code has been minted |

## Relevant primary literature and precise use

1. Kallenberg MGJ et al. **Interoperable agricultural digital twins with reinforcement learning intelligence.** Smart Agricultural Technology 12 (2025), 101412. DOI: https://doi.org/10.1016/j.atech.2025.101412. The authors' institutional record describes WOFOST/A-scab models, reinforcement-learning agents, a FIWARE layer and two pilot studies. It supports the statement that agricultural digital-twin/agent integration already exists. HMAOS's 18-role roster alone does not establish novelty over it. Verified source: https://research.wur.nl/en/publications/interoperable-agricultural-digital-twins-with-reinforcement-learn/ .
2. **Technical validation of the Predictive Optimal Water and Energy Irrigation (POWEIr) controller for solar-powered drip irrigation.** Smart Agricultural Technology 14 (2026), 102147. DOI: https://doi.org/10.1016/j.atech.2026.102147. The publisher abstract/highlights report farm evaluations of water/energy use and reliability. Cite it when distinguishing measured controller outcomes from this retrospective alert study, not as proof that HMAOS saves water. Verified source: https://www.sciencedirect.com/science/article/pii/S2772375526003679 .
3. Mwawado et al. **Reliability-aware federated ordinal learning for weekly irrigation management zone prediction on edge nodes.** DOI: https://doi.org/10.1016/j.atech.2026.102460. The publisher record describes reliability-aware distributed ordinal learning. It supports prior existence of reliability-oriented agricultural prediction, not the performance of the present delay policy. Verify final publication metadata again at submission because the record assigns a later 2026 issue. Sources: https://doi.org/10.1016/j.atech.2026.102460 and https://biblio.ugent.be/publication/01M0SWHDBAXSVHKTZP7CXNQXK6 .
4. FAO Irrigation and Drainage Paper 56, Table 22: https://www.fao.org/4/X0490E/x0490e0e.htm . Cotton's depletion fraction motivates 0.65; this source does not validate applying it to a fixed 40–120 cm partial profile or to the archived measurement schedule. State the extrapolation explicitly.
5. USDA-ARS **The Maricopa Precision Cotton Irrigation Research Data (2002–2023)**, DOI https://doi.org/10.15482/USDA.ADC/33213621.v1 . Cite for archive measurements/metadata. It is not a record of HMAOS interventions.

This is a focused primary-source comparison, not a systematic literature review or verification of every sentence in the older IPA manuscripts. Those older manuscripts must not be relabelled SAT and submitted with these new numbers without a full evidence and reference revision.

## Remaining scientific and submission decisions

- A superiority article is unsupported. The fresh 2023 results fail the fixed success criterion. Renaming the architecture or tuning the same tests cannot establish a new result.
- A benchmark/negative-results article is possible in principle. Its competitive contribution needs to be the reproducible experiment and practical failure analysis, with justification of why these findings add to existing work. Acceptance cannot be inferred from topical relevance or software tests.
- A stronger advice-validation claim needs an independently supported whole-profile/crop endpoint or an explicitly non-agronomic measurement-prediction endpoint, plus compatible testing in another setting. If the method changes, all inspected 2023 records become development data for that change.
- Actual receipt-time logs are needed to validate operational delay behavior. Current simulated delays remain legitimate controlled replay conditions only when labelled clearly.
- The journal's current aims and author-guide pages returned access errors during this pass. No unverified SAT-specific word count, mandatory figure count, article fee or submission requirement is asserted. Check the accessible official guide at submission: https://www.sciencedirect.com/journal/smart-agricultural-technology/publish/guide-for-authors .
- Before external submission, all authors must approve the exact scientific claims and author order and confirm contributions, funding, conflicts, corresponding author and AI-assistance disclosure. Supplied affiliations/email addresses do not establish those declarations. Nothing has been submitted or publicly uploaded.
