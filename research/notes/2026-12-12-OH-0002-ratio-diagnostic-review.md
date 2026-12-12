# OH-0002 ratio diagnostic: code and numerical review

Date: 2026-12-12. Reviewer: a separate ChatGPT agent pass, identified by the session as GPT-6 Astra Pro. Task: audit the frozen diagnostic, implementation, fixed sensitivity family and all real numerical outputs using a separately implemented calculation. This reviewer did not implement the diagnostic runner. The author and reviewer use the same model; this is AI-assisted methods/software review, not independent biological evidence or human editorial approval. Responsible human reviewer: none recorded. Editorial status remains **draft**.

## Conclusion

**No blocking implementation or numerical discrepancy was found.** All 49 recorded models agree with an independent 80-decimal-digit calculation. The frozen classification is correctly `negative_relative_association`: the primary 95% interval is below zero and all 48 specified sensitivity slopes are estimable and negative. This classification applies only to the post-outcome relative-expression diagnostic and does not change the earlier OH-0002 analyses.

Two sensitivity intervals cross zero: the Csf1r-only ratio and the age 3–20-month subset. Agreement in slope direction must not be described as every sensitivity interval excluding zero.

## Scope, provenance and access

The reviewer read the complete [plan](../analyses/OH-0002/normalization-robustness/plan.md), [protocol](../analyses/OH-0002/normalization-robustness/protocol.json), [runner](../../tools/bulk_ratio_diagnostic.py), [focused tests](../../tools/tests/test_bulk_ratio_diagnostic.py), [result JSON](../analyses/OH-0002/normalization-robustness/results.json), [sample export](../analyses/OH-0002/normalization-robustness/sample-derived.csv), [model export](../analyses/OH-0002/normalization-robustness/model-results.csv) and [execution record](../analyses/OH-0002/normalization-robustness/execution.json). The five archived parent inputs were inspected and their byte counts, SHA-256 values and exact bytes checked against the pinned parent release. The shared fit implementation and parent identity validator were also inspected. No new expression matrix was extracted, no additional statistical contrast was searched, and no Table S1 numerical values were inspected for this review.

| Reviewed artifact | SHA-256 or identity |
| --- | --- |
| Public plan/configuration freeze | [`b9ccd7e403fb959ef98b46ecda00e93aa4750de0`](https://github.com/streamentry/OpenHypothesis/commit/b9ccd7e403fb959ef98b46ecda00e93aa4750de0) |
| Plan | `0c71c89ecf821df44dc1354c705be8c73f3be5add9f417dd4f42b9c57c28c7ed` |
| Protocol | `c99e4e0db0606ecc50827a86e9969783d8ea536c7dfd0ac38d33257239377245` |
| Diagnostic runner | `5efe2898d9573b7baa8e6af520c7f53e2b4107733dd3e10d414b46c12efe79c4` |
| Result JSON | `61271a1be8fc9bcdbcff685a91a45727ec0d1743b5f353aa00a60c14b7ee4af7` |
| Model CSV | `cd3263af83d9a364072d0f66b7e9517ea03206b2eb1b6115cc397cdbc72700df` |
| Sample CSV | `4bde5e788ffd925add755c1a98bbdbaf4b7d9ab7bdfd7aed13b53d72115b8a98` |

The current plan/configuration are byte-identical to the freeze. The five parent inputs remain byte-identical to release commit `eb0f91bf9b45605fee83a203913a65fc9c9589b5`. The result and execution provenance agree, authenticate the current engine/dependencies and identify the same frozen inputs. All three recorded output hashes match their files.

## Identity, eligibility and model inventory

All 45 sample identities, their order and every metadata field agree across the frozen sample map, archived derivative, parent result and new outputs. Source-title and matrix-column ages agree, allowing the already documented whitespace/case conventions. The six age groups contain 7, 9, 8, 9, 7 and 5 animals at 3, 5, 8, 14, 20 and 26 months. All are recorded as male and WT. The five terminal-`b` aliases are preserved without new biological interpretation. Unique recorded identifiers do not establish absence of shared cages or other unrecorded dependence.

Every target value is finite and strictly positive. Minimum supplied values are Cd38 `62.6013520534112`, Adgre1 `20.1905063398578` and Csf1r `33.3200744800414`. No pseudocount, extra normalization, animal exclusion or fitted marker weight was introduced.

The reviewer reconstructed the model inventory from the plan and sample map, rather than accepting output membership: one primary equal-marker contrast, two full-cohort single-marker ratios, one 40-animal age-3–20 subset and 45 leave-one-animal-out refits. Every omission occurs once; each leave-one-out fit retains 44 animals. All 49 fit IDs, selected indices, sample names/accessions, design matrices, weights, rank, residual degrees of freedom and evidence-role fields match. The model CSV contains exactly 98 coefficient rows. All actual fits pass the declared eligibility gates; the largest scaled condition number is `3.052001626619057` and largest leverage is `0.11250380981408108`.

## Independent calculation

The reviewer used Python 3.12.16 and mpmath 1.3.0 at 80 decimal digits, parsing supplied decimal values directly from the pinned parent CSV. No project analysis module or `fit_hc3` function was imported. For each independently reconstructed subset, the calculation used scalar closed-form two-column OLS. With `x = (age - 3)/12`, `d_i = x_i - mean(x)` and `Sxx = sum(d_i²)`, the slope is `sum(d_i * (y_i - mean(y)))/Sxx`; the intercept follows from the sample means.

Leverage was calculated as `h_i = 1/n + d_i²/Sxx`. The coefficient influence vector was `q_i = (1/n - mean(x)*d_i/Sxx, d_i/Sxx)`. HC3 covariance was then summed explicitly as `sum(q_i q_i' * e_i²/(1-h_i)²)`. The Student-t 0.975 quantile was obtained by bisection of the regularized incomplete-beta CDF for each residual degree of freedom, independently of the runner's SciPy quantile call. The reference checked both coefficients, their errors and intervals, the full covariance, all fitted values/residuals/leverages, per-sample ratios, designs and diagnostics.

| Comparison across all 49 fits | Maximum absolute difference |
| --- | ---: |
| Coefficients | `6.38e-16` |
| HC3 covariance elements | `6.33e-17` |
| Standard errors | `1.82e-16` |
| Interval endpoints | `1.06e-15` |
| Student-t critical values | `4.44e-16` |
| Fitted values | `6.61e-16` |
| Residuals | `1.74e-15` |
| Leverages | `9.89e-17` |
| Response/sample ratios | `1.44e-15` |

All differences are below the declared absolute verification tolerance of `1e-10`, without needing its relative allowance.

| Fit | Animals | Age slope per 12 months | HC3 standard error | 95% interval |
| --- | ---: | ---: | ---: | --- |
| Primary equal-marker ratio | 45 | −0.38523818 | 0.15905263 | [−0.70599838, −0.06447797] |
| Cd38/Adgre1 ratio | 45 | −0.58835806 | 0.21756673 | [−1.02712319, −0.14959294] |
| Cd38/Csf1r ratio | 45 | −0.18211829 | 0.23548123 | [−0.65701145, 0.29277487] |
| Equal-marker ratio, ages 3–20 | 40 | −0.36785665 | 0.22681298 | [−0.82701551, 0.09130221] |

The 45 leave-one-out slopes range from `−0.44437456` to `−0.31593290`. All 48 sensitivity slopes are negative; the two intervals identified above are the only sensitivity intervals crossing zero. The classification was also reconstructed directly from the frozen primary-interval/all-sensitivity-sign rule.

## Invariance and failure handling

Each contrast's log weights sum to zero, so an arbitrary positive factor common to all three genes within a sample cancels algebraically. Fixed positive gene-specific factors add a constant to the response and therefore change only the intercept. On the real archived values, separate high-precision rescaling checks reproduced the expected identities: maximum common-scale response discrepancy was `4.56e-79`; across all 49 fits, fixed-gene rescaling changed the age slope by at most `4.22e-81` and age standard error by at most `7.91e-82`. These tiny discrepancies are finite-precision arithmetic, not residual biological effects.

All **14 focused synthetic tests passed**, covering scale invariance, exact sensitivity membership, strict positivity, primary failure, classification boundaries, identity/hash substitutions, output-directory/link protection and execution/result tampering. A real invocation of:

```sh
python3 tools/bulk_ratio_diagnostic.py --freeze-commit b9ccd7e403fb959ef98b46ecda00e93aa4750de0 --verify
```

passed. Before/after checks found identical content hashes, byte counts and modification times for 54 protected files, including the prior analyses/report, new diagnostic outputs, relevant engines and hypothesis. The reviewer changed no numerical output, frozen plan, engine or existing report. No implementation correction was required.

## Strongest objections and remaining uncertainty

The algebra addresses a **common multiplicative sample factor**, not arbitrary normalization. Nonlinear processing, sample-by-gene changes or sample-dependent effective lengths can change these ratios. Arithmetic agreement does not establish the original producer's processing pipeline.

The response is Cd38 relative to a fixed geometric mean of two transcripts. Marker regulation, differing cell mixtures or marker measurement can change the denominator. This is a different estimand from the previous regression's learned marker-adjusted coefficient and cannot validate or repair it. A negative ratio slope does not establish absolute Cd38 decline, cell-intrinsic repression, macrophage abundance, CD38 protein activity, NAD depletion or causality.

The contrast was chosen with prior outcomes known. Freezing its subsequent implementation prevents undisclosed tuning within this family; it does not undo that selection or confer confirmatory coverage. The 95% interval is distinct from the prior repeat's 97.5% intervals and is not family-wide evidence across the project's historical analyses. Male-only, cross-sectional observation, survivor selection and unresolved batch/cage information limit generalization and causal interpretation. Human domain review and independent biological validation remain absent.

## Editorial rubric

These scores describe auditability of this bounded diagnostic, not a probability that a biological interpretation is true.

| Dimension | Score | Rationale |
| --- | ---: | --- |
| Scope | 2 | One declared relative contrast and one specified measurement ambiguity. |
| Evidence | 1 | Archived values and lineage are fully traceable; exact producer measurement semantics remain unresolved. |
| Mechanism | 2 | Scale-cancellation mechanism is explicit; biological mechanisms are not inferred from it. |
| Rivals | 2 | Marker regulation, cell mixture, measurement processing and observational confounding are retained. |
| Falsifiability | 2 | Fixed signed interval rule, complete sensitivity family and failure gates are auditable. |
| Novelty | 2 | An exploratory refinement is disclosed; no new biological-discovery claim is made. |
| Feasibility | 2 | Actual pinned inputs, positivity and sample gates are checked. |
| Statistics | 2 | Animal unit, HC3 uncertainty, selection, dependence and multiplicity limits are explicit. |
| Reproducibility | 2 | Frozen plan, hashes, complete artifacts and separate arithmetic agree. |
| Integrity | 2 | Post-outcome/shared-model disclosures and nonconfirmatory/provisional labels are retained. |

Total: **19/20**. The score does not clear the separate human-approval hard gate. Draft status and the unresolved measurement boundary remain in force.
