# OH-0002: GSE314817 descriptive check stopped at the input gate

**Date:** 13 December 2026. **Editorial status:** draft; AI-assisted work without recorded human domain approval. **Recorded result:** `descriptive_check_infeasible`. **Completed model fits:** 0 of 14. A separate implementation reproduced the source-input stop.

## Result and immediate meaning

The fixed descriptive check in 51 male liver samples stopped before normalization because a selected source value failed the prospectively required exact-integer count gate. Both full-cohort estimates and all twelve deletion estimates are unavailable. This is an executed input-validation failure, with **no evidence about the direction of an age association**. It cannot count as agreement or disagreement with earlier cohorts. The independently established age/collection-cohort confounding also remains unresolved. [Recorded results](results.json); [execution](execution.json); [strict metadata screen](../../../notes/2026-12-13-independent-cohort-screen.md).

| Fixed model | Full-cohort age coefficient per 12 months | Six deletion coefficients: minimum–maximum | Completed fits |
| --- | --- | --- | ---: |
| Age only | Unavailable | Unavailable | 0 of 7 |
| Age plus Adgre1 and Csf1r | Unavailable | Unavailable | 0 of 7 |

Unavailable estimates are not zeros. No confidence interval, p-value, practical-effect estimate or causal-age conclusion was produced.

## The observed stop

The compressed source matched the frozen size and its inspected header. The engine validated five expression rows, then stopped at **TSV line 7, library `1405838`**, recording failure code `invalid_count`. Line 1 is the header, so this is the sixth expression row. A separate parser confirmed the literal token **`6530.978`** on the **`Tcea1`** row: a finite, positive, fractional value, outside the frozen exact-integer rule. Tcea1 is not one of the three targets. [Failure details](results.json); [independent token and access-depth record](review/numerical-review.json).

The rejection concerns a source cell before complete symbol aggregation; it does not establish whether that gene's eventual sum would be integral. No rounding or silent coercion was applied.

The completed source-wide row count, unique-symbol count, all-gene multiplicities, target multiplicities and aggregated library totals are therefore **unavailable**. Five validated rows do not establish these properties for the full file. No later target search or alternative transformation is part of this execution. The metadata-selected animals remain recorded; no sample was removed to make the gate pass.

GEO and the authors describe the input as raw counts. That source description and the frozen exact-integer assumption are separate statements. This failure establishes incompatibility with the specified input gate; it does not establish that the file is corrupt, falsely labeled, normalized or logarithmic. A producer explanation would be needed to determine the reason for the observed representation.

## Cohort, source and prospective record

The source is the mouse dataset from Shavlakadze et al., *Multitissue, multi–time point transcriptomic atlas of aging in mice and rats*, [Science Advances, doi:10.1126/sciadv.ady8401](https://doi.org/10.1126/sciadv.ady8401), deposited as [GSE314817](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE314817). The [frozen sample map](samples.csv) links 51 distinct male C57BL/6J liver animals to library, GSM, BioSample and SRA-experiment identifiers. Ages 6, 12, 18, 21, 24 and 27 months contribute **8, 8, 8, 7, 10 and 10** animals, respectively.

The paper reports collection of each age group on its own day over several months. The deposited metadata cannot separate age from collection day; animal-source cohort, prior husbandry, cage and survivor-selection effects also remain unresolved. There are six observed age cohorts, not 51 independently assigned age exposures. Common extraction and sequencing do not identify a separate age effect. The [metadata screen](../../../notes/2026-12-13-independent-cohort-screen.md) failed before this separately scoped descriptive check was planned.

| Provenance item | Recorded identity |
| --- | --- |
| Source object | `GSE314817_mouse_raw_counts_wo_muscle.txt.gz` |
| Compressed size | 80,287,289 bytes |
| Compressed SHA-256 | `8ce8d807e0bf76afc740a5459e2f473c33ca49bc5e7ea5c2bae6cf3658e0c338` |
| Header | `GeneName` plus 2,432 unique numeric library IDs; 19,465 bytes |
| Header SHA-256 | `98067c614b8480ee3c2fef15321ded88fff647ab929b2f365bccaceccecd5595` |
| Public protocol freeze | [`9a854fd62ae933a5846ab63b960d0c0c3d4b9ce2`](https://github.com/streamentry/OpenHypothesis/commit/9a854fd62ae933a5846ab63b960d0c0c3d4b9ce2) |
| Initial execution | 2026-12-13 02:19:57 UTC |

The [plan](plan.md), [protocol](protocol.json) and sample map were published before expression-row inspection. Earlier OH-0002 outcomes were already known, which the plan discloses. Source descriptions, code and the header informed this new check; no GSE314817 target association informed its choices. Exact input, code, dependency, runtime and output identities are retained in [counts-source.json](counts-source.json) and [execution.json](execution.json).

## Fixed estimator and its uncompleted gates

The authors' accession-linked [`preprocess.ipynb`](https://zenodo.org/api/records/18190271/files/preprocess.ipynb/content), archived under [doi:10.5281/zenodo.18190271](https://doi.org/10.5281/zenodo.18190271), groups by exact `GeneName` and sums the supplied rows. Before outcome access, this protocol therefore specified summing **every source row once across all genes**, preserving identical rows and recording multiplicities. It did not specify dropping duplicates or aggregating only the three targets. This transparent estimator does not establish the upstream feature assignments or export recipe. Here, the measurement label describes the intended aggregation; completed aggregation was not established.

Every selected source value, aggregated cell and library total had to be an exact integer between 0 and `2^53−1`. Further gates would have required positive library totals, at least ten target counts in at least half the retained animals, three nonconstant transformed targets and at least 1,000 genes positive in every retained sample. Median-ratio size factors would be rescaled to geometric mean one and re-estimated after each entire age-cohort deletion. The fixed transformation was `log2(1 + count / size_factor)`.

The two models would regress transformed Cd38 on `a = (age_months − 6) / 12`, with an intercept, adding transformed Adgre1 and Csf1r in the adjusted model. Each animal would receive equal weight. Required fit gates were at least 20 animals, four ages, ten residual degrees of freedom, full rank, scaled-design condition number at most `1e8`, and maximum leverage below `1 − 1e−10`. Residual RMSE would use denominator `n`. None of these downstream normalization or fit checks was reached.

## Complete fixed-family record

Every planned model slot is retained below. “Mapped n” is prospective sample membership, not a successfully analyzed sample count. All coefficients and residual RMSE values are unavailable because of the same source-input failure. [Machine-readable model table](model-results.csv).

| Fit set | Model | Mapped n | Status |
| --- | --- | ---: | --- |
| Full cohort | Age only | 51 | Unavailable: `invalid_count` |
| Full cohort | Age plus both markers | 51 | Unavailable: `invalid_count` |
| Omit 6 months | Age only | 43 | Unavailable: `invalid_count` |
| Omit 6 months | Age plus both markers | 43 | Unavailable: `invalid_count` |
| Omit 12 months | Age only | 43 | Unavailable: `invalid_count` |
| Omit 12 months | Age plus both markers | 43 | Unavailable: `invalid_count` |
| Omit 18 months | Age only | 43 | Unavailable: `invalid_count` |
| Omit 18 months | Age plus both markers | 43 | Unavailable: `invalid_count` |
| Omit 21 months | Age only | 44 | Unavailable: `invalid_count` |
| Omit 21 months | Age plus both markers | 44 | Unavailable: `invalid_count` |
| Omit 24 months | Age only | 41 | Unavailable: `invalid_count` |
| Omit 24 months | Age plus both markers | 41 | Unavailable: `invalid_count` |
| Omit 27 months | Age only | 41 | Unavailable: `invalid_count` |
| Omit 27 months | Age plus both markers | 41 | Unavailable: `invalid_count` |

[Sample-derived values](sample-derived.csv) and [cohort summaries](cohort-summaries.csv) contain their column schemas and no data rows. No association figure is produced because there are no validated scientific estimates or transformed observations to plot.

## Relationship to earlier evidence and next decision

The [earlier OH-0002 report](../report.md) preserves the original 35-sample GSE132040 normalization failure, the inconclusive exploratory 33-sample follow-up, and the negative conditional GSE291420 supplied-value result with unresolved measurement provenance. The [same-cohort relative-expression diagnostic](../normalization-robustness/report.md) is a different estimand on those 45 animals. This failed GSE314817 attempt adds an input-feasibility finding, not another positive or negative coefficient. No estimates or samples are pooled.

Even an estimable marker-adjusted bulk association would not measure macrophage abundance, cell-intrinsic Cd38 induction, CD38 activity, NAD concentration or an intervention effect. The collection-cohort limitation would remain under every possible numerical direction.

The decision is to **preserve this stop and end the fixed family**. Resolving the producer's numeric representation, or obtaining a documented compatible input, could justify a separately published protocol with this observed failure disclosed. Rounding values, deleting offending rows, switching normalization or adding models would change the declared analysis and cannot replace this execution. Human domain review, outside use and biological validation remain separate milestones.

## Reproduction and review

Use a full Git clone with the public freeze history, Python **3.12.16**, and the pinned NumPy **2.3.5** / SciPy **1.17.0** dependencies. From the repository root:

```bash
python3 -m pip install -r requirements-analysis.txt
npm run reproduce:descriptive
npm run verify:descriptive
```

`reproduce:descriptive` may acquire a missing cache only after matching the recorded compressed SHA-256 and size. `verify:descriptive` uses an existing cache offline. Both preserve recorded results and provenance. A successful verification here means **reproducing the same input-gate stop**, not passing the scientific gates. The upstream matrix remains outside Git. Numeric replay tolerances are absolute `1e−10` and relative `1e−9`; source, code, freeze and output identities are checked exactly.

The [prospective methods review](../../../notes/2026-12-13-gse314817-descriptive-plan-review.md) and 26 synthetic engine tests cover the specified estimator and failure behavior. The [separate numerical review](../../../notes/2026-12-13-gse314817-descriptive-numerical-review.md) reproduced the exact source-input stop, all 14 unavailable records and empty derived tables; its [machine-readable comparison](review/numerical-review.json) records a pass for that bounded check. The reviewer parsed no later rows, searched no targets and attempted no normalization or fit. Gzip buffering may read ahead; buffered contents were not parsed or inspected. Separate AI implementation review is not independent biological replication or human editorial approval.
