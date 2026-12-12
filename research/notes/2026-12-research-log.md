# Research log — December 2026

## 12 December: foundation merged; first feasibility gate failed

[PR #1](https://github.com/streamentry/OpenHypothesis/pull/1) established the methodology, critique protocol, templates and a first draft hypothesis. Its Node test suite was subsequently run locally and passed.

The first real-data action was to audit the official Tabula Muris Senis per-assay metadata before viewing Cd38 expression. Both liver assays have only two 24-month mouse identifiers; the planned analysis requires at least four per age group. Cell-count, pooled-identity, sex and cell-selection limitations add further reasons for caution. The [feasibility report](../analyses/OH-0001/feasibility.md) contains the reproducible counts and provenance.

A separate [primary-source audit](OH-0001-source-audit.md) found that prior work already examined the same liver/gene/atlas axis and discussed both cell accumulation and expression changes. The hypothesis is a possible refinement of existing analyses, with no established novelty. The original model-version label was also removed because its provenance was not recorded reliably.

**Decision:** retain the prediction as a draft, preserve its original protocol, and stop the primary analysis as infeasible. No Cd38 outcome was inspected, no inferential result was manufactured, and no clinical claim follows. A future analysis needs an eligible cohort or a separately justified and frozen question.

Reusable outputs include metadata-audit code, source and checksum records, point decomposition, seeded mouse-level uncertainty calculations, synthetic regression tests and CI. These improve the research process; their value will depend on use with adequate data and external scrutiny.

## 12 December (later): independent-cohort screen, rounds 1–2 (GSE280513 ineligible)

The [cohort screen](../analyses/OH-0001/cohort-screen.md) fixed eligibility rules before any outcome access, then checked TMS's other ages and seven external sources. TMS cannot be rescued without changing the contrast. Direct NCBI GEO SOFT metadata inspection of the strongest unsorted lead (`GSE280513`, Sinha et al., Hepatology 2026, PMID 40622856) showed only 4 samples total (2 young 2-month-old vs 2 aged 30-month-old male mice), failing the ≥4-mice-per-arm floor without viewing any expression matrix or Cd38 value. Five other external studies fail on accession, sample count, cell sorting or age-batch confounding, and Lin 2024 (PMID 38334462) has no PMC full text or NCBI GEO link. No eligible cohort is verified; OH-0001 remains `draft / analysis infeasible`, with an Owner Decision Packet recorded for the next fork.
