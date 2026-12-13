# GSE314817 descriptive plan: prospective methods review

**Date:** 2026-12-13. **Status:** pre-execution AI methods review; editorial draft. **Reviewer:** a separate ChatGPT agent, identified in this session as GPT-6 Astra Pro. The reviewer read the proposed [plan](../analyses/OH-0002/gse314817-descriptive/plan.md), project methodology/rubric, and earlier OH-0002 reports. This pass did not retrieve or inspect GSE314817 expression rows, fit a model, independently re-audit the new paper's methods, or provide human scientific approval. New-cohort source/design claims below refer to the metadata investigation summarized in the plan; exact machine-readable mapping remains a dependency.

## Judgment and useful scope

The proposed analysis is defensible as a **descriptive age/collection-cohort check**. Failure to separate chronological age from collection day prevents causal-age identification; it does not prohibit describing the deposited observations. The earlier strict cohort-screen failure must remain visible under every numerical outcome.

The critical restriction is the absence of inferential age claims. The recorded design has six age cohorts, with possible shared collection-day effects within each cohort. Fifty-one individual animals do not establish 51 independent replications of the age exposure. Animal-level HC3 confidence intervals would not account for that dependence. The new plan therefore appropriately omits confidence intervals, p-values and bootstrap significance, and does not invent a day covariate collinear with age.

The smallest useful scope is the declared two full-cohort point fits and twelve whole-cohort deletion fits, with normalization recalculated for each retained subset. A direction or deletion range describes this fixed procedure and these samples. It does not estimate uncertainty over additional collection days or validate macrophage abundance, cell-intrinsic regulation or a causal mechanism. The age-only and marker-adjusted branches must remain separately visible, especially when adjustment reverses direction.

The immediate decision is limited to recording consistency or disagreement with an earlier supplied-value association. A stable sign alone cannot establish a biologically useful effect: no externally justified minimum effect or precision target has been specified. This limitation is stated in the plan rather than repaired by selecting a favorable threshold from earlier results.

## Requirements identified before the public freeze

1. **Complete-family classification.** State the positive/negative rules as: all twelve required deletion fits are estimable **and** all fourteen age coefficients have the specified strict sign. Never apply a universal sign check only to successful deletion fits. Preserve every failed fit and block the stable-direction label when any required deletion is unavailable. Report model-specific signs and ranges even when the joint label is mixed.
2. **Exact sample and animal mapping.** Finalize the matrix header, selected columns and sample map, including explicit animal identifiers, before execution. Distinct GSM, library, BioSample and sequencing identifiers alone do not demonstrate distinct animals. Preserve the observed age counts and fail on unexplained duplicate or missing identities.
3. **Gene representation.** If this deposited export already aggregates source features by gene symbol, preserve each aggregate once and require exact, unique target symbols. Unexpected duplicate symbols should stop parsing. Do not sum them again merely because the paper describes an aggregation step. Aggregation by this project would require pre-outcome evidence that this particular export contains distinct unaggregated features, an explicit mapping, unique feature identifiers, and a frozen rule applied to all genes, not only the targets.
4. **Numeric input integrity.** Parse and validate raw counts without silently rounding values into integers. Require nonnegative integers within the exact representable range used by the numerical engine, and retain the planned finite-value, row-shape, zero-library, target-availability and all-positive-reference gates. Apply these gates to every retained subset.
5. **Summary definitions.** Freeze the six cohort summaries explicitly, for example each cohort's sample count and arithmetic mean of each target's full-cohort `log2(1 + normalized count)` values. Figures should show observations and those means without inferential error bars. Deletion ranges are finite sensitivity summaries, not confidence intervals.

The plan's remaining numerical gates—minimum animals and distinct ages, full design rank, residual degrees of freedom, finite coefficients, scaled condition number and leverage—are conservative implementation/availability requirements. They do not solve collection-cohort confounding or establish a biological effect. A failed full-cohort gate must retain an infeasible result rather than trigger a new normalization or replacement cohort.

## Review disposition and stopping boundary

The written descriptive scope has no remaining conceptual blocker once the exact source/header/animal/gene protocol and the explicit complete-family rule are finalized. This is a conditional pre-execution recommendation, not a claim that those mapping checks have already passed. The plan, protocol, sample map and metadata-screen record must be public before expression-row access; any later format amendment must preserve the earlier record and disclose access already performed.

Stop after the fixed fourteen fits. A small, mixed, negative or failed result does not justify another marker, weight, cutoff or transform search. New mechanistic work requires an additional discriminating measurement or an external research decision. Even direct cell counts alone would not generally identify macrophage-specific Cd38 expression when other cells also contribute RNA; the relevant mixture components and RNA-weighting assumptions would still need measurement or justification.

No scientific result is produced by this review, no human editorial gate is closed, and no outside adoption or biological validation is implied.

## Addendum: author-guided aggregation, before expression access

**Date:** 2026-12-13. This addendum revises the initial duplicate-symbol recommendation in item 3 above in response to additional primary-code evidence, before any GSE314817 expression rows or numeric values were inspected. The coordinating source audit identified `preprocess.ipynb`, cell 2, in the authors' [Zenodo code record 18190271](https://zenodo.org/records/18190271). The notebook explicitly describes `mouse_cnt.txt` as raw gene-expression counts from GSE314817, reads the `GeneName`/RNA-library-ID structure seen in the deposited header, then applies `group_by(GeneName)` followed by `summarise_all(sum)` before assigning row names. The reviewer was supplied this source-code finding by the coordinating agent; this methods pass does not claim an independent retrieval of that notebook or an inspection of its expression outputs.

That is adequate positive evidence for a **prospectively fixed, author-guided all-gene aggregation** in this descriptive analysis. The earlier duplicate-stop recommendation was a default in the absence of an explicit input-processing recipe. Requiring unique internal feature identifiers even after this source evidence would impose a stronger provenance requirement than is necessary to define the stated descriptive estimator. The revised recommendation is to preserve each source row as one additive contribution and sum all rows sharing the same exact, nonempty `GeneName`, for every gene and selected sample, before normalization or target-availability checks.

The following constraints preserve the scope of that decision:

- Apply the rule to the full gene table for the selected libraries. Do not aggregate only the targets, choose a contributor by abundance, infer aliases, or deduplicate identical numerical rows.
- Preserve each selected library's total across grouping. Record the number of source rows, number of resulting symbol groups, duplicate-group multiplicities and the number of contributing rows for each of the three targets. A row position is a source-record locator, not a claimed unique biological feature identifier.
- Validate individual source counts and aggregate sums without silent integer rounding or overflow. Retain the missing-name, shape, selected-sample identity, nonfinite/negative/noninteger, zero-library and unsupported-summary-row gates. Duplicate sample/library/animal identifiers still fail; duplicate `GeneName` rows follow the explicit summation rule.
- Calculate the all-positive reference set and the target count/variation gates on the resulting symbol aggregates. Each aggregate enters normalization once. Freeze this representation, its exact-name rule and the source-code citation before expression-row access.

The generic local filename and matching schema do not prove byte identity between the notebook's `mouse_cnt.txt` and the exact GEO object. Without internal feature identifiers, this analysis cannot independently establish that repeated-symbol rows are disjoint biological features, rule out an accidental repeated aggregate upstream, or verify one-read/one-gene assignment. Those limitations remain explicit. The sum is an author-guided definition of the supplied symbol-level quantity, not a reconstruction of the entire upstream alignment/export pipeline.

The revised plan also separates an incomplete deletion family from mixed directions and fixes a symmetric `1e-10` numerical-zero band before outcomes. These changes are appropriate if the classifier validates the complete inventory of two full-cohort and twelve deletion fits; the band is a numerical convention, not an equivalence margin or a biologically useful effect threshold. Final exact-integer rules, summary definitions and the machine-readable protocol remain part of the pre-execution freeze requirements. This source-informed revision changes no model family, sample eligibility, causal limitation or previously observed result.

## Final pre-freeze consistency review: passed

**Date:** 2026-12-13. The reviewer subsequently checked the final [plan](../analyses/OH-0002/gse314817-descriptive/plan.md), [protocol](../analyses/OH-0002/gse314817-descriptive/protocol.json) and [sample map](../analyses/OH-0002/gse314817-descriptive/samples.csv) identified below. No GSE314817 expression rows or values were inspected during this pass.

| Reviewed document | SHA-256 |
| --- | --- |
| `plan.md` | `9ad2d7093f5dfdedc8385ade762844b7a9a3620c1c10c2bfa69a1a51bfe42d96` |
| `protocol.json` | `08434ce180b303259d410e1b13040c70d719ee4d52b0c4110ef9e1636e53c9d3` |
| `samples.csv` | `1561a3aa875e832042ef94e84f91c0f3dd4727c0b4e66a325b01e496edc8ebfe` |

The sample map has 51 rows with nonempty, unique animal, GSM, BioSample, SRA-experiment and matrix-library identifiers. All rows specify male C57BL/6J liver, with the declared age counts 8/8/8/7/10/10. Its computed hash matches the protocol. These are independent checks of the submitted map's internal consistency; this pass does not claim a second retrieval of the underlying GEO records. The source metadata audit remains the evidence for the biological mapping.

The two models and six deletion ages imply exactly fourteen required fits. Deleting ages 6/12/18/21/24/27 leaves 43/43/43/44/41/41 animals and five age levels in each subset; the metadata alone therefore satisfies the declared sample/age floors. Actual marker rank, conditioning, target availability and reference-row gates remain to be tested after the freeze.

The final documents agree on exact-name all-gene summation, integer validation and the `2^53 - 1` bound for input counts, aggregate counts and selected-library totals; the header identity and selected cohort; reference-gene eligibility and geometric-mean-one median-ratio factors; log base two and pseudocount one; refitting normalization after every cohort deletion; nonconstant transformed targets; model/fit thresholds; arithmetic cohort means; and the descriptive residual-RMSE definition. The ordered machine-readable classifier now explicitly requires the entire fit inventory before assigning a uniform direction and preserves primary failure and incomplete-family outcomes. Its numerical-zero band is clearly separated from biological importance.

The protocol fixes Python 3.12.16, NumPy 2.3.5 and SciPy 1.17.0; the two numerical-library pins agree with `requirements-analysis.txt`. It explicitly records `confirmatory_evidence: false`, prohibits inferential intervals/p-values, and preserves the failed strict cohort screen, inseparable age/collection-day status and unverified upstream feature/export identity. No inferential or causal claim is introduced by the revised labels.

**Disposition:** these document versions pass the prospective consistency review for the stated descriptive-only scope. No unresolved protocol-document contradiction was identified. This finding permits the documents to be publicly frozen; it does not assert that the public freeze has already occurred, that the engine has been verified, that input gates will pass, or that an analysis result exists. Execution still requires verification of the actual public freeze and implementation review. Human scientific editorial approval and biological validation remain absent.
