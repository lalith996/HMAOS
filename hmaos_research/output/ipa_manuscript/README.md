# HMAOS manuscript package for Information Processing in Agriculture

Prepared 3 October 2026 from local research version c1ae36e.

## Start here

- **HMAOS_IPA_Manuscript.docx / .pdf**: complete anonymous manuscript, including detailed methods, five algorithms, twelve main tables, three appendix tables, twelve main figures and six supplementary figures.
- **HMAOS_IPA_Title_Page.docx**: the five supplied authors, affiliation and contact addresses. Final author order and corresponding author require confirmation.
- **CITATION_AUDIT.md / sentence_citation_audit.csv**: each of the 25 numbered in-text citation occurrences mapped to its sentence, primary source and permitted evidential scope. Twenty-four references are used.
- **references.ris / references.bib**: reference imports for Zotero and other reference managers.
- **figures/**: 300-dpi PNG and editable SVG versions of every figure. SVG text remains editable; figures were generated from saved reports or documented method definitions.
- **verified_results_snapshot.json / numeric_claim_provenance.csv**: table and manuscript parameter values linked to source reports, with checksums.
- **INTEGRITY_AUDIT.json**: structure, citation coverage, source-hash and count/metric checks.
- **SUBMISSION_CHECKLIST.md**: truthful author declarations, public code deposit and the final journal-format checks that remain.
- **Highlights.md**: five concise highlights.

The paper is framed as an auditable component-evaluation case study. The positive retrieval result concerns standard BM25 versus the project's original substring baseline. Equal-gate comparisons, failed soil-water transfer and unscoreable physical tests remain visible. No measured improvement in farm yield, delivered water or profit is claimed, and Q1 acceptance is not certified.

## Reproducibility material in the ZIP

The `reproducibility/` directory includes research source, configurations, tests, protocols, source pins and saved outputs relevant to the manuscript. Raw public archives and the external corpus are excluded; reacquisition is governed by source pins and licences. The local repository's earlier freeze commit IDs are recorded in saved manifests but the ZIP does not contain its full Git history or certify an external preregistration. Scripts may need their documented source archives before replaying experiments. The manuscript builder regenerates numerical tables and figures from saved reports without opening reserved candidate labels.

To regenerate figures and the document model, use `tools/build_ipa_manuscript.py` with the research environment (`numpy`, `matplotlib` and the HMAOS package). To create Word files, use `tools/render_ipa_manuscript.py` with `python-docx`; `tools/audit_ipa_manuscript.py` checks the resulting structure and saved metrics. Compilation to PDF used the bundled document renderer. No local LaTeX installation is required.

## Research services

Consensus and SciSpace aided discovery. Primary publisher/repository pages and DOI metadata supported the citation audit. Sider Scholar required reconnection; Zotero Desktop's local service was unavailable, so no library import was claimed. The official IPA Guide for Authors could not be fetched; verify its current requirements before submission.
