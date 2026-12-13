# OH-0002: a descriptive age/collection-cohort check in GSE314817

Protocol version 1.0 | 2026-12-13 | Editorial draft | Freeze before expression-row inspection

## Question and intended decision

In the 51 deposited male liver samples from GSE314817, what are the directions of the linear associations of age/collection cohort with median-ratio-normalized Cd38 RNA, before and after adjustment for Adgre1 and Csf1r RNA? Do those directions change when each entire age cohort is omitted once?

This is a **new descriptive check on a documented raw-count representation**. It is not a successful pass of the earlier independent-cohort screen and does not replace any previous result. The strict screen remains failed: the study reports that samples from each age group were collected on the same day over several months, and sample-level metadata does not separate age from collection day. There are six observed age cohorts, not 51 independently assigned age exposures.

The immediate project decision is whether the previous supplied-value direction also appears on a separately normalized count representation, or whether a disagreement must be retained in the evidence ledger. Either result changes the description of cross-cohort consistency. Neither justifies prioritizing a biological intervention or establishes a general aging effect. This check does not close the gate for an independent, design-compatible confirmatory replication.

No animal-level confidence interval, p-value, bootstrap significance result or causal interpretation will be reported. A numerical estimate and a finite set of deletion diagnostics do not measure uncertainty over unobserved collection days, animal suppliers, birth cohorts or cages. A biologically useful effect threshold remains unspecified; sign stability is a diagnostic, not evidence of practical importance.

## Prior information and public freeze

The project has already seen its original normalization failure, post-QC inconclusive result, GSE291420 provisional negative conditional association and later same-cohort diagnostics. The rationale for this new check is therefore informed by earlier outcomes. The GSE314817 target outcomes have not been inspected.

Before the freeze, permitted access comprises the primary paper's methods and data availability, GEO/ENA metadata, the code archive's source descriptions, and the first decompressed matrix header line. Compressed streaming may read ahead; no expression row identifiers, numeric values, Cd38 outcomes or marker correlations may be inspected before the public freeze. Record the exact access depth and header digest in the source manifest.

Publish this plan, its machine-readable protocol, the exact sample map and the metadata screen in public Git history before expression download/parsing. Record the resulting full commit SHA. Preserve them unchanged after outcome access. Any necessary format amendment must state what had been seen and must be published separately before continuing. An unsuccessful gate is an outcome; it does not authorize choosing another transformation, age window or target gene.

## Source, cohort and design limits

Primary source: Shavlakadze et al., *Multitissue, multi–time point transcriptomic atlas of aging in mice and rats*, Science Advances (2026), [doi:10.1126/sciadv.ady8401](https://doi.org/10.1126/sciadv.ady8401), [PMC13082319](https://pmc.ncbi.nlm.nih.gov/articles/PMC13082319/). Mouse data: [GSE314817](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE314817). The paper's separate Tabula Muris Senis reanalysis and rat GSE314970 data are not this cohort.

Use `GSE314817_mouse_raw_counts_wo_muscle.txt.gz`, which GEO describes as tab-separated raw counts and the source code documentation directs readers to obtain from GEO. The observed compressed object size is 80,287,289 bytes. Record its compressed SHA-256 after acquisition; a name or integer check alone does not prove the producer's complete alignment/export recipe. Do not redistribute the upstream count matrix. The paper's license does not automatically license every data object or replace source attribution.

Include all 51 male C57BL/6J liver records selected using metadata: 6 months (8), 12 months (8), 18 months (8), 21 months (7), 24 months (10), and 27 months (10). Exclude females and other tissues prospectively. The sample map must link each matrix column to a unique liver sample, explicit animal identifier, GSM, BioSample and SRA experiment. Multiple sequencing identifiers alone do not establish separate animals. Any duplicate animal or missing/conflicting identity stops the check.

The paper reports purchase at different ages and approximately 12 weeks at the study facility before collection. Earlier supplier history, birth cohort, cage membership and sample-level collection dates remain unresolved. Common extraction and sequencing do not remove collection-day confounding. Survivor selection and the different age range also limit comparisons with the earlier cohort. Do not infer batches or cages from accession order, library numbers or animal identifiers, and do not invent a collection-day covariate that is indistinguishable from age.

## Fixed measurement and input gates

The inspected header contains exactly `GeneName` followed by 2,432 unique numeric library identifiers. Its 19,465 bytes, including the final newline, have SHA-256 `98067c614b8480ee3c2fef15321ded88fff647ab929b2f365bccaceccecd5595`. All 51 selected library identifiers match exactly once. The machine-readable protocol fixes this schema and the exact sample map. Reject inconsistent row widths, ambiguous or missing selected sample columns, nonfinite/negative/noninteger selected counts, a zero total-count selected library, and any unsupported gene-identifier scheme. Validate all selected entries, not only the three target rows. Parse exact integers before floating conversion, allowing an integer written in decimal/scientific notation only if it is exactly integral. Every input count, aggregated symbol count and selected library total must be at most `2^53 - 1`. Report the full source row count and retained symbol count. Do not silently guess an alias from a numerical expression value.

The only target genes are exact `GeneName` values `Cd38`, `Adgre1` and `Csf1r`. **Sum every supplied row once by exact gene name, for all genes before normalization.** The primary [code archive](https://doi.org/10.5281/zenodo.18190271), `preprocess.ipynb` code cell 2, explicitly links its raw mouse input to GSE314817 and performs `group_by(GeneName)` followed by column sums before assigning row names. This source-code evidence was inspected before any expression rows and led to the prospective aggregation choice. The notebook's generic local filename `mouse_cnt.txt` does not prove byte identity with this exact GEO object, and the lack of internal feature identifiers leaves upstream feature assignments unverified. The measured object is therefore **symbol-aggregated supplied raw counts**, not an independent reconstruction of read-to-gene assignments.

Do not deduplicate identical numeric rows, aggregate only targets, or infer which source rows are accidental. Record every symbol's source-row multiplicity, the three target multiplicities, source/aggregate row counts and exact preservation of each selected library total. A single source row contributes exactly once, whether its name is unique or repeated. Reject blank names, the protocol's explicit missing-name tokens, leading/trailing whitespace, summary names beginning `__`, and spike-in names beginning `ERCC-`. Retain all other rows through the declared aggregation. No substitute markers, data-driven gene filters or genome-wide associations are permitted.

For the full cohort and each retained subset, require all three targets to have at least 10 raw counts in at least half of the included animals, rounded up. Each transformed target must be nonconstant. Require at least 1,000 genes with strictly positive counts in every included sample for median-ratio normalization. A failed full-cohort identity, measurement, availability or normalization gate makes the descriptive check infeasible, with no replacement full-cohort model. A failed deletion fit is retained and prevents a stable-direction description.

For every fit set, calculate each reference gene's geometric mean across its included samples; each sample's size factor is the median of count/geometric-mean ratios over the all-positive reference genes. Rescale factors to geometric mean one. Transform each target as `log2(1 + count / size_factor)`. Re-estimate the reference set and factors after each whole-cohort deletion. This follows the median-ratio principle of [Anders and Huber (2010), equation 5](https://doi.org/10.1186/gb-2010-11-10-r106); it is not a reproduction of the source authors' differential-expression pipeline.

## Two descriptive models

Let `a = (age_months - 6) / 12`. Fit ordinary least squares with an intercept and equal weight for each included animal:

1. `logCd38 ~ a`.
2. `logCd38 ~ a + logAdgre1 + logCsf1r`.

Unequal cohort sizes therefore have their ordinary animal-count weights; do not choose weights after seeing outcomes. Use stable QR/SVD least squares. Require at least 20 animals, four distinct ages, full column rank and at least 10 residual degrees of freedom. Report all coefficients, rank, residual degrees of freedom, residual RMSE (`sqrt(sum(residual^2) / n)`), leverage range and the condition number after dividing nonconstant columns by their population standard deviations without centering. A condition number above `1e8`, nonfinite fit, or leverage at least `1 - 1e-10` stops that fit. These are numerical/availability gates, not guarantees of inferential validity.

Report the age coefficient per 12 months on the transformed scale. Because of the pseudocount, `2^beta` is not an exact biological fold change. Marker RNA is not a cell count; adjustment does not identify macrophage abundance, a mediated fraction, a cell-intrinsic process, protein activity or NAD concentration.

## Fixed deletion diagnostics and reporting

Omit all animals at each of 6, 12, 18, 21, 24 and 27 months once, re-estimate normalization, and refit both models. There are exactly **2 full-cohort fits and 12 deletion fits**. Keep every fit and failure. Do not add single-animal deletion tests, age cutoffs, nonlinear transformations, marker searches, alternate normalizations or pooled cross-study models after seeing outcomes.

Publish individual target counts, normalization factors and transformed values for all seven retained-sample sets; six age-cohort summaries; all 14 model records; and a figure showing observations and cohort means without inferential error bars. Each summary contains its full-cohort sample count and arithmetic mean of each target's full-cohort transformed values. The observed deletion minimum and maximum are **sensitivity ranges**, not confidence intervals, and the six deletion sets are overlapping subsets rather than six independent replications.

## Descriptive decision labels

Apply in order:

1. **`descriptive_check_infeasible`:** a full-cohort input, normalization, target-availability or model gate fails.
2. **`descriptive_sensitivity_family_incomplete`:** both full-cohort models are estimable but at least one required deletion fit is unavailable. Retain each specific failure.
3. **`uniformly_positive_descriptive_direction`:** both full-cohort age coefficients and all 12 deletion coefficients exceed the numerical-zero threshold `1e-10`.
4. **`uniformly_negative_descriptive_direction`:** both full-cohort age coefficients and all 12 deletion coefficients are below `-1e-10`.
5. **`mixed_or_numerically_zero_descriptive_direction`:** every other complete-family outcome, including a numerical zero, a sign difference between models or a deletion sign change.

The symmetric `1e-10` band is the existing numerical verifier's absolute tolerance, fixed before this cohort's outcomes. It avoids classifying floating-point residue as a direction. It is not a smallest biologically useful effect, equivalence margin or practical-importance threshold.

These labels describe only the fixed sample/model family. They are not support/contradiction tests for a causal aging mechanism, equivalence tests, or statements of generalizability. Report the two model-specific directions and deletion ranges even when the joint label is mixed. Preserve any disagreement with previous cohorts without selecting a preferred result. The strict metadata-screen failure remains true under every possible outcome.

## Execution, review and stopping

Publish source/checksum and metadata provenance, the public freeze, code/runtime versions, commands, derived data, all fit results, figure and a read-only numerical verification command. Keep upstream count matrices local. A separate implementation/numerical review must inspect actual results and failures; same-model AI review is not independent scientific replication or human editorial approval.

Stop after this fixed family. Do not launch additional Cd38 model searches merely because the result is mixed, small or inconvenient. The next substantive step must resolve a named source/design uncertainty or respond to an external methodological or experimental decision. Research status remains **draft**, and no result completes the project's outside-use, citation, human-review or biological-validation milestones.
