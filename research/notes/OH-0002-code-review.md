# OH-0002 code and methods review

Date: 2026-12-12. Reviewer: a separate ChatGPT agent pass, model identity supplied by the session as GPT-6 Astra Pro. The reviewer did not implement the analysis engine. This is AI-assisted software/methods review, not human editorial approval, biological replication, or evidence from a different experiment.

## Scope and conclusion

The statistical implementation agrees with the frozen [v1 plan](../analyses/OH-0002/plan.md) and [configuration](../analyses/OH-0002/protocol.json). Independent synthetic calculations reproduce its coefficients, HC3 covariance, Student-t critical values, normalization and complete family of two primary plus 82 sensitivity fits. Two execution-provenance defects were found and corrected before the amended expression run. The reviewer subsequently checked the actual primary failure and independently recomputed the separate cohort's 96 models and the exploratory follow-up's 80 models. No blocking numerical or specification discrepancy remains in these reviewed outputs.

The original GSE132040 analysis remains **infeasible** under its fixed normalization gate. Its separately declared post-QC exploratory follow-up is **inconclusive**. The separately frozen GSE291420 repeat contradicts the narrow positive conditional prediction **on supplied values with unresolved measurement semantics**. Its unadjusted interval crosses zero; only the marker-adjusted interval excludes zero. These are distinct study outcomes, not a pooled result or biological validation. The first format failure is preserved in [format-check-v1](../analyses/OH-0002/format-check-v1/results.json).

| Reviewed artifact | SHA-256 or identity |
| --- | --- |
| Original frozen plan | `2bd19f075549af0b2e1b138e7f15307b2cdacc3d722ea6661f25bb321867eb45` |
| Original frozen configuration | `a4e0ad93a8ec5e5544417218d7a095e4117e54661fa6db73a0e971bd2eda49cf` |
| Original public freeze | `d2a07ec2faa20723569a8ae203528f542f7f07ee` |
| First-executed engine, preserved as [engine.py.txt](../analyses/OH-0002/format-check-v1/engine.py.txt) | `1468919c568b68bf6255f8e3cf4e29a263761b8acb32d15e277b6f3df1270943` |
| Reviewed amended [engine](../../tools/bulk_analysis.py) | `f43ac6bc9e44388e21c92191313e2477ed8425e69d2bf19441a1f0fa5dd0a2f6` |
| Format amendment and separate-repeat public freeze | `88a4963790d38248f6a6a28fcc98f2a1833873ce` |
| Reviewed separate-repeat [engine](../../tools/bulk_replication.py) | `c57cb401fe763e60eadbd09bc83a01b5ab8078e5b4ee4b352fc323ab6c4a6f3c` |
| Post-QC exploratory public freeze | `f84049c17ef6e4d6b3365cc8f8346544575e7924` |
| Reviewed post-QC [runner](../../tools/bulk_qc_followup.py) | `c83ed0eaccf66ecfd6935900debf704c81a09ac1a8379e35b6ab9f982128f943` |

## Findings and corrections

| Finding | Why it mattered | Disposition |
| --- | --- | --- |
| `execution.json` reconstructed a short command containing only the original freeze and download flag | A run using an amended configuration or nondefault paths would not be reproducible from the recorded invocation | Corrected: the engine records the supplied argument list, retaining configuration, amendment, cache and output flags. |
| `--verify` compared result JSON/CSVs but ignored `execution.json` | The reviewer confirmed with a synthetic temporary fixture that inconsistent execution provenance and hashes were not detected | Corrected: verification now checks execution provenance, classification, output-file inventory and actual recorded output byte hashes, in addition to numerical comparisons. |
| A fresh output directory had no prior count-source manifest to constrain an existing cached file | An existing file could receive a new source record without comparison to a previously fixed checksum | Addressed in v1.1: the outcome-blind amendment pins the acquired count-file bytes/SHA-256, and the engine enforces that pin even for a fresh output directory. |

The first run's failure remains `analysis_infeasible` with `failure_code: missing_samples`; no target values were parsed by that failed run. It is a format incompatibility under v1, not a contradiction of the biological prediction. The archive retains the source hash, original engine and execution record. The amendment does not rewrite that history.

Technical preflight failures such as a missing source or a checksum/freeze mismatch exit nonzero rather than producing a biological classification. A caller must check that exit status and the recorded execution; the presence of an older results file is not evidence that a new attempt completed. Once a valid source reaches the scientific/parser gates, their structured failures are retained as specified. Sensitivity failures remain in the family and prevent conditional support.

## Specification review

- **Biological unit and identity:** metadata validation rejects repeated sample, source, SRA and BioSample identifiers. The 35 eligible adult male liver samples are derived from the pinned metadata and cross-checked against the candidate CSV. The engine preserves original metadata order. Unique records do not establish absence of unrecorded cage/litter dependence; the plan retains that limitation.
- **Counts and normalization:** selected counts must be finite, nonnegative integers within exact floating-point integer range. Target identity is fixed; unknown or duplicate source rows fail. HTSeq/ERCC rows are excluded from the mouse library totals. Median-ratio reference genes must be positive in every retained sample, with at least 1,000 such rows, and size factors are rescaled to geometric mean one. Subsets get newly estimated factors and reference sets. CPM uses retained mouse gene-assigned totals. All three genes face the same count-depth gate even in models using one or neither marker.
- **Design and uncertainty:** age is centered at three months and scaled by 12; plate uses the lexicographically first observed level as reference. Coefficients use SVD, not a normal-equation inverse. HC3 uses squared residuals divided by squared one-minus-leverage. Residual degrees of freedom are `n - rank(X)`; intervals use the 0.9875 Student-t quantile for 97.5% marginal coverage. The nominal Bonferroni interpretation and approximate small-sample coverage are accurately limited in the plan. Full rank, minimum sample/age/degree-of-freedom, scaled condition-number and leverage gates are enforced.
- **Full sensitivity family:** S1–S6 contain two fits each, and S7 contains two fits for every omitted animal: 82 sensitivity fits plus two primary fits. The implementation includes the high-assigned-count subset, ages 3–18 subset, single markers, omitted plate terms, coarse housing indicator, CPM, and leave-one-animal-out fits. No sensitivity is silently substituted or dropped after its failure.
- **Classification order:** primary infeasibility takes priority; otherwise a nonpositive upper primary bound is contradiction of the narrow positive prediction. Conditional support requires both lower primary bounds positive and all 82 sensitivity fits estimable with positive age coefficients. Other cases are inconclusive. A failed robustness fit cannot manufacture support; a significant association cannot establish the macrophage-composition mechanism.

The covariance implementation was checked against the [official HC3 formula](https://www.statsmodels.org/v0.14.4/generated/statsmodels.regression.linear_model.OLSResults.HC3_se.html). The independent coefficient check used [SciPy's pivoted-QR least-squares option](https://docs.scipy.org/doc/scipy/reference/generated/scipy.linalg.lstsq.html) and separate high-precision arithmetic, as described below. The review did not claim to reproduce a DESeq differential-expression analysis.

## Outcome-blind format amendment

The reviewer compared [protocol-v1.1.json](../analyses/OH-0002/protocol-v1.1.json) with v1: every existing numerical, cohort, model, sensitivity and decision field is identical except `protocol_version`. Added fields describe the format, original freeze, exact source/annotation pins and target mapping. The [amendment](../analyses/OH-0002/format-amendment-v1.1.md) discloses both the failed first run and the identifier-only inspection.

The amended parser requires the literal `.gencode.vM19` suffix and a complete bijection to all 947 metadata samples before selecting the original 35. It checks the pinned [GENCODE M19 annotation](https://www.gencodegenes.org/mouse/release_M19.html) and the three target symbols/Ensembl IDs one-to-one in both directions. The recorded [format audit](../analyses/OH-0002/format-metadata-audit.json) reports 54,352 recognized symbol rows, five excluded HTSeq rows and 93 non-target symbols with multiple annotation IDs. Keeping each supplied row once avoids invented duplication or splitting.

The reference units are the supplied **gene-symbol rows**. Their equivalence to an unavailable one-Ensembl-gene-per-row matrix is not established; the review does not infer it. The normalization algorithm and fixed target identities remain as declared, while the source representation is corrected explicitly before numeric inspection. No animal, age cutoff, marker, model or outcome threshold was changed.

The amended engine checks the original plan/configuration against the original public freeze and the amendment/configuration against its separate public freeze. Source checksums and the format-parser checksum enter provenance. AST comparison confirmed that `median_ratio_size_factors`, `count_depth`, `transformed_genes`, `build_design`, `fit_hc3`, `make_specs`, `classify` and `run_analysis` were unchanged by the format/provenance implementation.

## Independent numerical checks

Environment: Python 3.12, NumPy 2.3.5, SciPy 1.17.0; the optional high-precision reviewer calculation used mpmath 1.3.0 at 80 decimal digits. No real count matrix was opened by these checks.

| Check | Observed result |
| --- | --- |
| Independent high-precision coefficients | Maximum absolute difference `1.9984e-15` |
| Independent high-precision HC3 covariance | Maximum absolute difference `2.9490e-17` |
| Student-t critical value from an independently inverted incomplete-beta CDF | Absolute difference `2.6645e-15` |
| Entire synthetic family, coefficients from pivoted QR | All 84 fits checked; maximum absolute difference `1.5543e-13` |
| Entire synthetic family, covariance computed separately | Maximum absolute difference `1.5305e-12` |
| Size factors from scalar log/geometric-mean and median calculations | Maximum absolute difference `2.2204e-16` |

The family fixture had 35 samples at the planned ages, three plate levels, 1,203 rows, varying marker/outcome signals and nonconstant library depth. Three libraries were reduced below the S5 threshold, leaving 32 S5 samples. Twenty reference rows were zero in one sample, so omitting that sample changed the all-positive reference set. These checks exercise both subset selection and actual renormalization. Differences were below the engine's declared absolute comparison tolerance of `1e-10`. The synthetic fixture's supportive classification is a software check and says nothing about the real study.

All 17 focused [engine tests](../../tools/tests/test_bulk_analysis.py) passed. They cover invalid counts, duplicate identifiers, missing samples, rank/leverage/degree-of-freedom/condition failures, missing/reversed sensitivities, insufficient target depth, exact amended mappings, pinned-source substitution and execution verification. Run them with:

```sh
python3 -m unittest discover -s tools/tests -p 'test_bulk_analysis.py'
```

### Reproduce the high-precision reference

This optional reviewer check requires mpmath 1.3.0 in addition to the pinned analysis dependencies. Run from the repository root; it creates synthetic values only and downloads nothing.

```python
import json
from pathlib import Path
import sys
import mpmath as mp
import numpy as np

sys.path.insert(0, "tools")
from bulk_analysis import AGE_TERM, fit_hc3

p = json.loads(Path("research/analyses/OH-0002/protocol.json").read_text())
mp.mp.dps = 80
ages = np.array([age for age in range(3, 28, 3)
                 for _ in range(3 if age == 24 else 4)])
i = np.arange(35)
x = np.column_stack([np.ones(35), (ages - 3) / 12,
                     (i % 3 == 1).astype(float), (i % 3 == 2).astype(float),
                     ((i * 7) % 17) / 10, ((i * 11) % 23) / 10])
y = x @ np.array([1.2, .7, .2, -.1, .1, .3]) + (((i * 13) % 19) - 9) / 100
fit = fit_hc3(y, x, ["intercept", AGE_TERM, "plate2", "plate3", "m1", "m2"], ages, p)
mx = mp.matrix([[mp.mpf(float(v)) for v in row] for row in x])
my = mp.matrix([mp.mpf(float(v)) for v in y])
b = (mx.T * mx) ** -1 * mx.T
beta = b * my
e, hat = my - mx * beta, mx * b
cov = b * mp.diag([(e[j] / (1 - hat[j, j])) ** 2 for j in range(35)]) * b.T
df = 35 - x.shape[1]
cdf = lambda q: 1 - mp.betainc(mp.mpf(df) / 2, mp.mpf(".5"),
                               0, df / (df + q*q), regularized=True) / 2
critical = mp.findroot(lambda q: cdf(q) - mp.mpf(".9875"), (2, 3))
np.testing.assert_allclose([c["estimate"] for c in fit["coefficients"]],
                           [float(v) for v in beta], atol=1e-12, rtol=1e-12)
np.testing.assert_allclose(fit["hc3_covariance"], np.array(cov.tolist(), dtype=float),
                           atol=1e-12, rtol=1e-12)
assert abs(fit["t_critical"] - float(critical)) < 1e-10
print("Independent synthetic HC3/reference check passed.")
```

## Actual GSE132040 result: stop rule independently confirmed

The reviewer read the [actual results](../analyses/OH-0002/results.json), [derived samples](../analyses/OH-0002/sample-derived.csv) and [execution record](../analyses/OH-0002/execution.json), then independently traversed the compressed count table with Python integer sums. This check did not use the engine's count parser or normalization functions. It verified the source SHA-256, selected columns from metadata, target vectors and every reported library total.

| Quantity | Independently checked result |
| --- | ---: |
| Retained samples | 35 |
| Mouse gene-symbol rows | 54,352 |
| Rows positive in all 35 samples | 10; required minimum 1,000 |
| `Liver_44`, `F3_384Bulk_Plate1_S123`, age 18 months | 22 assigned counts; all three fixed targets zero |
| `Liver_5`, `P18_384Bulk_Plate1_S378`, age 9 months | 1,130,282 assigned counts |
| Samples meeting the originally specified 4,000,000 assigned-count threshold | 33 |

Both primary fits therefore fail with `reference_genes`; no primary age coefficient or interval is produced, and all 82 sensitivities are unexecuted after the primary stop. The count-depth gate passes for the three target genes in 34 of 35 samples, but that does not repair the failed normalization gate. The 22-count library was not silently removed, and the high-depth sensitivity was not promoted to a replacement primary analysis.

Offline verification reproduced this failure and validated the recorded provenance/artifact hashes:

```sh
python -B tools/bulk_analysis.py \
  --protocol research/analyses/OH-0002/protocol-v1.1.json \
  --freeze-commit d2a07ec2faa20723569a8ae203528f542f7f07ee \
  --amendment-commit 88a4963790d38248f6a6a28fcc98f2a1833873ce \
  --verify
```

Source checksum: `f42e5df6722093f85bd3bd6c2d09823a24a2cbd94894452edffb55f2e159fc65`. The result is a dataset/analysis feasibility failure, not evidence against general CD38 biology.

## Actual GSE291420 repeat: source and estimates independently checked

The separately frozen [plan](../analyses/OH-0002/replication/plan.md), [configuration](../analyses/OH-0002/replication/protocol.json) and [45-sample map](../analyses/OH-0002/replication/samples.csv) define a directional repeat with unresolved measurement semantics. The reviewer inspected its parser, sample mapping, transformation, fit family, classification and offline verifier.

The implementation checks the pre-outcome header hash, exact column order, fixed sample-map hash, source/matrix age and code agreement, and only the five frozen terminal-`b` aliases. It validates the complete supplied matrix for shape, duplicate identifiers, nonfinite/negative values and all-zero sample columns. The three target symbols each occur once. It uses `log2(1 + supplied value)` without rounding, size-factor estimation, raw-count cutoffs or an invented batch model. All three targets must satisfy the availability/variation gate in every subset. The `measurement_provisional` flag and unresolved independent raw-count replication gate persist in outputs and verification.

For the actual check, the reviewer independently extracted the three exact target rows from the pinned compressed source and matched them to the reported [derived values](../analyses/OH-0002/replication/sample-derived.csv). The reviewer reconstructed the two primary models, two single-marker models, two age-3–20 models and all 90 leave-one-animal-out fits, including each expected sample list and marker set. Coefficients used pivoted QR, with a separate HC3 covariance calculation. The two primary models were also checked using 80-decimal arithmetic.

| Primary age association per 12 months | Estimate | HC3 standard error | 97.5% interval | Residual df |
| --- | ---: | ---: | --- | ---: |
| Age only | -0.193503 | 0.204471 | [-0.668412, 0.281406] | 43 |
| Age plus Adgre1 and Csf1r | -0.405673 | 0.154124 | [-0.764276, -0.047069] | 41 |

All **96** models matched the [recorded output](../analyses/OH-0002/replication/results.json). Maximum absolute differences were `7.8132e-15` for coefficients, `7.4785e-13` for covariance entries and `2.2871e-14` for interval endpoints. All 94 sensitivity age estimates were negative. This sign agreement does not mean that every sensitivity interval excludes zero. Independently assigned average tie ranks reproduced the descriptive Spearman correlation, `-0.13304115083120024`; it is not a classification gate.

The adjusted upper bound is negative, so `contradiction` follows the prospectively declared rule. The unadjusted interval remains inconclusive. The appropriate interpretation is a contradiction of the narrow positive conditional prediction on this supplied expression representation, with normalization semantics unresolved. It does not demonstrate an unconditional age decline, establish a cell-intrinsic mechanism, or provide an independent raw-count replication.

The reviewer ran the offline verifier successfully:

```sh
python -B tools/bulk_replication.py \
  --freeze-commit 88a4963790d38248f6a6a28fcc98f2a1833873ce \
  --verify
```

The source has 6,336,587 compressed bytes and SHA-256 `ac51111d4573346d573c40209593b88915d88485079861478940b7087708f909`. The run contains 51,810 source gene rows and 45 sample columns. [Execution provenance](../analyses/OH-0002/replication/execution.json) records both the repeat engine and the shared numerical engine checksums, frozen documents, sample map, source identity and numerical versions.

## Limits and follow-up boundary

The reviewer has not established animal independence beyond available provenance, complete technical-batch control, valid causal interpretation of marker adjustment, exact small-sample coverage, or external biological replication. The model remains a conditional association with partly confounded age/housing/diet history. Counts of software tests and agreement between agents do not raise the biological evidence grade.

Any analysis excluding low-depth GSE132040 libraries after these observations is a separately declared **post-QC exploratory follow-up**. Reusing the original sensitivity threshold does not make it the original primary analysis or a confirmatory replication. Preserve the failed primary result, disclose the prior target/QC and independent-cohort results, freeze the follow-up before its own fitting, and keep separate output paths and classifications.

Human editorial approval remains absent unless separately recorded; the hypothesis remains draft. This review establishes implementation agreement and computational reproducibility within the stated tolerances, not validity of the biological mechanism or completion of the project's external adoption/validation mission.

## Post-QC exploratory follow-up: separate result checked

The follow-up [plan](../analyses/OH-0002/qc-followup/plan.md), [configuration](../analyses/OH-0002/qc-followup/protocol.json) and [fixed sample list](../analyses/OH-0002/qc-followup/fixed-samples.csv) were publicly frozen at `f84049c17ef6e4d6b3365cc8f8346544575e7924` before this subset was fitted. They explicitly disclose that the original target counts, QC failure and provisional contrary cohort result were already known. This is a post-QC exploratory analysis despite its own later freeze.

The reviewer checked that the wrapper preserves all numerical/source settings, selects exactly the 33 libraries meeting the original S5 threshold, rejects additional exclusions, verifies all three generations of frozen documents and pins the parent result/execution hashes. It reuses the unchanged numerical engine. Two wrapper issues raised during review were corrected: protected output paths now include the separate cohort, and verification checks the sidecar's exploratory/nonconfirmatory labels. Both CSV exports also carry those labels. These corrections change protection/provenance labeling, not fitted values.

Independent source extraction and scalar normalization reconstructed all **80** models: two main models plus 78 sensitivity fits. The reviewer checked every specified sample subset and marker set. The retained full cohort has **14,054** all-positive reference rows. Maximum absolute differences were `2.6645e-15` for size factors, `4.2633e-14` for coefficients, `2.4733e-12` for covariance entries and `2.2343e-14` for interval endpoints.

| Exploratory age association per 12 months | Estimate | 97.5% interval | Residual df |
| --- | ---: | --- | ---: |
| Age plus plate | -0.022675 | [-0.218174, 0.172825] | 29 |
| Age plus plate, Adgre1 and Csf1r | -0.059131 | [-0.235279, 0.117017] | 27 |

Both intervals cross zero, yielding **inconclusive**, not evidence of no effect. All 78 sensitivities are estimable. The redundant S5 fit deliberately retains the same 33 already high-depth libraries. [The result](../analyses/OH-0002/qc-followup/results.json) keeps `confirmatory_evidence: false` and `original_primary_outcome: analysis_infeasible`; the original outputs remain unchanged.

The final wrapper's offline verification passed:

```sh
python -B tools/bulk_qc_followup.py \
  --freeze-commit f84049c17ef6e4d6b3365cc8f8346544575e7924 \
  --verify
```

For a fresh clone, the [input-acquisition helper](../../tools/acquire_bulk_inputs.py) checks/downloads only the four pinned files into ignored raw-data caches and then the documented `npm run reproduce:bulk` command verifies the recorded outputs. It does not rerun a writer that would replace the parent execution timestamp and invalidate the follow-up's preserved-parent hash. Freeze verification requires Git history containing the recorded commits, not just an extracted source archive.

## Integrated report and hypothesis review

The reviewer checked the [executed report](../analyses/OH-0002/report.md) and [updated hypothesis](../hypotheses/2026-12-12-cd38-bulk-marker-adjustment.md) against the frozen plans, saved numerical outputs and recorded source-access boundaries. This was a publication-summary audit, not a new literature search or an additional statistical analysis.

All quoted coefficients, standard errors, interval endpoints, residual degrees of freedom, sample/age counts, reference-row counts, sensitivity sign/interval counts, leave-one-out ranges, marker correlation, leverage and condition numbers matched the recorded outputs to their displayed precision. In particular, all 78 exploratory sensitivity intervals include zero; 74 exploratory slopes are nonpositive and four positive. All 94 repeat slopes are negative, which does not imply that every repeat interval excludes zero. The stated maximum adjusted repeat leverage, `0.404491`, matches the saved value. Source hashes, reproduction commands, local links and the hypothesis's JSON metadata were checked.

The reviewer corrected the concise disconfirmation wording to retain primary-failure and contradiction precedence, distinguished the two cohorts' adjustment sets, and made the deposited gene-symbol normalization units explicit. The report now distinguishes a separate agent of the same recorded model from a different-model or human review. No scientific output, protocol or analysis code changed in this summary pass.

| Reviewed summary | SHA-256 |
| --- | --- |
| Executed report | `8bb8b6b41c2fc839b68f96d0ed2bcfc339f2205c731acd4c515ea1367b50e69f` |
| Updated hypothesis | `4a421a0d07e47b96eb90bc5a344bf51e98b0fbfcbe209a38807d8bd644c91071` |

The integrated summary keeps the original analysis infeasible, the follow-up exploratory/inconclusive, and the repeat conditionally contradictory with provisional measurement. Its overall `inconclusive` label is explicitly a bounded cross-study assessment rather than a pooled estimate or a replacement for those individual outcomes. Editorial status remains `draft`, with `analysisStatus: completed` recording completed execution/reporting. No release-blocking numerical, interpretive or link discrepancy remains in these reviewed summary versions.

## Recorded AI rubric assessment

This is the reviewer's actual assessment of the completed OH-0002 analysis package: the frozen plans, implementation, source/provenance records, outputs, disclosures and integrated report/hypothesis versions identified above. It is not a score for the biological prediction, a calibrated probability, or approval of future edits to publication summaries. The [project rubric](../../docs/review-rubric.md) defines each dimension as 0 absent/incorrect, 1 partially satisfied, or 2 explicitly satisfied and auditable.

| Dimension | Score | Reason |
| --- | ---: | --- |
| Scope | 2 | The tissue, sex, deposited cohorts, transcript outcome, adjustment variables and conditional association are explicit; OH-0001's composition question is kept separate. |
| Evidence | 1 | Primary-source links, access depths and source hashes are traceable, but the repeat matrix's exact normalization remains unresolved. The methods review does not substitute for a complete re-audit of the biological papers. |
| Mechanism | 2 | The motivation distinguishes immune-cell abundance, expression state, other cell types and technical effects. Uncertain links from RNA to cells, protein activity and NAD metabolism are labeled rather than inferred from the regression. |
| Rivals | 2 | Marker regulation/error, conditioning effects, normalization, age/housing history, batch/cage dependence and survivor selection remain substantive alternatives. Contradictory and inconclusive results are preserved. |
| Falsifiability | 2 | Directional predictions, nonpositive-interval disconfirmation, conservative support rules and infeasibility/inconclusive outcomes were fixed before each eligible analysis; the later exploratory analysis is explicitly distinguished. |
| Novelty | 2 | The targeted prior-work search is documented and bounded. The work is labeled replication/refinement, with no claim of a new CD38 mechanism or comprehensive novelty clearance. |
| Feasibility | 2 | Public datasets, exact sample maps, measurable transcript proxies and stop rules are implemented. The original failure is retained; this score rewards an auditable feasibility test, not a successful primary fit. |
| Statistics | 2 | Animal-level units, confounding limitations, fixed adjustment sets, multiplicity, uncertainty, numerical failures and the complete sensitivity families are addressed. Approximate coverage and unmeasured dependence remain explicit. |
| Reproducibility | 2 | Public plan freezes, pinned inputs/runtime, archived failures, execution commands, code hashes, complete outputs and offline verification exist. Separate numerical calculations checked the estimable model families. |
| Integrity | 2 | Analysis failure, provisional measurement, post-QC selection, AI assistance and absent human review are visible. No causal, clinical, novelty or biological-validation claim is substituted for the measured associations. |
| **Total** | **19/20** | Editorial quality of the reviewed computational package only. |

The rubric requires at least 18/20, no zero, all hard gates **and recorded human editorial approval** for promotion to `reviewed`. The numerical threshold is met, but **human editorial approval is absent**. Therefore the hypothesis remains **draft**. A recorded execution can support `analysisStatus: completed` alongside its separate outcome; it does not waive the editorial gate or make the mechanism confirmed.

Within this review's stated scope, no fabricated result, hidden post hoc analysis, unsupported novelty/clinical claim, unsafe data use or remaining implementation discrepancy was identified. Source-specific measurement uncertainty remains unresolved rather than silently marked passed. The public mouse matrices stay outside the repository, and original output/protocol history is retained. This assessment is one AI review pass; it is not peer review, evidence from another experiment, or an independent human scientific opinion.
