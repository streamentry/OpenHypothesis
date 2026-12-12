# OH-0002: exploratory diagnostic for a common sample multiplier

**Date:** 12 December 2026. **Evidence role:** post-outcome exploratory diagnostic. This plan is written after the original GSE291420 supplied-value repeat and its negative marker-adjusted result were known. It is not an outcome-blind replication, a new independent dataset, or a way to change the earlier classification. Freeze this plan and its configuration publicly before computing the new log-ratio outcomes.

## Question and purpose

Does the archived 45-animal cohort show an age association in Cd38 relative to a fixed geometric mean of Adgre1 and Csf1r? The aim is to test sensitivity to one specified class of measurement ambiguity: a positive multiplicative factor common to all genes within an animal. The exact author-export provenance remains a separate question.

For animal `j`, define:

```text
y[j] = log2(Cd38[j]) - 0.5*log2(Adgre1[j]) - 0.5*log2(Csf1r[j])
a[j] = (age_months[j] - 3) / 12
```

If every gene value in animal `j` is multiplied by the same positive `s[j]`, its contributions to `y[j]` cancel exactly. A fixed positive factor specific to each gene changes only the outcome intercept, leaving the age slope unchanged. This algebra does not cover nonlinear processing, sample-by-gene transformations or sample-dependent effective gene lengths. It also does not establish that the deposited data underwent any particular transformation.

Use **no pseudocount**: an added constant would break the claimed exact invariance. No inferred raw counts, read-depth filter, new size-factor estimation, fitted marker weights, sample exclusion or new batch variable is allowed. The equal marker weights are fixed here and must not be tuned after seeing results.

## Fixed inputs and eligibility

The inputs are the original published GSE291420 sample map and archived supplied values in `../replication/sample-derived.csv`, pinned by byte count and SHA-256 in `protocol.json`. The parent result, execution and source-manifest hashes are also pinned. Values are inherited from an already executed analysis; this reuse is explicitly disclosed. The original source matrix remains the checksum-pinned GEO file, not a newly measured experiment.

Require exact agreement with all 45 fixed sample identities and their ages, sex and genotype. Age counts remain 3 months: 7; 5: 9; 8: 8; 14: 9; 20: 7; 26: 5. Preserve the five previously documented terminal-`b` aliases without further interpretation. Every retained value of all three targets must be finite and strictly positive. A nonpositive value stops this diagnostic; it is never repaired with a pseudocount or dropped animal. Require the parent record's measurement-provisional flag.

The implementation must check all pinned input hashes and compare the current plan/configuration with their public freeze. It must not rewrite any original, independent-repeat or post-QC output. A verification mode must recompute and compare the new outputs without downloads or writes.

## Fixed model and uncertainty

The single primary fit within this exploratory diagnostic is `y ~ intercept + a`. Use the existing reviewed OLS/SVD and HC3 implementation with residual-degree-of-freedom Student-t **95% two-sided intervals**. This is one exploratory primary contrast; its interval is distinct from the original repeat's two 97.5% primary intervals. Sensitivity intervals remain descriptive. Do not infer calibrated family-wide coverage across the historical analyses or the post-outcome choice of this contrast.

Retain the existing fit gates: at least 20 animals, four distinct ages, 10 residual degrees of freedom, full column rank, scaled condition number at most `1e8`, maximum leverage below `1 - 1e-10`, and finite positive age standard error. Record the design terms, coefficient vector, HC3 covariance, residuals, leverage and exact sample membership. The deposited cohort has no verified technical-batch or cage mapping suitable for these models; the diagnostic does not resolve that dependence or confounding.

## Complete sensitivity family and stopping rule

Compute exactly **48 sensitivity fits**, without selecting models by outcome:

1. Two full-cohort single-marker ratios: `log2(Cd38/Adgre1)` and `log2(Cd38/Csf1r)`.
2. The equal-weight primary ratio in the 40 animals aged 3–20 months.
3. Forty-five leave-one-animal-out refits of the equal-weight primary ratio.

Retain every failed fit with its reason. If the primary fit fails, report `analysis_infeasible`. Otherwise report `negative_relative_association` only when its 95% upper endpoint is below zero and all 48 sensitivities are estimable with negative age slopes. Report `positive_relative_association` only for the analogous lower-endpoint/positive-slope rule. All other cases are `inconclusive`. Display the primary interval and every sensitivity result even when the aggregate rule is inconclusive. These descriptive labels are not support/contradiction classifications for the original OH-0002 prediction.

After this one fixed family, stop. A surprising or unfavorable result does not authorize different marker weights, pseudocounts, exclusions, cutoffs or additional model searches. A future question needs its own rationale and disclosure.

## Interpretation and review

This is a relative transcript contrast. Its fixed marker weights define a different estimand from the previous regression's learned marker coefficients; it cannot validate or correct that conditional coefficient. Changes in either marker's regulation, expressing-cell mixture or measurement can change the ratio. Equal marker weights are a declared convenience, not a validated macrophage-number estimator. Even a stable negative result does not establish an unconditional decline in Cd38, a cell-intrinsic effect, macrophage abundance, CD38 protein activity, NAD depletion or causality.

The source cohort is observational, male-only, cross-sectional and subject to incomplete cage/batch information and survivor selection. The diagnostic can address the specified common-multiplier ambiguity while leaving these rivals intact. The author-export measurement status remains provisional until independently documented by source evidence.

Publish the complete result, per-sample ratios, all 49 model outputs, execution provenance and a separate review. Meaningful implementation checks must include exact common-scale cancellation, invariance of the slope under fixed gene multipliers, rejection of nonpositive inputs, complete sensitivity membership and read-only verification. A separate numerical calculation should check the reported fits. Preserve editorial draft status and disclose the shared-model AI review; reproducible arithmetic does not supply human editorial or biological validation.
