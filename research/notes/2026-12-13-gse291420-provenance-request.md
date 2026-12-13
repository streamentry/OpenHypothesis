# GSE291420 producer-provenance question

**Prepared:** 13 December 2026. **Status:** draft for external posting; not sent. **Related record:** OH-0002.

The existing [measurement audit](../analyses/OH-0002/measurement-audit/report.md) establishes the relationship between two supplied representations, while their upstream processing remains unresolved. The most direct way to resolve that question is the actual producer/export code or a documented count representation. This request concerns data interpretation, not a claim that the paper is incorrect.

## Intended destination

The public issue tracker of [ehningerd/Morsy-Scifo_et_al_mouse_aging_transcriptome](https://github.com/ehningerd/Morsy-Scifo_et_al_mouse_aging_transcriptome), the author-linked analysis-code repository. Read-only checks on 13 December 2026 found that the repository was not archived, issues were enabled, and no existing open or closed issue addressed the question. The observed last push was 14 January 2026. This identifies an available public contact surface; it does not establish that maintainers will respond.

Posting there would notify an outside repository's maintainers and requires the project owner's explicit authorization. The prepared text below can be reviewed as a complete message before that decision. No author has been contacted in preparing this draft.

## Exact proposed issue title

Clarification of GSE291420 liver normalization and the Table S1 export

## Exact proposed issue body

Hello,

We are documenting a reanalysis of the liver samples in GSE291420 and would like to verify the scale of the deposited values before interpreting them.

The file `GSE291420_Ageing-mouse-liver_Normalized-Counts.txt.gz` has a normalized-count filename, while GEO sample processing text describes supplementary gene counts as raw. The paper's Table S1 caption describes log-transformed normalized abundance.

Our bounded comparison found direct numerical equivalence between all 51,810 genes × 45 liver samples in that GEO file and Table S1's liver sheet, using `abs(observed - expected) <= 1e-10 + 1e-12 * abs(expected)`. The additional candidate relationship `Table S1 = log2(1 + GEO)` did not pass. Direct equivalence alone cannot determine whether both files already share an upstream transformation.

Could you point us to the exact code or export command that produced these two files, and clarify whether the supplied values are unlogged DESeq2-normalized counts, logged values (including base/pseudocount), or another representation? If available, the corresponding raw gene-count matrix and normalization parameters would let us reproduce the export directly.

The [frozen comparison, complete results and limitations](https://github.com/streamentry/OpenHypothesis/blob/v0.2.0/research/analyses/OH-0002/measurement-audit/report.md) are public. We have kept the measurement interpretation provisional and would preserve any clarification or correction with attribution.

Thank you.

## Response and stopping rule

A producer script plus pinned inputs/parameters would allow a separately frozen reconstruction test. A verbal description alone is useful documentary evidence but does not establish computational equivalence. If a raw count matrix is supplied, record its source, sample mapping, license/terms and checksum before inspecting target outcomes; preserve all earlier analyses as analyses of their originally declared supplied values. Do not silently relabel or rerun them on a new representation.

No response is currently recorded. Absence of a response would not demonstrate incorrect processing. This request is not external reproduction, human scientific review or validation of the biological hypothesis.
