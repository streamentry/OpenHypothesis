---
{
  "id": "OH-0002",
  "title": "Does liver Cd38 RNA retain an age association after macrophage-marker adjustment?",
  "description": "Executed assessment: a primary normalization stop, an inconclusive exploratory follow-up and a provisional contrary supplied-value repeat.",
  "date": "2026-12-12",
  "updated": "2026-12-12",
  "status": "draft",
  "analysisStatus": "completed",
  "analysisOutcome": "inconclusive",
  "analysisResult": "../analyses/OH-0002/report.md",
  "confidence": "low",
  "kind": "replication-refinement",
  "tags": ["aging", "CD38", "macrophages", "bulk-RNA", "liver"],
  "assumptions": [
    "The primary study design and unique liver source records support animal-level replication.",
    "A valid RNA scale and the declared log-linear model are needed for the age association; the original normalization failed and the repeat scale remains unresolved.",
    "Adgre1 and Csf1r are imperfect transcript covariates, not validated measurements of macrophage abundance."
  ],
  "falsification": [
    "A valid prespecified age-coefficient interval entirely at or below zero contradicts the positive conditional prediction.",
    "Absent a contradicting primary interval, imprecision, failed sensitivity fits or sensitivity sign reversals prevent support and leave the result inconclusive; failed primary gates make the analysis infeasible."
  ],
  "sources": [
    "https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE132040",
    "https://doi.org/10.1038/s41586-020-2499-y",
    "https://doi.org/10.1038/s42255-020-00305-3",
    "https://doi.org/10.1038/s42255-020-00298-z",
    "https://doi.org/10.1186/gb-2010-11-10-r106",
    "https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE291420",
    "https://doi.org/10.1111/acel.70357"
  ],
  "analysis": "../analyses/OH-0002/plan.md"
}
---

# Does liver Cd38 RNA retain an age association after macrophage-marker adjustment?

**Draft; computational assessment completed, overall inconclusive.** The executed work does not provide robust support for the positive age prediction. The original 35-sample GSE132040 analysis stopped at normalization. A separately frozen, post-QC exploratory analysis of 33 samples was inconclusive. An independent 45-sample GSE291420 repeat contradicted the positive prediction on its supplied values, but the matrix's normalization provenance remains unresolved. The [full report](../analyses/OH-0002/report.md) preserves each outcome, its figures and exact reproduction commands.

Here, `analysisStatus: completed` means that the cross-study computational assessment and reporting are finished. It does not relabel the original primary analysis as estimable. `analysisOutcome: inconclusive` is the bounded overall assessment, not a replacement for the separate provisional contradiction.

| Analysis | Outcome | Key evidence |
| --- | --- | --- |
| GSE132040, original 35 animals | Analysis infeasible | Ten all-positive reference genes versus the frozen minimum of 1,000; no original age coefficient estimated |
| GSE132040, exploratory 33 animals | Inconclusive | Adjusted age estimate −0.0591 per 12 months, 97.5% interval [−0.2353, 0.1170]; all 78 sensitivity fits estimable |
| GSE291420, supplied-value repeat, 45 animals | Contradiction, measurement provisional | Adjusted age estimate −0.4057, 97.5% interval [−0.7643, −0.0471]; the unadjusted interval crosses zero and the input scale remains unresolved |

Coefficients use each analysis's declared `log2(1 + value)` scale. They are not exact fold changes, are not pooled across studies and do not establish a general decline in liver Cd38.

## Claim and scope

The original GSE132040 prediction is positive age coefficients in both an age-plus-plate model and a model additionally adjusting for two macrophage-associated transcripts. The separate GSE291420 repeat uses age-only and age-plus-markers models because its technical-batch mapping is unverified. Conditional support requires both primary uncertainty intervals above zero and positive coefficients throughout that analysis's fixed sensitivity family. The claim concerns each deposited cohort's RNA association. It is not a test of OH-0001's abundance-dominance decomposition.

## Mechanistic motivation and rivals

Covarrubias et al. and Chini et al. already linked CD38, immune cells, inflammation and NAD biology. Tissue-level Cd38 RNA could vary with immune-cell abundance, transcriptional state, other expressing cell types or technical factors. Marker covariates offer a limited robustness check: they cannot separate those mechanisms. Marker regulation by age, measurement error, a shared normalization denominator or conditioning on a mediator can change the age coefficient without identifying a biological pathway. See the [verified prior-work evidence map](../literature/2026-12-12-cd38-evidence-map.md).

The original bulk study's oldest animals had a different duration of exposure to the housing facility and diet. A housing-threshold sensitivity can describe fragility but cannot remove this causal ambiguity. Unrecorded litter/cage relationships and incomplete batch metadata also limit inference. See the [source study](https://doi.org/10.1038/s41586-020-2499-y), Methods: Mice and Organ Collection and Data Analysis.

## Test and disconfirmation

The [original protocol](../analyses/OH-0002/plan.md) fixed adult male 3–27-month deposited liver libraries, normalization, log transform, two models, uncertainty and failure gates before expression analysis. Failed primary gates take precedence and yield analysis infeasible. With valid primary fits, any primary interval wholly nonpositive contradicts the corresponding positive prediction; remaining cases that do not meet all support criteria are inconclusive. The original normalization stop was retained, including the library with only 22 assigned counts.

The [identifier-only amendment](../analyses/OH-0002/format-amendment-v1.1.md) preserves the first format failure. The later [post-QC plan](../analyses/OH-0002/qc-followup/plan.md) explicitly discloses prior target-count and result access; it cannot supply confirmatory evidence. The [independent-repeat plan](../analyses/OH-0002/replication/plan.md) was frozen before inspecting its expression values and retains its measurement-provisional restriction. No result is interpreted as biological validation or a therapeutic recommendation.

## Prior work and novelty

This is a replication/refinement of known CD38 and aging observations, with no established novelty claim. GSE132040 belongs to the Tabula Muris Senis research program, so agreement with related atlas analyses would not constitute independent replication. GSE291420 is a separate cohort, but unresolved measurement semantics prevent describing this execution as independent raw-count confirmation.

The next useful evidence is a verified description or raw-count counterpart of the independent export, followed by a new frozen analysis; or an independent cohort with adequate age coverage, technical and housing metadata, and direct cell-composition measurements. More outcome-informed model variations would not resolve these missing measurements.

## Review and AI disclosure

AI assisted the source audit, cohort screen, protocol design, implementation, execution and report. A separate AI reviewer independently reconstructed all 176 estimable fits across the exploratory and supplied-value analyses and verified the original stop. The [review note](../notes/OH-0002-code-review.md) records methods, discrepancies, hardening fixes and a reasoned 19/20 editorial-quality assessment of the computational package. The score is not a probability of truth. No human domain review is recorded, so the editorial status remains draft under the project's existing rubric.
