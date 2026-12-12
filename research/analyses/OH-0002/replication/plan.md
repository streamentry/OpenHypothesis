# OH-0002: provisional directional repeat in GSE291420

Protocol version 1.0 | 2026-12-12 | Frozen before expression-value access

## Question and measurement

In the 45 deposited male wild-type liver samples from GSE291420, is a positive linear association of age with supplied Cd38 expression retained after adjustment for supplied Adgre1 and Csf1r expression?

This is a separate directional repeat in an independent cohort, with **provisional measurement semantics**. It does not amend the frozen GSE132040 analysis and is not independent confirmation on an established equivalent measurement scale. The independent raw-count replication gate remains unresolved.

The file is named `GSE291420_Ageing-mouse-liver_Normalized-Counts.txt.gz`. The paper describes DESeq2 normalization, but GEO processing text calls its supplementary matrix raw counts. Public author code does not establish how this file was exported. Analyze the supplied finite nonnegative values with `log2(1 + value)` and **do not renormalize, round to integers, or claim their exact normalization is known**. Even integer-valued data would not resolve the conflict. No raw-count or read-depth threshold is valid for these unresolved units.

The target is a descriptive association on supplied expression values. Marker RNA does not identify macrophage fractions. Neither coefficient persistence nor attenuation identifies cell-intrinsic regulation, mediation, protein activity, NAD concentration, treatment effects or causality.

## Prior access and freeze

Before drafting, the reviewer accessed the primary paper's methods/data availability, GEO metadata, author code and only the matrix's first decompressed sample-name line. No expression-row identifiers, numeric expression values, target distributions, age slopes or marker correlations were inspected. The scientific premise and primary-study protocol were already known.

Review and commit this plan, [protocol.json](protocol.json), [samples.csv](samples.csv), the cohort-screen note and candidate manifest to public GitHub before downloading numeric expression values. Record that commit in execution provenance. Preserve the protocol after outcome access; any amendment must be separately dated and state whether outcomes were known. A favorable result must not trigger a normalization reinterpretation or a relaxed decision rule.

## Source, cohort and unit

Source: Morsy et al. (2026), [doi:10.1111/acel.70357](https://doi.org/10.1111/acel.70357), [GSE291420](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE291420). The processed liver file was reachable by HTTP HEAD and measured 6,336,587 compressed bytes. Record the compressed SHA-256 after download. Its observed 649-byte sample header has SHA-256 `19c82f1ccba79e0b150bd0bd42cec67d843a1c3bccb5dbfffd09f29122881a9c`.

Include all 45 mapped liver records: ages 3, 5, 8, 14, 20 and 26 months with n=7, 9, 8, 9, 7 and 5, respectively. All are male, wild type and C57BL/6J. One liver sample per animal is supported by the paper's N=45 design and distinct deposited liver identities; unique sequencing identifiers alone would not establish independence. Cage/litter relationships remain unverified.

Use the exact sample map in `samples.csv`, in matrix-header order. Five columns have explicit terminal `b` aliases: `Lv_5M_c2254b`, `Lv_5M_c2275b`, `Lv_8M_c1358b`, `Lv_14M_c2634b`, and `Lv_20M_c3580b`. Removing only those five suffixes yields unique matches to GEO by recorded age and the `c` code. The suffix meaning is unknown; these are not additional replicates. Do not infer treatment, cage or batch from `ET`, `c`, `b` or submission order. A new/unmatched column, duplicate mapping or conflicting age stops analysis.

The paper reports age-balanced collection across two days, but sample-level day assignments and library/flowcell batches are unavailable. No technical-batch model will be invented. Mice were housed two to five age-matched animals per cage, and humane endpoints removed some animals before later ages. These design limitations constrain inference even if all computational gates pass.

## Input and availability gates

The header has 45 quoted, tab-separated sample names and no gene-column label. Each expression row must contain 46 fields: one gene identifier plus 45 numeric values. Reject a missing, negative or nonfinite value, duplicate source identifier, inconsistent width, mismatched sample or all-zero sample column. Do not exclude animals based on target values or residuals.

The three fixed genes are Cd38 (`ENSMUSG00000029084`), Adgre1 (`ENSMUSG00000004730`) and Csf1r (`ENSMUSG00000024621`). Permit either exact Ensembl identifiers with an optional terminal numeric version or exact official symbols `Cd38`, `Adgre1`, `Csf1r`. All three must use one consistent identifier scheme and match once each. Duplicate canonical Ensembl IDs or ambiguous target mappings stop analysis. Numeric row indices are not gene identifiers. Report source gene-row count and identifier scheme; do not select a replacement gene.

Each fixed gene must be positive in at least half the retained samples, rounded up, and nonconstant after transformation. Apply this rule to all three genes in every subset, including single-marker fits. This is an availability/variation gate in supplied units, not a raw-count depth check. The primary study's threshold of 10 raw counts does not apply here.

## Primary models and inference

Set `a = (age_months - 3) / 12`; transform each fixed gene with `log2(1 + value)`. Fit intercepts and these two OLS models:

1. `logCd38 ~ a`.
2. `logCd38 ~ a + logAdgre1 + logCsf1r`.

Use stable QR/SVD least squares. For full-rank least-squares pseudoinverse `B`, residuals `e` and leverages `h`, HC3 covariance is `B diag((e/(1-h))^2) B'`. Construct two-sided 97.5% t intervals for each primary age slope using residual df `n - rank(X)`. The Bonferroni joint confidence is nominally 95% when individual coverage assumptions hold. HC3/t inference is approximate and does not account for unrecorded cage dependence.

Require at least 20 animals, four distinct ages, full column rank, 10 residual degrees of freedom, finite nonzero coefficient standard errors, all leverages below `1 - 1e-10`, and condition number no greater than `1e8` after dividing nonconstant columns by population standard deviations without centering. A failed primary gate makes the analysis infeasible. Report coefficients, intervals, residual df, leverage and condition numbers. `2^beta` is not an exact biological fold change under the pseudocount transformation.

## Prespecified sensitivities

Keep the supplied values fixed; estimate no size factors. Refit after each specified subset. All availability and fit gates apply to every sensitivity.

| ID | Specification | Fits |
| --- | --- | ---: |
| R1 | Age plus Adgre1 alone, then age plus Csf1r alone | 2 |
| R2 | Restrict to ages 3–20 months, excluding all five 26-month animals; repeat both primary models in n=40 | 2 |
| R3 | Leave each of the 45 animals out once; repeat both primary models | 90 |

There are 94 required sensitivity age-slope fits and two primary fits. Sensitivity intervals are descriptive. Every required fit must be estimable and its age slope positive for the supportive classification. A failed fit is retained rather than omitted. No data-driven genes, cutoffs, normalization, batches or exclusions may be added.

Additionally report the full-cohort Spearman correlation between age and supplied Cd38 values, using average ranks for ties. This is a descriptive monotonicity diagnostic, not an additional hypothesis test or classification gate. No partial-correlation analysis is planned.

## Decision rules

Apply in order:

1. **Infeasible:** primary identity, input, availability or model gates fail.
2. **Contradiction of the narrow positive prediction on supplied values:** either valid primary age interval has an upper bound at or below zero.
3. **Provisional directional support on supplied values:** both primary age intervals have lower bounds above zero, all 94 sensitivity fits are estimable, and every sensitivity age slope is positive.
4. **Inconclusive:** every other outcome, including positive estimates with intervals crossing zero, sensitivity sign reversal or an unavailable required fit.

The measurement-provisional label persists regardless of the statistical result. The unresolved independent raw-count replication gate cannot become passed merely because signs agree. Compare direction and uncertainty while preserving separate study outcomes and scales; do not pool coefficients. Disagreement with GSE132040 is retained, not resolved by selecting the favorable cohort. Batch, cage, survivor selection, age ranges and preprocessing remain possible explanations rather than proven causes.

## Execution and release

Publish extraction/analysis code, pinned runtime, source/checksum manifest, complete sample map, derived target values, all primary/sensitivity outputs, a figure and execution provenance. Raw source matrices remain local. A separate reviewer must examine implementation and results; that is software/methods review, not human scientific review. Editorial status remains draft until a human review is recorded. Completing this repeat does not establish adoption, citation impact, experimental validation or human-health benefit.
