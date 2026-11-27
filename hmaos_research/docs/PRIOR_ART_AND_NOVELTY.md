# Prior art and defensible novelty boundary

## Current update: 1 October 2026

The completed evidence replay, fair gated comparator, calibrated crop-response holdout and irrigation/retrieval factorial are reviewed in [OCTOBER_RESEARCH_REVIEW.md](OCTOBER_RESEARCH_REVIEW.md). They replace the earlier next-step status below: 7,360 natural decisions, 19.7% coverage, exact equivalence with the equally gated rule, failed crop-yield baseline comparison, and no retrieval advantage. The crop model is unvalidated for intervention planning. The main manuscript now addresses evidence sufficiency; a controlled farm/greenhouse intervention and independent agronomic labels remain unavailable. Earlier component findings below remain historical evidence, including negative transfer results.

This is a targeted initial scan of relevant primary papers and journal scope, **not** a systematic literature review. Check full texts and add a complete, current comparison before submission.

| Published work | Established idea | Consequence for HMAOS |
|---|---|---|
| [VARIwise, *Computers and Electronics in Agriculture* (2010)](https://www.sciencedirect.com/science/article/pii/S0168169909002026) | Simulated spatially variable irrigation at a 1 m² cell size. | A 1 m² grid is not a standalone original contribution. |
| [Sensor-based site-specific irrigation software, CEA (2009)](https://www.sciencedirect.com/science/article/pii/S0168169909000209) | Integrated in-field sensors, decision software and variable-rate control with field testing. | A sensor-to-irrigation pipeline alone is insufficient novelty. |
| [Fuxi Brain, CEA (2026)](https://www.sciencedirect.com/science/article/pii/S0168169926000499) | Multi-agent agricultural decision architecture with multiple data and model sources. | A large roster of named farm agents alone is insufficient novelty. |
| [DSSAT-LM, CEA (2026)](https://www.sciencedirect.com/science/article/abs/pii/S0168169926002504) | Language-model interface to crop modelling plus purpose-built evaluation datasets and expert end-to-end assessment. | Source-grounded explanations need a measurable evaluation, not only citations in text. |
| [RAG knowledge assistant for goat farmers, CEA (2026)](https://www.sciencedirect.com/science/article/abs/pii/S0168169926001377) | Retrieval-grounded agricultural assistance. | Retrieval itself is established; claims about reliable advice need a domain-specific benchmark. |

## Current candidate contribution

The tested candidate contribution is a provenance-aware gate attached to a resource-constrained coordinator. In a [controlled comparison](DECISION_BENCHMARK_PROTOCOL.md) using real dated Pune weather but synthetic soil and evidence fixtures, the gate abstained on deliberately malformed input. The allocation vector on valid fixtures was **identical** to a simple capped rule. Thus the present benchmark does not establish a novel or agronomically superior allocation algorithm; its failure injections mirror the gate's own contract. A stronger comparison would need naturally occurring sensor faults, independently defined agronomic-risk criteria, authenticated inputs, decision latency and measured outcomes where available.

The public SOERE trial can test data ingestion, prediction and natural missingness. It cannot test HMAOS policy benefit because it contains no HMAOS actions. NASA POWER is contextual weather, not local sensor validation. The different-site Texas test rejects an unfitted operational water-state transfer. Controlled software stress tests can test invariants and failures but cannot replace field intervention evidence.

## Publication positioning after this scan

The abstract should **not** claim that HMAOS invented 1 m² grid modelling, multi-agent agriculture or RAG. It should name the tested evidence gate, formal resource constraint and observed failure modes. The coordinator is a transparent proportional allocator with an audit trail and exactly matches a simple capped rule on the valid benchmark fixtures; novelty over prior systems has not been demonstrated. The [journal scope](https://shop.elsevier.com/journals/computers-and-electronics-in-agriculture/0168-1699) places strong weight on technical advances and describes public-dataset-only prototypes as preliminary. With no controlled field dataset or collaborator, this project remains a research foundation rather than a submission-ready CEA efficacy paper.
