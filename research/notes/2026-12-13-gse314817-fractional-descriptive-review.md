# GSE314817 fractional-count amendment: separate computational review

Date: 2026-12-13 | Editorial status: draft | Review type: AI computational review

## Scope and prospective boundary

This review checks the [v1.1 plan](../analyses/OH-0002/gse314817-fractional-descriptive/plan.md), [protocol](../analyses/OH-0002/gse314817-fractional-descriptive/protocol.json), implementation and eventual outputs. It preserves the [original integer-gate failure](../analyses/OH-0002/gse314817-descriptive/report.md) and its [completed review](2026-12-13-gse314817-descriptive-numerical-review.md).

The amendment was publicly frozen at [`05374881d05ae0d975b42ea3a2dc2743aaaee014`](https://github.com/streamentry/OpenHypothesis/commit/05374881d05ae0d975b42ea3a2dc2743aaaee014). The reviewer checked 15 exact document/ancestry identities spanning that freeze, the original freeze `9a854fd62ae933a5846ab63b960d0c0c3d4b9ce2`, and the preserved public stop commit `80e67b37c98980dc21baa283159faf229eb22cd3`. The [pre-freeze review](../analyses/OH-0002/gse314817-fractional-descriptive/review/pre_freeze_review.md) records the prospective scope comparison.

Before further source access, the only source-name check concerned the five previously validated rows: `Xkr4`, `Rp1`, `Sox17`, `Mrpl15` and `Lypla1`. None is one of the three targets. The already-known first failed token was `Tcea1`/`1405838`/`6530.978` on source line 7. [Prefix evidence](../analyses/OH-0002/gse314817-fractional-descriptive/review/pre_target_prefix_check.json) records the bounded access. The amendment is pre-target, not pre-data.

**Actual review outcome: pass for the fixed computation.** The separate implementation reproduces all 14 positive descriptive age coefficients and the label `uniformly_positive_descriptive_direction`. Exact accounting, conversion-error maxima, availability gates, seven normalizations, all coefficients and diagnostics, and the saved JSON/CSV records agree. This remains a descriptive, editorial-draft result; a computational pass does not repair the failed design screen or establish a causal aging effect.

The review was interrupted while waiting for the primary execution, before its actual-source checker had been launched. On resumption, the already prepared command was run unchanged. The [canonical report](../analyses/OH-0002/gse314817-fractional-descriptive/report.md) separately discloses an unavailable initial primary process session and an unchanged-command retry. The completed primary execution is timestamped 2026-12-13T02:35:59.165433Z. No abandoned process is counted as an additional test or replication.

## Actual source accounting and availability

The independently hashed compressed source has 80,287,289 bytes and SHA-256 `8ce8d807e0bf76afc740a5459e2f473c33ca49bc5e7ea5c2bae6cf3658e0c338`. The reviewer parsed all 25,113 source rows in the 51 selected libraries, covering 1,280,763 entries. Exact same-name aggregation produces 24,480 symbols; 329 names occur in multiple source rows. Cd38, Adgre1 and Csf1r each have one source row. Every symbol multiplicity and all 51 source-versus-aggregate library totals match exactly. Other library columns are outside this analysis's input set.

All three targets meet the exact `>=10` count-estimate threshold in every selected animal and therefore in every retained subset. All transformed-target, normalization and numerical model gates pass. The [review JSON](../analyses/OH-0002/gse314817-fractional-descriptive/review/numerical-review.json) records the actual comparisons and source/code identities.

| Conversion group | Values checked | Positive values | Maximum exact relative conversion error, displayed numerically |
| --- | ---: | ---: | ---: |
| Source cells | 1,280,763 | 828,460 | 1.1075761821301133 × 10^-16 |
| Symbol aggregates | 1,248,480 | 820,992 | 1.1075761821301133 × 10^-16 |
| Library totals | 51 | 51 | 1.0242189184529844 × 10^-16 |

The primary and reviewer implementations agree on the exact rational maxima, including their numerators and denominators. All are below the prospective `1e-12` conversion tolerance. Exact positivity and target eligibility, rather than rounded binary64 comparisons, determine the relevant gates.

| Retained set | Animals | Positive reference symbols |
| --- | ---: | ---: |
| Full | 51 | 13,940 |
| Omit 6 months | 43 | 14,021 |
| Omit 12 months | 43 | 14,005 |
| Omit 18 months | 43 | 14,001 |
| Omit 21 months | 44 | 14,001 |
| Omit 24 months | 41 | 13,994 |
| Omit 27 months | 41 | 13,977 |

## Actual numerical agreement

The independent full-cohort age coefficient is 0.4944859046237501 for the age-only model and 0.14318965000598818 after both marker covariates. The respective six-deletion ranges are 0.2875108837294397–0.7525786047507843 and 0.0786188800275981–0.22212150188703456. These are transformed-scale coefficients per 12 months and observed sensitivity ranges, not uncertainty intervals or biological effect thresholds.

| Compared quantity | Values | Maximum absolute primary-versus-reviewer difference |
| --- | ---: | ---: |
| All model coefficients | 42 | 1.3322676295501878 × 10^-14 |
| Age coefficients | 14 | 5.995204332975845 × 10^-15 |
| Size factors | 306 | 3.1086244689504383 × 10^-15 |
| Transformed target values | 918 | 3.552713678800501 × 10^-15 |
| Cohort means | 18 | 1.7763568394002505 × 10^-15 |
| Residual RMSE | 14 | 6.106226635438361 × 10^-16 |
| Minimum/maximum leverage | 28 | 3.6637359812630166 × 10^-15 |
| Scaled condition number | 14 | 8.526512829121202 × 10^-13 |

All comparisons pass the frozen `atol=1e-10`, `rtol=1e-9` tolerances. Exact metadata, decimal target values, library totals, multiplicities, conversion-error fractions, fit availability and labels agree without numerical tolerance. The sign classification is unchanged by the small computational differences between the two implementations.

## Independent executable paths

The [checker](../analyses/OH-0002/gse314817-fractional-descriptive/review/independent_check.py) imports no primary project parsing, normalization or fitting engine. The reviewer read the primary source code, so this is not a blinded implementation or external peer review. Its QR and comparison routines were copied from the reviewer's earlier separate checker into the new review directory; the old review files remain unchanged.

The [exact arithmetic helper](../analyses/OH-0002/gse314817-fractional-descriptive/review/exact_fraction.py) parses a decimal literal without rounding, then represents it as an exact rational number. Source-row sums, symbol aggregates and library totals therefore do not depend on the active Decimal arithmetic precision. The primary adapter independently uses integer coefficients and decimal exponents.

The checker compares conversion errors as exact rationals for source cells, symbol aggregates and library totals, verifies the `1e-12` bound, and rejects loss of positive values. It applies the `>=10` target threshold and reference positivity to exact aggregate values. Only then does it use binary64 aggregates for seven separately estimated median-ratio normalizations, scalar compensated log means, ordinary medians of ratios, and 14 pivoted-QR point-fit slots. The primary engine uses SVD for those fits. Neither path produces confidence intervals or p-values.

## Synthetic checks

Fourteen synthetic reviewer tests pass: eight exact-arithmetic tests and six parser/family tests. They include preservation of tiny terms lost by default Decimal addition, exact cap violations hidden by binary64 rounding, a value just below 10 rounding to 10, positive underflow, inaccurate subnormals, exact conversion-error boundaries, duplicate fractional-row conservation, even-reference median semantics, known normalization factors, changing reference sets after whole-cohort deletion, exact-threshold failure and recovery of known QR coefficients.

```bash
python3 -m unittest discover \
  -s research/analyses/OH-0002/gse314817-fractional-descriptive/review \
  -p 'test_*.py' -v
```

## Execution and replay

The actual independent command is:

```bash
python3 research/analyses/OH-0002/gse314817-fractional-descriptive/review/independent_check.py \
  --freeze-commit 05374881d05ae0d975b42ea3a2dc2743aaaee014
```

Add `--verify` to independently reconstruct and compare against the saved review. The main engine's offline replay command is:

```bash
python3 tools/gse314817_fractional_descriptive.py \
  --freeze-commit 05374881d05ae0d975b42ea3a2dc2743aaaee014 --verify
```

Both the main-engine and independent-checker offline replays passed with the same classification. The [protected-artifact audit](../analyses/OH-0002/gse314817-fractional-descriptive/review/protected-artifact-integrity.json) verifies unchanged bytes, sizes and modification times for 28 original/amended numerical, protocol, source, code and original-review files. The [reviewer replay record](../analyses/OH-0002/gse314817-fractional-descriptive/review/reviewer-replay-integrity.json) separately verifies that replay left the saved review unchanged. Reproduction needs the pinned source cache and full Git history containing the two prospective freezes and original public stop commit; the independent checker has no download operation.

Runtime: Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0. The primary adapter's SHA-256 is `5064323cc3f9d459f9e00a5d7a5bcad9f8207f045e9da37eaf5fde790f2941b0`; the independent checker's is `9bc0659f8135c993b16d1dc3af1946edb37ec26798e02e37e6daa7f1c683dad3`; its exact-arithmetic helper's is `8577024b8d454c7305f5a0c662c114a43dcd7e59a141da58a510540b1b0dd251`. All primary dependency and output hashes are recorded in the review JSON. The canonical report is maintained separately and was not treated as an immutable numerical input.

The completed review JSON has 37,711 bytes and SHA-256 `f08445404b41997e6da12ac51c72e6c21d57df829dd86ee9e269dd94256b6415`.

## Report review and editorial rubric

The canonical report's sample counts, all-source accounting, conversion maxima, reference counts, coefficient table, sensitivity ranges and declared limitations agree with the verified outputs. No factual numerical correction was required. The reviewer recommended replacing language about every available cohort with an explicit comparison of GSE314817 and GSE291420 on their respective measurement scales; the report owner applied that clarification. Opposite adjusted directions do not identify why the cohorts differ.

Scores follow the repository's [0–2 editorial rubric](../../docs/review-rubric.md). They assess the evidence package, not the probability that a biological hypothesis is true, and are not increased because the observed coefficients are positive.

| Dimension | Score | Reason |
| --- | ---: | --- |
| Scope | 2 | The exact samples, target variables, two models and finite deletion family are specified. |
| Evidence | 1 | Primary sources, access depth and bytes are traceable, but exact upstream assignment settings and feature-export identity remain unresolved. |
| Mechanism | 1 | Uncertain links are labeled; marker transcripts do not establish cell fractions, mediation or cell-intrinsic change. |
| Rivals | 2 | Collection/supplier conditions, composition or marker behavior, processing differences and the earlier negative direction are retained as alternatives. |
| Falsifiability | 1 | Fixed signs and failure labels can disconfirm a uniform direction within this family; the confounded design cannot discriminate the main causal rivals. |
| Novelty | 1 | The work is honestly presented as a bounded descriptive refinement; it establishes neither novel mechanism nor an exhaustive prior-art claim. |
| Feasibility | 2 | All source and numerical gates pass for the amended descriptive calculation, with explicit stopping rules and preserved original failure. |
| Statistics | 2 | Biological observations, shared collection conditions, absence of inferential uncertainty, overlapping deletions and finite reporting family are explicitly handled. |
| Reproducibility | 2 | Public freezes, source hashes, immutable parent result, exact accounting, executable outputs and separate numerical reconstruction are auditable. |
| Integrity | 2 | The original stop, amendment exposure, contrary evidence, retries, measurement limits and draft status remain disclosed. |
| **Total** | **16/20** | Below the provisional 18/20 editorial threshold; no human editorial approval is present. |

The human-review hard gate remains unmet independently of this score. Separate roles using the same AI model family are computational/editorial checks, not independent human reviewers. The numerical review provides no clinical or confirmatory status and does not establish outside researcher use, adoption or citation.

## Interpretation boundary

This is a separate AI computational audit, not human approval or biological replication. Fractional inputs are accepted under a newly disclosed measurement assumption; the exact upstream assignment parameters and feature-export identity remain unverified. Numerical consistency cannot separate age from collection cohort, validate marker RNA as a cell fraction, or identify a causal mechanism. The strict cohort screen and the original integer-gate failure remain preserved under every possible amendment result.
