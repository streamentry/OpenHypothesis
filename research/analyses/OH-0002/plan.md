# OH-0002: age-associated liver Cd38 RNA after marker adjustment

Protocol version 1.0 | 2026-12-12 | Frozen before expression access

## Question and decision

In the deposited adult male liver samples from GSE132040, is the positive linear association between age and bulk Cd38 RNA retained after adjustment for two macrophage-associated transcripts, Adgre1 and Csf1r?

This is a **separate descriptive replication/refinement**, not a substitute test of OH-0001. Marker RNA is not a cell count. Neither a retained nor an attenuated coefficient identifies recruitment, a cell-intrinsic mechanism, protein activity, NAD concentration or a treatment effect. Age and housing/diet history are partly confounded in this cohort. The target is a conditional association in these deposited samples, not an intrinsic causal effect of aging.

The biological and analytical motivation predates access to the count matrix. Prior CD38 aging papers already discuss immune-cell accumulation and expression changes. There is no claim that this mechanism, gene or dataset comparison is novel. The useful output is an auditable test of a specific conditional prediction, including failures and null results.

## Freeze and prior information

Before freezing, we inspected the GEO series/sample descriptions, metadata, primary study methods, gene identifier records and an independent-cohort screen. We knew the established literature on CD38 and aging. **No count-matrix values, target-gene outcomes or correlations were inspected.** This is a prospective analysis plan within a reanalysis project, not a registered report or blinded discovery study.

The protocol and machine-readable [configuration](protocol.json) must be committed to public GitHub history before the expression download. Record that commit in the execution provenance. Preserve this file unchanged after outcome access; any amendment goes in a separately dated file with its reason and whether outcomes had been seen. A parsing bug fix must not silently change the estimand or decision rules.

## Sources and units

- Dataset: [GSE132040](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE132040), *Tabula Muris Senis: Bulk sequencing*.
- Study: Schaum et al., *Ageing hallmarks exhibit organ-specific temporal signatures*, [doi:10.1038/s41586-020-2499-y](https://doi.org/10.1038/s41586-020-2499-y). Primary methods were accessed through the NCBI BioC representation of PMC7757734.
- Metadata: `GSE132040_MACA_Bulk_metadata.csv.gz`, SHA-256 `d2cb023abc8399401e227da38d040a15ab4395cee10dca36a812fa59399b4430`, 17,294 bytes.
- Counts: `GSE132040_190214_A00111_0269_AHH3J3DSXX_190214_A00111_0270_BHHMFWDSXX.csv.gz`, downloaded directly from the GEO supplementary directory after freeze. Record size and SHA-256 before parsing; retain locally, without redistributing the source matrix.
- Unit: one liver source record per animal, supported by the primary paper's sampling design and uniqueness of liver sample/source/SRA/BioSample identifiers. There is no global mouse-ID field. Do not infer cross-organ donor pairs from numeric source-name suffixes; those suffixes conflict in age/sex across organs. Unrecorded litter/cage relationships remain a limitation.

## Cohort fixed using metadata

Include only source tissue `Liver`, sex `m`, ages 3, 6, 9, 12, 15, 18, 21, 24 and 27 months. The metadata contains **35** such source records: four per age except three at 24 months. Exclude the 1-month developmental group, all female samples and all other organs before expression access. Do not add a sex-pooled analysis after seeing a result.

All 35 eligible records must join exactly once to the count matrix. Duplicate identifiers, a missing eligible column, invalid counts, a zero assigned-count library or an unexplained identity conflict stop the primary analysis. Do not discard samples based on Cd38 values, model residuals or whether exclusion improves significance.

The primary analysis retains all eligible, valid deposited libraries. The source authors excluded samples with fewer than four million **uniquely mapped** reads, but this metadata does not supply that quantity or a verified exclusion list. We therefore cannot claim to reproduce their final 50-liver cohort. A separately specified sensitivity requires at least four million **gene-assigned** counts. These thresholds are not equivalent.

## Expression and normalization

Use the deposited nonnegative integer gene counts. Select the 35 liver columns by exact metadata sample names, retaining the metadata order. Ensembl gene identifiers may have a terminal numeric version suffix removed; duplicate resulting identifiers are an error. HTSeq summary rows beginning `__` and ERCC spike-in identifiers matching `ERCC-` followed by exactly five digits are excluded from gene totals and normalization; report any such rows. Gene-assigned totals therefore mean mouse Ensembl gene counts. This ERCC provision was added before the freeze because the GEO reference is named `mm10plus`, without inspecting the matrix. Other unexpected gene identifiers are reported and stop analysis rather than guessed or remapped.

Here, metadata order means the original source CSV's row order. The separately sorted candidate CSV must contain the identical set of samples and identifiers; its row order does not define the matrix order.

The three fixed mouse gene IDs, checked against NCBI Gene, are:

| Role | Symbol | Ensembl ID | NCBI Gene |
| --- | --- | --- | --- |
| Outcome | Cd38 | ENSMUSG00000029084 | [12494](https://www.ncbi.nlm.nih.gov/gene/12494) |
| Covariate | Adgre1 (F4/80, Emr1) | ENSMUSG00000004730 | [13733](https://www.ncbi.nlm.nih.gov/gene/13733) |
| Covariate | Csf1r | ENSMUSG00000024621 | [12978](https://www.ncbi.nlm.nih.gov/gene/12978) |

Estimate median-ratio size factors across the included samples: for each gene positive in every included sample, calculate its geometric mean; each sample's size factor is the median of its count/geometric-mean ratios. Rescale the size factors to geometric mean one. Require at least 1,000 all-positive reference genes and finite positive size factors. This uses the normalization principle of [Anders and Huber (2010), equation 5](https://doi.org/10.1186/gb-2010-11-10-r106); it is **not a DESeq differential-expression analysis**.

Use `log2(1 + count / size_factor)` separately for Cd38, Adgre1 and Csf1r. The pseudocount is exactly one. The primary models require each of these genes to have at least 10 raw counts in at least half of the included animals, rounded up; otherwise the proposed log-linear analysis is considered insufficiently supported by count depth, and no supportive classification is allowed. Report the failure, including the raw count distribution.

For every subset sensitivity and every leave-one-animal-out fit, **re-estimate normalization from all retained genes in the retained samples**. Do not inherit size factors from the full cohort. For the counts-per-million sensitivity, use `log2(1 + 1e6 * count / gene_assigned_library_total)`, with the same transformation for both marker covariates.

## Primary models

Let `a = (age_months - 3) / 12`, so coefficients are per 12 months. Include an intercept and categorical sample-name plate labels (`Plate1`, `Plate2`, `Plate3`; lexicographically first observed label is the reference). These labels are consistent with library plates but are not verified complete technical-batch identifiers. Model them as literal potential technical covariates; do not claim all batch effects are controlled.

1. **Age model:** `logCd38 ~ a + C(plate_label)`.
2. **Marker-adjusted model:** `logCd38 ~ a + C(plate_label) + logAdgre1 + logCsf1r`.

Estimate ordinary least squares and HC3 heteroskedasticity-robust covariance. Specifically, with `B = (X'X)^(-1) X'`, residuals `e` and leverages `h`, covariance is `B diag((e/(1-h))^2) B'`. Use a two-sided Student-t critical value with `n - rank(X)` residual degrees of freedom and marginal confidence level **97.5%** for each primary age coefficient. The two intervals provide a **nominal** Bonferroni family confidence level of at least 95% if their individual coverage assumptions hold. HC3/t inference in 35 animals is approximate; neither the t reference nor nominal coverage is exact or guaranteed. The covariance formula is documented in the [statsmodels HC3 reference](https://www.statsmodels.org/v0.14.4/generated/statsmodels.regression.linear_model.OLSResults.HC3_se.html).

Use numerically stable least squares/QR or SVD, not a fragile normal-equation inverse for coefficient estimation. Check finite inputs, full column rank, at least 20 animals, at least four distinct ages, at least 10 residual degrees of freedom, and all leverages below `1 - 1e-10`. Report the condition number after scaling nonconstant design columns to unit standard deviation; values above `1e8` make the fit unestimable. Inspect metadata-only age/plate overlap before opening outcomes, and report marker collinearity when the model runs. A zero/nonfinite coefficient standard error is an inference failure, not a zero-width proof.

Report both age estimates, uncertainty intervals, sample sizes, residual degrees of freedom, leverage, fit diagnostics and all covariate coefficients. Changes in age coefficients are descriptive; do not call their difference a mediated effect or the fraction of aging explained by macrophages. Do not interpret `2^beta` as an exact fold change because the response includes a pseudocount.

## Prespecified sensitivity family

Each sensitivity reports the age coefficient, interval and any failure. Intervals in this family are descriptive and do not create additional confirmatory claims.

| ID | Specification |
| --- | --- |
| S1 | Repeat both primary models with counts-per-million normalization |
| S2 | Median-ratio model with age, plate and Adgre1 only; then age, plate and Csf1r only |
| S3 | Median-ratio age-only and age-plus-both-markers models, omitting plate labels |
| S4 | Add `I(age_months > 18)` to each primary model as a coarse housing-regime sensitivity; this does not identify an unconfounded age effect |
| S5 | Repeat both primary models in samples with at least 4,000,000 gene-assigned counts, re-estimating normalization |
| S6 | Repeat both primary models restricted to ages 3–18 months, re-estimating normalization |
| S7 | Leave each animal out once; re-estimate normalization and both primary models in each of the 35 remaining-sample sets |

The minimum sample/rank/degrees-of-freedom/count rules apply to each sensitivity fit. Any failed or unestimable sensitivity is retained and prevents a claim of robustness. Do not skip it or replace it with a favorable specification. Plot individual observations and age-group summaries; a nonlinear smoother is not a substitute primary model. Do not add a genome-wide screen, choose alternative genes, or optimize age cutoffs using these results.

The count-depth gate applies to all three fixed genes in every retained subset, including the single-marker specifications. The family contains 82 sensitivity fits: 12 in S1–S6 and 70 in S7, in addition to the two primary fits.

## Decision rules and stopping conditions

Apply in this order:

1. **Analysis infeasible:** source identity, count validation, primary normalization, primary count-depth or primary fit gates fail. Retain the evidence and failure reason; do not compute a new primary test to obtain a result.
2. **Contradiction of the narrow positive prediction:** either valid primary age interval has an upper bound at or below zero. Report which prediction is contradicted. This is not a refutation of general CD38 biology.
3. **Conditional support:** both primary age intervals have lower bounds above zero, every fit in S1–S7 is estimable, and every reported sensitivity age coefficient is positive. This demanding robustness rule was chosen before outcomes. It does not establish causal mechanism or independent replication.
4. **Inconclusive:** every other outcome, including positive estimates with intervals crossing zero, sensitivity sign reversal or unavailable robustness checks. Do not label an inconclusive result as evidence of no effect.

No p-value-based model selection, target-dependent exclusion or post hoc relaxation is allowed. There is no ongoing stopping based on significance: analyze the fixed deposited cohort once with the declared family.

## Reproducibility and release

Publish the plan/configuration, metadata audit, source/checksum manifest, extraction and analysis code, pinned environment, sample-level derived table, full model/sensitivity outputs, figure and execution record. Raw public matrices remain local. A deterministic result verification command must reproduce committed numerical outputs within declared floating-point tolerances; live network downloads do not run on every PR.

Synthetic checks should cover normalization, known linear coefficients and independently calculated HC3 uncertainty, invalid data/identity handling, rank/leverage failure, subset normalization and conservative classification. A separate AI reviewer must inspect the actual result and code; that is a software/methods audit, not independent biological replication or human peer review.

The independent-cohort screen is outcome-blind and separately reported. No suitable replication is assumed. Similar analyses of the same GSE132040 data are not independent validation. A new cohort requires a separate frozen protocol before target inspection.

The hypothesis remains editorially **draft** until a human scientific review is recorded, while the analysis status may be `completed` with a separate outcome. Publication of a negative/inconclusive draft and successful checks completes a reproducible computational research cycle; it does not complete the project's 12–24-month adoption, citation or experimental-validation mission.
