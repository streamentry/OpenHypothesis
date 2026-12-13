# GSE314817: positive descriptive directions after a separate count-format amendment

Research date: 2026-12-13 | Analysis `OH-0002-GSE314817-fractional-descriptive-v1.1` | **Editorial draft**

## Result and scientific boundary

**All 14 prespecified age coefficients are positive in the 51 mapped male liver animals.** The full-cohort coefficient is **0.494486** before marker adjustment and **0.143190** after adjustment for Adgre1 and Csf1r, in transformed Cd38 units per 12 months. Each model also remains positive after separately omitting every whole age cohort. The frozen classification is `uniformly_positive_descriptive_direction`. These are the saved [results](results.json), with the complete fit inventory in [model-results.csv](model-results.csv).

This is a description of **age/collection-cohort differences in the deposited samples**. The stricter eligibility screen failed because age and collection cohort cannot be separated. No confidence interval, p-value, bootstrap significance, causal-age estimate or confirmatory claim is supplied. The original [v1 integer-validation failure](../gse314817-descriptive/report.md) remains unchanged and visible. This amendment reuses those same mapped animals; it is not another independent cohort relative to v1.

The positive directions differ from the earlier [GSE291420 marker-adjusted result](../report.md), which was negative on its supplied values and retains unresolved normalization provenance. Neither result cancels the other. The cohorts, measurements and design limitations differ, and no pooled coefficient or vote across studies is justified here.

## Why a separate amendment was needed

The original public freeze, [`9a854fd62ae933a5846ab63b960d0c0c3d4b9ce2`](https://github.com/streamentry/OpenHypothesis/commit/9a854fd62ae933a5846ab63b960d0c0c3d4b9ce2), required exact integer source cells. Its execution stopped at the finite positive non-target token `6530.978`, at source line 7, gene `Tcea1`, library `1405838`. Five complete rows had passed. A bounded [prefix check](review/pre_target_prefix_check.json) confirmed that none of those five gene names was one of the three targets. No target outcome was known when this amendment was chosen.

The amendment was published at [`05374881d05ae0d975b42ea3a2dc2743aaaee014`](https://github.com/streamentry/OpenHypothesis/commit/05374881d05ae0d975b42ea3a2dc2743aaaee014), before further source-row parsing. Its [plan](plan.md), complete [protocol](protocol.json) and [pre-freeze review](review/pre_freeze_review.md) preserve the original cohort, targets, normalization, two models, six whole-cohort deletions, gates and ordered classifier. This is **pre-target, not pre-data**: the failed non-target token, earlier source prefix and previous project results were already known.

Primary documentation supplies the representation rationale. [QIAGEN's OmicSoft FAQ](https://qiagen.my.salesforce-sites.com/KnowledgeBase/KnowledgeNavigatorPage?categoryName=BioX&id=kA4Sc0000000Pb7KAE) describes unnormalized fractional counts from probabilistic read assignment. Its [gene/transcript-count documentation](https://qiagen.my.salesforce-sites.com/KnowledgeBase/KnowledgeNavigatorPage?categoryName=BioX&id=kA46N0000008OwmSAE) distinguishes count output from normalized abundance and describes optional EM assignment and gene-level sums. The [study methods](https://pmc.ncbi.nlm.nih.gov/articles/PMC13082319/) identify ArrayStudio 11.7.4 and describe same-name raw-count summation before separate normalization; the [author notebook](https://doi.org/10.5281/zenodo.18190271) implements that summation and identifies its mouse input as GSE314817 counts. The frozen plan records exact code access and notebook identity.

Accordingly, this analysis uses **author-declared, symbol-aggregated supplied count estimates**. Current vendor documentation does not prove this export's exact settings, and the fractional token alone does not establish EM processing. Unique upstream feature identities, read-assignment parameters and a byte-identical reconstruction of the author's export remain unverified. No source value was rounded to an integer.

## Source, exact accounting and normalization

The [GEO supplement](https://ftp.ncbi.nlm.nih.gov/geo/series/GSE314nnn/GSE314817/suppl/GSE314817_mouse_raw_counts_wo_muscle.txt.gz) has **80,287,289 bytes**, SHA-256 `8ce8d807e0bf76afc740a5459e2f473c33ca49bc5e7ea5c2bae6cf3658e0c338`. Its header contains `GeneName` and 2,432 unique library IDs. The unchanged [sample map](../gse314817-descriptive/samples.csv) selects 51 distinct male C57BL/6J liver animals, aged 6/12/18/21/24/27 months, with counts 8/8/8/7/10/10. Identity and design evidence are retained in the [metadata screen](../../../notes/2026-12-13-independent-cohort-screen.md). Distinct animal identifiers do not by themselves establish independence from shared cage, collection or earlier supplier conditions.

All **25,113 source rows** were parsed for all 51 selected libraries: **1,280,763 source cells**. Exact same-name summation produced **24,480 symbols**; 329 names had more than one source row. Each of Cd38, Adgre1 and Csf1r appeared once. Every source row was included once, and all 51 source and aggregated library totals agree exactly. The other libraries were outside the analysis input set. Upstream expression matrices remain local and are not redistributed.

The adapter represents decimal values with exact integer coefficients and exponents. It checks every source cell, symbol aggregate and library total against the unchanged magnitude ceiling `2^53 - 1`; all values must be finite and nonnegative and every library total positive. Before binary64 calculation, positive values must remain positive and their exact relative conversion error must be no greater than `1e-12`. Exact rational comparisons, rather than rounded error estimates, enforce that limit.

| Conversion group | Values checked | Maximum relative error |
| --- | ---: | ---: |
| Selected source cells | 1,280,763 | 1.1075761821301133 × 10^-16 |
| Symbol aggregates | 1,248,480 | 1.1075761821301133 × 10^-16 |
| Library totals | 51 | 1.0242189184529844 × 10^-16 |

Exact conversion-error fractions, every symbol multiplicity and exact library totals are retained in `source_schema` in [results.json](results.json). Positivity is preserved for reference-set membership. The target-depth rule is evaluated on exact aggregated decimals: at least 10 count-estimate units in at least half the retained animals, rounded upward. It does not assert ten uniquely assigned reads. All three targets pass in all 51 animals and in every retained subset.

Each of seven sample sets receives a fresh median-ratio normalization using symbols positive in every retained sample, with size factors rescaled to geometric mean one. The full cohort has **13,940 reference symbols**, above the fixed 1,000-symbol minimum; deletion subsets have 13,977–14,021. Target values are transformed as `log2(1 + count_estimate / size_factor)`. These are the inherited descriptive normalization rules, not a reconstruction of the paper's edgeR/limma analysis.

## Complete fixed model family

The two equal-animal-weight OLS models are `logCd38 ~ a` and `logCd38 ~ a + logAdgre1 + logCsf1r`, where `a = (age_months - 6) / 12`. The coefficient describes a 12-month contrast on that transformed scale. Marker adjustment changes the statistical contrast; it does not measure macrophage abundance, isolate a cell-intrinsic effect or identify a mediated fraction.

| Retained set | Animals | Positive reference symbols | Age / collection-cohort coefficient | With both markers |
| --- | ---: | ---: | ---: | ---: |
| Full cohort | 51 | 13,940 | 0.494486 | 0.143190 |
| Omit 6 months | 43 | 14,021 | 0.752579 | 0.164335 |
| Omit 12 months | 43 | 14,005 | 0.466748 | 0.145528 |
| Omit 18 months | 43 | 14,001 | 0.489033 | 0.129518 |
| Omit 21 months | 44 | 14,001 | 0.511874 | 0.144226 |
| Omit 24 months | 41 | 13,994 | 0.526945 | 0.222122 |
| Omit 27 months | 41 | 13,977 | 0.287511 | 0.078619 |

All fits meet the frozen sample, age, residual-degree, rank, condition-number and leverage gates. Across the fixed family, the largest scaled uncentered condition number is 495.690 against a ceiling of `1e8`, and maximum leverage is 0.631018 against the threshold `1 - 1e-10`. The [model records](model-results.csv) retain each diagnostic and coefficient. Passing computational gates does not remove collection-cohort confounding.

The six deletion coefficients range from **0.287511 to 0.752579** for the age-only model and **0.078619 to 0.222122** for the adjusted model. These are observed sensitivity ranges from overlapping subsets, not uncertainty intervals or six independent replications. Every coefficient exceeds the frozen numerical-zero boundary of `1e-10`; that boundary is a numerical convention, not a biologically meaningful effect threshold.

![Saved full-cohort Cd38 values and six cohort means, alongside all 14 fixed descriptive age coefficients. No confidence intervals are shown; age and collection cohort are confounded.](descriptive.png)

The figure uses only saved derived values, cohort means and model records. Its [provenance](figure-provenance.json) pins those inputs and the rendering script. It introduces no additional model or significance calculation.

## Interpretation, rivals and stopping decision

**The narrow observed statement is that positive descriptive directions persist across this fixed family in GSE314817.** The GSE314817 and GSE291420 analyses show opposite adjusted directions on their respective supplied measurement scales; the reason for that difference remains unresolved. This does not establish a generally positive aging effect or rescue the failed strict design screen.

Several explanations remain compatible with these observations: biological differences between cohorts; age-linked collection or supplier conditions; differences in cell composition or marker behavior; and measurement or processing differences. This analysis cannot rank those explanations. The earlier GSE291420 negative coefficient has unresolved units; this newer dataset has unresolved age/collection separation and upstream assignment details. Opposite directions can therefore reflect design or measurement as well as biology. Selecting whichever result favors the hypothesis would be unjustified.

The direct follow-up questions are consequential and bounded: can the GSE291420 producer identify the exact export operation, and can domain reviewers identify a comparable dataset with age separated from collection conditions and adequate animal-level metadata? More models on these same samples cannot answer those questions. The [producer request](../../../notes/2026-12-13-gse291420-provenance-request.md) is prepared but remains unsent pending permission to notify an outside project.

**Stop after this complete fixed family.** No extra exclusions, marker choices, transformations, normalizations or age cutoffs were selected from these results. Retain the positive description, earlier contrary and inconclusive results, original input stops, and all unresolved provenance/design gates together. A claim of researcher adoption, citation, human review or biological validation requires separate observed evidence.

## Execution, review and reproduction

The recorded execution completed at **2026-12-13 02:35:59 UTC** using Python 3.12.16, NumPy 2.3.5 and SciPy 1.17.0. The initial local process session became unavailable before any output record was available; the identical command was restarted under the same public freeze, unchanged code and source. No intervening target-derived choice or model change was made. The successful [execution record](execution.json) supplies the actual command, complete parent identities, dependency hashes and output hashes.

| Artifact | SHA-256 |
| --- | --- |
| Adapter | `5064323cc3f9d459f9e00a5d7a5bcad9f8207f045e9da37eaf5fde790f2941b0` |
| Saved results | `86e2ef8b79af4a1081e52df9181ba6f34179569d649ad546700e8d0012530369` |
| Model table | `e0975e8e114065eeff63680958db326066c2efb6f2d7499695d71d5753e68c27` |
| Derived sample table | `9560cd5eff1d15edc453c5881ad5501ad77544449d7682843bf7b2dc1d5ee2fc` |
| Execution record | `8ff3e2416f2eac3cc1ac24e57cff9728fa95166ac60ebbdf4c92cde1221261a8` |

The adapter's 23 focused synthetic tests cover exact decimal accounting, conversion boundaries, availability thresholds, equivalence with the parent on integer fixtures, and read-only replay. A separate implementation using exact rational parsing, independently calculated median ratios and pivoted QR reproduced all 14 fits and seven normalizations. The maximum absolute difference is 5.9952 × 10^-15 across the 14 age coefficients and 1.3323 × 10^-14 across all 42 fitted coefficients, below the frozen absolute tolerance of 1e-10 (with relative tolerance 1e-9). Exact accounting, conversion-error maxima and availability gates also match. The [numerical review](../../../notes/2026-12-13-gse314817-fractional-descriptive-review.md) records the full comparisons and read-only replay evidence. Synthetic tests and multiple AI passes do not establish independent biological evidence.

From a full Git clone with the pinned numerical environment installed:

```sh
python3 tools/gse314817_fractional_descriptive.py --freeze-commit 05374881d05ae0d975b42ea3a2dc2743aaaee014 --verify
```

This is offline and read-only. Add `--download` explicitly to restore a missing cache, after which the exact compressed checksum must match. Existing mismatched caches and recorded outputs are not overwritten. Keep both public freezes and the parent stop commit in clone history. The [fresh-runner guide](../../../../docs/reproduction-gse314817.md) describes automated reproduction; its availability is not a claim that a hosted run has passed.

AI roles in this work covered source review, protocol critique, implementation, separate numerical reconstruction and editing, using the same session model family. They are separate computational checks, not independent human reviewers. Human editorial approval is absent. The record remains **draft**, and all clinical, causal, confirmatory and outside-use claims remain unmade.
