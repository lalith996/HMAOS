# HMAOS advice architecture after the SAT review

The cotton research path now separates archive preparation, evidence delivery, advice and evaluation. This is an added, independently callable HMAOS service in `src/hmaos/cotton_advisory_service.py`. It is not a replacement for the original spatial scenario engine or a claim that all 18 roles have been validated.

```mermaid
flowchart LR
  A[Public archive and source hashes] --> B[Profile and timing adapters]
  B --> C[EvidencePacket: received inputs only]
  C --> D[Explicit model and policy]
  D --> E[Proxy alert or abstention]
  E --> F[Decision identity and provenance]
  A --> G[Evaluator holds hidden current target]
  F --> G
  G --> H[Historical feedback after receipt delay]
  H --> C
  G --> I[Loss, coverage, failures and figures]
```

## Implemented boundaries

- Immutable typed inputs contain a prior observation, dated daily forcing, soil-water capacity, source identifiers and the declared receipt basis. There is no current target field in `EvidencePacket`. The Python type is an engineering interface, not a security sandbox.
- The advice service accepts explicit `cost`, `persistence`, `flux` or `flux_online` selection. It never chooses a policy from its test score. The constant-coefficient comparator can be supplied as a separately identified frozen model; benchmark query-policy testing stays in the experimental evaluator.
- Routine soil observations must be at least ten days old and received by the decision date. Forcing must cover every interior day exactly once; both observation-day and decision-day forcing are excluded. Missing forcing leads to abstention. Unreceived, duplicated or cross-experiment feedback is rejected.
- Delayed adaptation receives only earlier forecast/measurement pairs. The evaluator retains the current answer until its simulated receipt date. Source validation and availability checks precede inference. There is no prompt, language model or retrieval step in this numerical policy.
- Each output records the method, reason, probability, forecast, receipt assumption, model source and a SHA-256 identity covering inputs, model and received feedback. It returns a subprofile proxy alert only. It has no irrigation dose, actuator command, yield estimate or profit claim.
- A replay adapter verifies the new service against all 683 frozen candidate decisions. This is an engineering equivalence check on inspected data, not another validation experiment. Model coefficients and tested results remain unchanged.

## Research versus operational use

Archived dates are not actual transmission timestamps. The adapter explicitly sets `receipt_basis=assumed_replay`. Prior-day weather and management access, completeness of nonmissing irrigation lists, and pre-existing soil-property knowledge are assumptions. Setting an input flag to `recorded` does not independently authenticate a source or validate field deployment. The service accepts only retrospective proxy-alert mode.

The original HMAOS roster and digital-twin scenario code remain available as implementation context. This SAT evidence package evaluates the cotton advice component. No experiment in this release identifies an effect of hierarchy, number of agents, retrieval prose or crop rotation. Adding more roles would not repair the failed reserved comparison.
