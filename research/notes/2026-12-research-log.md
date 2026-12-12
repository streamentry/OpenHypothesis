# Research log — December 2026

## 12 December: foundation merged; first feasibility gate failed

[PR #1](https://github.com/streamentry/OpenHypothesis/pull/1) established the methodology, critique protocol, templates and a first draft hypothesis. Its Node test suite was subsequently run locally and passed.

The first real-data action was to audit the official Tabula Muris Senis per-assay metadata before viewing Cd38 expression. Both liver assays have only two 24-month mouse identifiers; the planned analysis requires at least four per age group. Cell-count, pooled-identity, sex and cell-selection limitations add further reasons for caution. The [feasibility report](../analyses/OH-0001/feasibility.md) contains the reproducible counts and provenance.

A separate [primary-source audit](OH-0001-source-audit.md) found that prior work already examined the same liver/gene/atlas axis and discussed both cell accumulation and expression changes. The hypothesis is a possible refinement of existing analyses, with no established novelty. The original model-version label was also removed because its provenance was not recorded reliably.

**Decision:** retain the prediction as a draft, preserve its original protocol, and stop the primary analysis as infeasible. No Cd38 outcome was inspected, no inferential result was manufactured, and no clinical claim follows. A future analysis needs an eligible cohort or a separately justified and frozen question.

Reusable outputs include metadata-audit code, source and checksum records, point decomposition, seeded mouse-level uncertainty calculations, synthetic regression tests and CI. These improve the research process; their value will depend on use with adequate data and external scrutiny.
