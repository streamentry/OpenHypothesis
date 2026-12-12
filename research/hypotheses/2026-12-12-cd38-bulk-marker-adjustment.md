---
{
  "id": "OH-0002",
  "title": "Does liver Cd38 RNA retain an age association after macrophage-marker adjustment?",
  "description": "A prespecified bulk RNA analysis in adult male mice, with marker-proxy and housing-confounding limits.",
  "date": "2026-12-12",
  "updated": "2026-12-12",
  "status": "draft",
  "analysisStatus": "planned",
  "confidence": "low",
  "kind": "replication-refinement",
  "tags": ["aging", "CD38", "macrophages", "bulk-RNA", "liver"],
  "assumptions": [
    "The primary study design and unique liver source records support animal-level replication.",
    "Median-ratio normalization and a log-linear model adequately describe the declared RNA association.",
    "Adgre1 and Csf1r are imperfect transcript covariates, not validated measurements of macrophage abundance."
  ],
  "falsification": [
    "A valid prespecified age-coefficient interval entirely at or below zero contradicts the positive conditional prediction.",
    "Intervals crossing zero, failed sensitivity fits or sensitivity sign reversals leave the prediction inconclusive."
  ],
  "sources": [
    "https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE132040",
    "https://doi.org/10.1038/s41586-020-2499-y",
    "https://doi.org/10.1038/s42255-020-00305-3",
    "https://doi.org/10.1038/s42255-020-00298-z",
    "https://doi.org/10.1186/gb-2010-11-10-r106"
  ],
  "analysis": "../analyses/OH-0002/plan.md"
}
---

# Does liver Cd38 RNA retain an age association after macrophage-marker adjustment?

**Draft; analysis planned before expression access.** This separate question asks whether an age association in bulk liver Cd38 RNA remains after including Adgre1 and Csf1r transcript covariates. The fixed cohort contains 35 adult male liver source records across nine ages. The [protocol](../analyses/OH-0002/plan.md) specifies all models, failure rules and sensitivity analyses before count-matrix access. The [metadata audit](../analyses/OH-0002/feasibility.md) records cohort provenance and limitations.

## Claim and scope

The prespecified prediction is positive age coefficients in both an age-plus-plate model and a model additionally adjusting for two macrophage-associated transcripts. Conditional support requires both primary uncertainty intervals above zero and positive coefficients throughout a fixed sensitivity family. The claim concerns the deposited cohort's RNA association. It is not a test of OH-0001's abundance-dominance decomposition.

## Mechanistic motivation and rivals

Covarrubias et al. and Chini et al. already linked CD38, immune cells, inflammation and NAD biology. Tissue-level Cd38 RNA could vary with immune-cell abundance, transcriptional state, other expressing cell types or technical factors. Marker covariates offer a limited robustness check: they cannot separate those mechanisms. Marker regulation by age, measurement error, a shared normalization denominator or conditioning on a mediator can change the age coefficient without identifying a biological pathway. See the [verified prior-work evidence map](../literature/2026-12-12-cd38-evidence-map.md).

The original bulk study's oldest animals had a different duration of exposure to the housing facility and diet. A housing-threshold sensitivity can describe fragility but cannot remove this causal ambiguity. Unrecorded litter/cage relationships and incomplete batch metadata also limit inference. See the [source study](https://doi.org/10.1038/s41586-020-2499-y), Methods: Mice and Organ Collection and Data Analysis.

## Test and disconfirmation

Analyze all valid adult male 3–27-month deposited liver libraries. Normalize the counts across animals, transform with a fixed log pseudocount and fit the two declared models using animal-level uncertainty. An interval wholly nonpositive contradicts the corresponding positive association prediction. Imprecise intervals, failed eligibility or robustness gates, and sensitivity sign reversals are retained as inconclusive outcomes. No result is interpreted as biological validation or a therapeutic recommendation.

## Prior work and novelty

This is a replication/refinement of known CD38 and aging observations, with no established novelty claim. GSE132040 belongs to the Tabula Muris Senis research program, so agreement with related atlas analyses would not constitute independent replication. Any independent dataset needs verified sample identities, target coverage and its own frozen protocol.

## Review and AI disclosure

AI assisted the source audit, independent-cohort screen, protocol design and implementation. A separate AI methods critique required explicit normalization refits, rank/leverage checks, a complete sensitivity decision rule and a noncausal interpretation. No human domain review is recorded. The editorial status remains draft regardless of the computational outcome.
