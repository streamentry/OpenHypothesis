# OH-0002 — executed liver Cd38 association assessment

**Date:** 12 December 2026. **Editorial status:** draft; AI-assisted analysis and a separate AI code-and-methods review, without recorded human domain review. **Overall assessment:** inconclusive, with no robust support for the narrow positive prediction. This overall label summarizes three separately recorded analyses; it does not replace their individual outcomes.

## Findings

The original 35-sample GSE132040 analysis stopped at its frozen normalization gate. A separately declared, explicitly exploratory follow-up in 33 higher-depth libraries was inconclusive. An independent 45-animal GSE291420 supplied-value repeat contradicted the positive prediction through its marker-adjusted coefficient, but the deposited matrix's normalization provenance remains unresolved. These results do not establish a general decline in liver Cd38, a change in macrophage abundance, or a causal mechanism.

| Analysis | Animals | Recorded outcome | Reason |
| --- | ---: | --- | --- |
| Original GSE132040 v1.1 | 35 | **Analysis infeasible** | Only 10 genes were positive in every retained library; the frozen minimum was 1,000. No primary coefficients or sensitivity fits were calculated. |
| GSE132040 post-QC follow-up | 33 | **Inconclusive; exploratory** | Both primary 97.5% intervals cross zero. All 78 sensitivity fits are estimable; every sensitivity interval also crosses zero. |
| Independent GSE291420 repeat | 45 | **Contradiction on supplied values; measurement provisional** | The adjusted primary interval is wholly negative. The age-only interval crosses zero. All 94 sensitivity slopes are negative, but the input scale is not verified as raw counts or a particular normalization. |

The machine-readable evidence is preserved in the [original results](results.json), [exploratory results](qc-followup/results.json), and [supplied-value repeat results](replication/results.json). The [hypothesis record](../../hypotheses/2026-12-12-cd38-bulk-marker-adjustment.md) retains low confidence and draft status.

## Question and estimand

The narrow prediction was that adult male mouse liver Cd38 RNA would show positive age coefficients both before and after adjustment for Adgre1 and Csf1r RNA. These two transcripts are imperfect covariates associated with macrophages. They are not measurements of macrophage number or cell fraction. This question refines existing CD38 and aging observations; it makes no established novelty claim and does not execute OH-0001's cell-composition decomposition. The [primary-source evidence map](../../literature/2026-12-12-cd38-evidence-map.md) and [source audit](../../notes/OH-0001-source-audit.md) document prior overlap and access depth.

Age is coded as `(age_months - 3) / 12`. Coefficients therefore describe the change in the declared transformed RNA value per 12 months. The response is `log2(1 + normalized count)` for GSE132040 and `log2(1 + supplied value)` for GSE291420. Because of the pseudocount and the second dataset's unresolved scale, these estimates are not exact fold changes and are not pooled across studies.

Each analysis has two primary models. GSE132040 includes literal plate labels in both; the second adds both marker transcripts. GSE291420 has no verified technical-batch mapping, so its models are age-only and age plus both markers. Neither analysis invents batch labels. All uncertainty uses the frozen ordinary least-squares fit, HC3 heteroskedasticity correction and residual-degree-of-freedom Student-t reference. The two primary marginal intervals are 97.5%, chosen for nominal Bonferroni 95% family coverage within that analysis. Coverage remains approximate in these small observational samples; it is not a guarantee across all studies, explorations or unrecorded clusters. Sensitivity intervals are descriptive.

The frozen rule first stops for a failed primary input, normalization, availability or fit gate. Otherwise, any primary upper interval endpoint at or below zero contradicts the narrow positive prediction. Conditional support requires both primary lower endpoints above zero and every declared sensitivity fit estimable with a positive age coefficient. Remaining outcomes are inconclusive. No rule awards support because an estimate merely points in the expected direction.

## Protocol history and separation of evidence

| Public freeze | What was fixed | Information available at that point |
| --- | --- | --- |
| [d2a07ec](https://github.com/streamentry/OpenHypothesis/commit/d2a07ec2faa20723569a8ae203528f542f7f07ee) | [Original plan](plan.md), v1.0 protocol, 35-source eligibility, models, thresholds and sensitivity family | Metadata and source methods; before expression-value analysis |
| [88a4963](https://github.com/streamentry/OpenHypothesis/commit/88a4963790d38248f6a6a28fcc98f2a1833873ce) | [Identifier-only v1.1 amendment](format-amendment-v1.1.md), plus the separate [GSE291420 plan](replication/plan.md) and fixed sample map | Header/identifier audit for the amendment; independent-repeat expression values had not been inspected |
| [f84049c](https://github.com/streamentry/OpenHypothesis/commit/f84049c17ef6e4d6b3365cc8f8346544575e7924) | Original failed outputs and [post-QC exploratory plan](qc-followup/plan.md), exact 33-sample membership, parent-output hashes | Original quality and target counts had been seen; the provisional contrary repeat result had been communicated. This follow-up is explicitly not outcome-blind or confirmatory. |

The initial engine expected Ensembl row IDs and sample names without the deposited suffix. It stopped on the actual format before outcome calculation. That first stop, its execution record and the exact old engine are retained in [format-check-v1](format-check-v1/). The amendment only maps the literal `.gencode.vM19` header suffix and recognized GENCODE M19 gene symbols. It changes no cohort, numerical threshold, statistical model or decision rule.

The [identifier audit](format-metadata-audit.json) verified all 947 sample headers against metadata and 54,352 biological symbol rows against the official annotation. Five HTSeq summary rows were excluded; there were no ERCC rows, unknown symbols or duplicate source symbols. Each of the three targets mapped one-to-one to its frozen Ensembl gene ID. Ninety-three non-target symbols mapped to more than one annotation gene; each supplied symbol row remains exactly once, without splitting or expanding it. Normalization therefore uses the deposited gene-symbol rows; equivalence to a one-row-per-Ensembl-gene matrix is not established. See the [official GENCODE M19 release](https://www.gencodegenes.org/mouse/release_M19.html), GRCm38.p6.

## Original GSE132040 execution: retain the stop

The [metadata audit](feasibility.md) selected 35 adult male liver source records at ages 3, 6, 9, 12, 15, 18, 21, 24 and 27 months. Each age had four records except 24 months, which had three. The source paper supports one liver sample per animal; the repository exposes the limits of the deposited identity and batch information instead of inferring cross-organ animal pairings from numeric suffixes.

All integer-count and target-identity checks passed. Each target had at least ten counts in 34 of 35 samples, exceeding the required half-cohort floor. However, median-ratio normalization required at least 1,000 genes positive in every retained library, and only **10** satisfied that requirement. The run therefore stopped before fitting either primary model.

| Source record | Age | Gene-assigned total | Consequence |
| --- | ---: | ---: | --- |
| Liver_44 / F3_384Bulk_Plate1_S123 | 18 months | **22** | All three target counts were zero; retained in the original cohort |
| Liver_5 / P18_384Bulk_Plate1_S378 | 9 months | **1,130,282** | Below the declared four-million assigned-count sensitivity threshold; retained in the original cohort |
| Remaining libraries | 3–27 months | At least 4,000,000 each | 33 libraries eligible for the separately declared exploratory follow-up |

![Original library quality and the retained normalization failure](library-depth.png)

This is a failure to estimate the original association under the frozen procedure, not a negative biological coefficient. The original study's Methods describe a filter on **uniquely mapped reads**; our deposited gene-assigned sum is a different measurement. We do not claim that the exploratory threshold reproduces the authors' filter or reconstructs their published liver cohort. The source metadata contains 55 liver records, whereas the paper reports 50; that discrepancy is disclosed in the feasibility record rather than resolved through invented exclusions. Source: [Schaum et al., Nature, 2020](https://doi.org/10.1038/s41586-020-2499-y), Methods and [GSE132040](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE132040).

## Post-QC exploratory follow-up: inconclusive

The follow-up retained precisely the 33 samples meeting the original sensitivity threshold of at least four million gene-assigned counts. It used a separate protocol, directory and output provenance, with the original result and execution hashes pinned. Removing these two libraries was a new, informed analysis decision. It does not repair the evidential status of the original primary analysis.

Normalization in the 33-sample subset used **14,054** all-positive reference genes. Reference rows and size factors were recalculated for every subset required by the frozen follow-up. All primary and sensitivity fits passed the sample-count, distinct-age, rank, residual-degree-of-freedom, conditioning, leverage and finite-uncertainty gates.

| Exploratory model | Age estimate per 12 months | HC3 SE | 97.5% interval | Residual df |
| --- | ---: | ---: | --- | ---: |
| Age + plate | −0.022675 | 0.082704 | [−0.218174, 0.172825] | 29 |
| Age + plate + both markers | −0.059131 | 0.074217 | [−0.235279, 0.117017] | 27 |

All **78** sensitivity fits were estimable. Seventy-four slopes were nonpositive and four positive; every sensitivity interval included zero. The family includes CPM normalization, individual marker adjustment, removal of plate terms, an older-than-18-month housing indicator, the same high-depth threshold, ages 3–18 only, and leave-one-animal-out refits. The high-depth sensitivity transparently repeats the same 33-sample membership rather than substituting a new cutoff. The early-age subset contains 22 animals.

Leave-one-animal-out age-plus-plate estimates ranged from **−0.053245 to 0.034776**. Corresponding marker-adjusted estimates ranged from **−0.084154 to −0.002443**, all negative. The two transformed marker covariates were strongly correlated (**0.908757**). Maximum leverage was 0.183682 before and 0.430598 after marker adjustment; scaled condition numbers were 5.601 and 672.641. These are recorded diagnostics, not guarantees against confounding or model misspecification.

![Post-QC exploratory observations and model intervals](qc-followup/association.png)

The follow-up supplies no robust positive association under its rule. Its imprecision also prevents treating the result as evidence of no effect. Full-precision coefficients, normalization factors, covariance matrices, residuals, leverage values and sensitivity labels are available in [results.json](qc-followup/results.json), [model-results.csv](qc-followup/model-results.csv), [sample-derived.csv](qc-followup/sample-derived.csv) and [execution.json](qc-followup/execution.json).

## Independent GSE291420 repeat: provisional contradiction

The separate study contributes 45 male wild-type liver samples at 3, 5, 8, 14, 20 and 26 months, with age counts 7, 9, 8, 9, 7 and 5. The [cohort screen](../../notes/2026-12-12-morsy-cohort-screen.md) documents source methods and exact sample aliases. Five terminal-`b` column aliases map to existing GEO samples; they are not additional biological replicates. Source: [Morsy et al., Aging Cell, 2026](https://doi.org/10.1111/acel.70357), [GSE291420](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE291420).

The filename says `Normalized-Counts`, while GEO describes raw counts; the source paper discusses DESeq2 normalization without establishing the exact exported matrix scale. Accordingly, the frozen repeat uses the supplied values without renormalization or an invented integer-count requirement. The input's **measurement-provisional** status remains unresolved after execution. It cannot establish an independent raw-count replication.

| Supplied-value model | Age estimate per 12 months | 97.5% interval | Residual df |
| --- | ---: | --- | ---: |
| Age only | −0.193503 | [−0.668412, 0.281406] | 43 |
| Age + both markers | **−0.405673** | **[−0.764276, −0.047069]** | 41 |

The adjusted upper endpoint is below zero, which triggers the frozen contradiction rule for the narrow positive prediction. The unadjusted interval includes zero. Thus the result does **not** establish a general, unadjusted decline in liver Cd38 RNA. Adjustment could reflect marker regulation, collinearity, shared scaling, an omitted variable or conditioning on a causal intermediate rather than a separable biological mechanism.

All **94** sensitivity fits were estimable and all had negative age estimates. These include individual-marker models, the 40 animals aged 3–20 months, and 90 leave-one-animal-out fits. Negative slopes do not imply that every interval excludes zero. Leave-one-animal-out ranges were **−0.302535 to −0.125331** for age-only models and **−0.492095 to −0.339264** after both markers. The descriptive Spearman age–Cd38 correlation was **−0.133041**; it was not a classification gate. Maximum adjusted leverage was 0.404491 and the scaled condition number was approximately 129.071.

![Measurement-provisional supplied values and model intervals](replication/association.png)

Full outputs are in [results.json](replication/results.json), [model-results.csv](replication/model-results.csv), [sample-derived.csv](replication/sample-derived.csv) and [execution.json](replication/execution.json). No coefficient is combined with the GSE132040 estimates.

## What these analyses cannot resolve

**RNA association versus cell composition.** Bulk Cd38, Adgre1 and Csf1r are all expression measurements. Marker adjustment cannot distinguish more macrophages from changed expression within macrophages, other cell types, technical scale effects or a mixture. It does not measure CD38 protein, enzyme activity, NAD concentration or a treatment effect. The prior-work map documents why the biological mechanism was already plausible before this reanalysis; plausibility is not a substitute for an identifiable test.

**Age versus environment and selection.** GSE132040's older mice differed in duration of exposure to the housing facility and diet. The >18-month sensitivity cannot identify separate age and environment effects. GSE291420 reports age-balanced dissection days but same-age group housing; deposited cage, litter and library-batch labels do not support full adjustment or cluster inference. Both studies sample surviving male animals cross-sectionally. HC3 correction does not remove these biases or establish independence of unrecorded clusters. Generalization to females, humans or longitudinal change is untested. Source-method boundaries are recorded in the linked metadata audit and cohort screen.

**A recorded plan versus guaranteed validity.** Public freezes make analytic choices auditable. They do not make a fragile normalization, a small sample, a proxy covariate or an unresolved input scale scientifically sufficient. The exploratory follow-up remains exploratory despite reproducible arithmetic. The strongest contrary interval remains conditional on the supplied measurement and model.

The next evidence capable of changing this assessment is a verified description or raw-count counterpart of the GSE291420 export, followed by a new frozen analysis; or an independent animal-level cohort with sufficient age coverage, reliable technical and housing metadata, and direct cell-composition measurements for the mechanistic question. Repeating small variations of the current model after seeing the outcomes would add less evidential value. OH-0001 retains its independent eligibility stop.

## Reproduction and provenance

Use a full Git clone, Python 3.12 and the pinned numerical dependencies. A source ZIP or shallow clone lacking the public freeze commits cannot satisfy the protocol checks. The raw matrices remain outside Git; the downloader verifies pinned sizes and SHA-256 digests before the analysis reads them.

```sh
git clone https://github.com/streamentry/OpenHypothesis.git
cd OpenHypothesis
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements-analysis.txt
npm run reproduce:bulk
```

`reproduce:bulk` acquires the four pinned inputs without rewriting any result or execution record, then verifies all three actual analyses. If the inputs are already cached, use `npm run verify:bulk` for offline verification. Do not rerun the original writer into its canonical output directory: the exploratory freeze deliberately pins the original timestamped execution record as well as the scientific result. Use the documented verification path to preserve that history.

| Input | Compressed/file bytes | SHA-256 |
| --- | ---: | --- |
| GSE132040 metadata CSV | 17,294 | `d2cb023abc8399401e227da38d040a15ab4395cee10dca36a812fa59399b4430` |
| GSE132040 count matrix | 40,106,215 | `f42e5df6722093f85bd3bd6c2d09823a24a2cbd94894452edffb55f2e159fc65` |
| GENCODE M19 GTF | 26,367,716 | `020b4ea45ab1d1e68c91012ac01a16e12ed9ebfa77a23b8ccbcb7863ad4d46a1` |
| GSE291420 supplied matrix | 6,336,587 | `ac51111d4573346d573c40209593b88915d88485079861478940b7087708f909` |

Exact URLs, filenames, source terms and acquisition details are in [data/README.md](../../../data/README.md), [counts-source.json](counts-source.json), [the repeat manifest](replication/matrix-source.json) and the protocol/source manifests linked by the execution records. The runtime records Python, NumPy and SciPy versions, actual commands, code hashes, public freezes, input identities and output digests. Numerical verification uses declared absolute and relative tolerances; labels, structure, status and provenance are checked separately.

The separate AI reviewer reconstructed targets and library quality from the actual source matrices and recalculated all **96** GSE291420 fits and **80** exploratory GSE132040 fits using a separate pivoted-QR/HC3 implementation. Maximum coefficient discrepancies were below `5e-14`, and maximum covariance discrepancies below `3e-12`. The [review note](../../notes/OH-0002-code-review.md) records exact comparisons, high-precision checks, hardening fixes and limitations. The reviewer used another agent of the same recorded model. The independently calculated numerical reference is an implementation check, not evidence from a different model, independent biological replication or human peer review.

The repository also includes synthetic tests for failure gates, normalization refits, fit diagnostics, classification and provenance. Synthetic tests validate software behavior rather than biology. To run them and validate the research records:

```sh
npm run check
npm run test:numerical
```

Figures are deterministic renderings of the saved result files and perform no new inferential fits. Install `requirements-figures.txt` and run `python3 tools/plot_bulk_results.py` to regenerate PNG and SVG versions. [Figure provenance](figure-provenance.json) records source, generator and output hashes. Original figures and prose use CC BY 4.0; software uses MIT; third-party datasets and papers retain their own terms. See [licensing](../../../docs/licensing.md).

## Release and review boundary

This package completes a documented computational cycle: source audit, public protocol freeze, actual execution, preserved failure, separately labeled exploration, separate implementation review and reproducible outputs. The scientific records remain drafts. Neither the review score nor passing CI establishes biological truth. Version tags and release URLs are distribution evidence only; a live website, outside adoption, citation and experimental testing require their own observed evidence. See the [operational release checklist](../../../docs/release-checklist.md) and [release procedure](../../../docs/releasing.md).
