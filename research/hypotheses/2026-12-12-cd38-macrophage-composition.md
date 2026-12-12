---
{
  "id": "OH-0001",
  "title": "Does macrophage abundance dominate age-associated Cd38 transcript signal in mouse liver?",
  "description": "A falsifiable reanalysis proposal separating recovered-cell composition from conditional expression.",
  "date": "2026-12-12",
  "updated": "2026-12-12",
  "status": "draft",
  "analysisStatus": "infeasible",
  "confidence": "low",
  "kind": "replication-refinement",
  "tags": [
    "aging",
    "CD38",
    "macrophages",
    "single-cell",
    "liver"
  ],
  "assumptions": [
    "Mouse identities and assay metadata are recoverable.",
    "Published cell labels permit a fixed macrophage definition.",
    "Recovered-cell fractions are interpreted as sampling-dependent quantities."
  ],
  "falsification": [
    "The upper uncertainty bound for the old-minus-young signal is nonpositive.",
    "The upper uncertainty bound for the abundance-dominance margin is negative."
  ],
  "sources": [
    "https://doi.org/10.1038/s42255-020-00305-3",
    "https://doi.org/10.1038/s42255-020-00298-z",
    "https://doi.org/10.1038/s41586-020-2496-1",
    "https://doi.org/10.1038/s41467-021-25960-2"
  ],
  "analysis": "../analyses/OH-0001/plan.md"
}
---

# Does macrophage abundance dominate age-associated Cd38 transcript signal in mouse liver?

**Draft proposal; the proposed dataset fails the eligibility criteria.** The executed metadata audit found only two 24-month liver mouse identifiers in each assay, below the minimum of four. The primary expression analysis was stopped before Cd38 values were accessed. This does not support or refute the biological prediction. See the [feasibility report](../analyses/OH-0001/feasibility.md).

The proposed refinement asks how much of the age-associated macrophage Cd38 transcript contribution in recovered liver cells is attributable to changing macrophage fraction versus changing mean expression within the annotated population. CD38 has been implicated in age-associated NAD changes, but this algebraic decomposition cannot establish a causal mechanism.

## Claim and scope

In a prespecified old-versus-young mouse liver comparison, the positive abundance component will exceed the combined absolute magnitudes of the conditional-expression and between-mouse covariance components. This is a prediction about captured cells and normalized RNA, not absolute tissue macrophage abundance, enzyme activity, NAD concentration or human aging.

## Mechanistic motivation

Age-associated inflammation can alter immune composition and macrophage transcriptional states. Both may raise the recovered-cell CD38 transcript signal. Covarrubias et al. already examined Cd38 in TMS liver Kupffer cells (Fig. 6d–i), and Chini et al. reported changes in both CD38-positive immune-cell fraction and per-cell signal. The specific symmetric decomposition is a possible audit/refinement of those findings, not a newly discovered compositional-versus-expression distinction. See the [verified evidence map](../literature/2026-12-12-cd38-evidence-map.md).

## Evidence ledger

| Claim | Primary source | Context | Grade | Limitation |
| --- | --- | --- | --- | --- |
| Senescence-associated signals and CD38-expressing macrophages contribute to NAD decline | Covarrubias et al. 2020 [1] | Mouse metabolic tissues and mechanistic experiments | B, provisional | Does not establish our dominance criterion; prior use of the atlas means this is not independent replication |
| CD38-positive immune accumulation and ectoenzyme activity affect NAD metabolism | Chini et al. 2020 [2] | Mouse tissues and experimental systems | B, provisional | Transcript counts are not enzyme activity |
| Aging changes cell composition and expression across tissues | Tabula Muris Consortium 2020 [3] | Mouse single-cell atlas | C | Dissociation and sampling affect recovered-cell fractions |
| Replicate-aware single-cell analysis is important for valid inference | Squair et al. 2021 [4] | Methodological benchmark | B for method | Does not guarantee valid inference in this cohort |

Grades are provisional, based on the targeted sources and access depth recorded in the review note.

## Rivals

- Expression induction or shifts among macrophage substates, rather than total macrophage fraction, dominate.
- Both effects are similar, offset one another, or vary by mouse.
- Age-dependent cell recovery, assay batch, sex or annotation differences drive the apparent signal.

## Assumptions and predictions

Use fixed cell labels defined independently of Cd38 expression, a single assay and mouse-level summaries. The hypothesis predicts positive old-minus-young contribution and positive abundance-dominance margin. A prespecified uncertainty interval entirely at or below zero for the signal, or entirely below zero for the margin, would contradict the respective prediction. Imprecision, missing metadata, or inadequate overlap are inconclusive, not evidence of absence.

## Test and feasibility

See [analysis plan](../analyses/OH-0001/plan.md), [feasibility report](../analyses/OH-0001/feasibility.md), and [source audit](../notes/OH-0001-source-audit.md). Official Tabula Muris Senis per-assay cell metadata were downloaded and audited; no gene-expression matrix was downloaded or examined. Both assays fail the prespecified animal-count floor. Zero-macrophage samples and the pooled/ambiguous identifier remain visible in the audit. The reusable inference tools have synthetic checks only.

## Novelty and limitations

Prior work has already linked CD38-expressing macrophages, inflammatory aging and NAD biology; Covarrubias et al. used Tabula Muris Senis. This is a replication/refinement candidate, not a new mechanism or independent replication. A targeted search cannot establish that the precise decomposition is unprecedented. A positive result would not identify causal recruitment, absolute tissue composition, protein activity or treatment effects. A negative result could be useful if sampling limitations are ruled out.

## Review and AI disclosure

AI-assisted proposal, source mapping and code generation, followed by separate AI source and metadata audits. No independent human domain review is recorded. Status: draft, low confidence for the exact dominance prediction; analysis status: infeasible. Real metadata were audited; no real expression result or biological validation exists. Merging the repository implementation does not change that status.

## References

1. Covarrubias AJ et al. Nature Metabolism (2020). https://doi.org/10.1038/s42255-020-00305-3
2. Chini CCS et al. Nature Metabolism (2020). https://doi.org/10.1038/s42255-020-00298-z
3. Tabula Muris Consortium. Nature (2020). https://doi.org/10.1038/s41586-020-2496-1
4. Squair JW et al. Nature Communications (2021). https://doi.org/10.1038/s41467-021-25960-2
