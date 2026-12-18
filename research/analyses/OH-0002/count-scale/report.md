# A single unlogged count model reproduces all 2,331,450 liver values

**OH-0002 · GSE291420 · 18 December 2026 (Vietnam time) · executed measurement diagnostic · editorial draft**

## What changed

The liver file can be explained by a conventional count matrix divided by one size factor per sample. The construction predicts **all 1,165,725 entries held out of the spacing calibration**. Applying the specified DESeq2 median-of-ratios formula to the candidate integers then reproduces **every deposited value** within the published tolerance. A separate exact-arithmetic calculation confirms this result. Under that particular normalization rule, integer range, input set and tolerance, [only one integer matrix fits](uniqueness.md).

This resolves a question about the numbers themselves. The unlogged interpretation now has quantitative support beyond the filename. The file alone cannot establish how the authors produced it. The original gene assignments, export code and normalization settings remain unverified. Treat the candidate as a reconstruction conditional on a model. Do not use it as an independently supplied raw count matrix.

## Results

| Check | Observations | Failures | Largest absolute error |
| --- | ---: | ---: | ---: |
| Odd-row calibration and even-row prediction together, in count units | 2,331,450 | 0 | 1.630 × 10⁻⁹ |
| Even rows alone, units fixed from odd rows | 1,165,725 | 0 | Bounded by the full-table maximum above |
| Size factors from all-positive rows versus inverse column units | 45 | 0 | 3.553 × 10⁻¹⁵ |
| Candidate integers divided by predicted factors versus GEO | 2,331,450 | 0 | 5.821 × 10⁻¹⁰ |

There were **879,141 positive entries**, including 81,433 candidate ones. Each sample contained 1,031–2,321 candidate ones. The prediction tests include zeros. No sample, gene row or mismatch was excluded. All 45 samples had positive calibration anchors. The largest forward discrepancy divided by its allowed error was 0.005250 or less. The comparison used a mixed absolute and relative tolerance, so a large entry may have an absolute error greater than 10⁻¹⁰ and still pass.

The input consists of 51,810 genes across 45 male mouse liver samples. Only **11,308 rows** were positive in every sample and thus entered the specified ratio calculation. The 45 predicted factors ranged from approximately 0.4871 to 2.5095. The [results file](results.json) contains each factor, its independently derived reciprocal-unit comparison, the observed error maxima, split failure counts and run totals. The candidate integer table is represented by SHA-256 `abe42866853e530b12598d09b02f3830d9cd116b343553cc889fd743b2ff6fad`. Its canonical serialization is specified in the [plan](plan.md). Neither expression table is redistributed.

## Why this test discriminates

A sample with integer counts divided by one common positive number has a recognizable signature. If its smallest observed positive entry represents one count, dividing any other value by that unit gives an integer, up to export precision. A generic nonlinear transformation need not preserve that spacing. We used only odd-numbered data rows to choose each unit. The even rows could have falsified the construction, including by containing a smaller positive value.

That test alone is insufficient. Many choices of normalization could leave regular spacing. In the second check the candidate integers alone determine the factors. Each reference gene contributes the difference between a sample's log count and the mean log count for that gene across all 45 samples. Exponentiating the column median gives the factor. For an even number of references the two central log differences are averaged. The program then divides each candidate count by its factor, without fitting any additional multiplier or shift. The calculation follows the pinned DESeq2 [estimator](https://github.com/thelovelab/DESeq2/blob/050e50cb0ea2bd91fd6882e94d22f3b37e72aa69/R/core.R) and [normalized-count accessor](https://github.com/thelovelab/DESeq2/blob/050e50cb0ea2bd91fd6882e94d22f3b37e72aa69/R/methods.R). The implementation uses Python. No claim is made about the package version used in the original study.

The calibration used only odd rows. The parser read the whole table for validation. The previous project had already parsed the complete file, the method was chosen after the earlier study outcomes, and the factor calculation uses the full candidate matrix. The even rows provide an internal prediction check only. The 2.33 million entries are deterministic comparisons, not independent biological replicates or a measure of statistical significance.

## A separate exact check

The [second implementation](../../../../tools/certify_gse291420_scale.py) reads decimal tokens as exact fractions, redetermines the candidate using integer division, and sorts rational powers of ratios. It can verify the entire forward calculation without approximating a logarithm or root. All 45 factors and 2,331,450 entries passed. The [exact check record](exact-check.json) matches the candidate digest, reference count, per-sample summaries and archive budgets.

The [conditional uniqueness argument](uniqueness.md) was developed **after** seeing the compatibility result. Under the stated error bounds, another 32-bit nonnegative integer table producing this export could differ only by an integer multiplier per column. With the stipulated normalization rule, changing even one such multiplier would move the normalized values farther than the tolerance permits. Alternative preprocessing, reference populations, gene-specific factors, offsets or post-normalization rescaling fall outside this argument. This is a single AI-assisted investigation with separate implementations. Outside reproduction and human scientific review remain open.

## Comparison with sequencing metadata

The reconstructed column totals sum to **327,615,150 candidate counts**, compared with **765,269,114 recorded sequencing spots** in the [45-run inventory](../../../notes/2026-12-13-gse291420-raw-source-feasibility.md). No column exceeded its associated run total. If the exact archived reads were the inputs and each could contribute at most one count, the budget by itself excludes doubling eight columns. It leaves room to double or triple each of the other 37 columns individually. This demonstrates why the read totals alone do not establish uniqueness. Multi-assignment or different inputs could break the assumed bound. No reads were downloaded or processed.

## Implication for the CD38 question

The [source paper](https://doi.org/10.1111/acel.70357) describes DESeq2 normalization and the Table S1 caption describes a logarithmic transformation. The [prior audit](../measurement-audit/report.md) found direct numerical agreement between the GEO liver export and that worksheet. The [range check](../../../notes/2026-12-13-gse291420-log-range-clarification.md) already excluded one ordinary uniform log representation. This result adds a constructive unlogged explanation. The exact certificate covers the pinned **GEO decimal file**, without claiming that every worksheet token is identical.

The [earlier repeat](../report.md) applied `log2(1 + supplied value)`. Under this construction that is one logarithm of normalized abundance. A second logarithm is a less persuasive explanation of the opposing cohort directions. The negative adjusted result still contradicts the narrow positive prediction on supplied values. The [positive GSE314817 description](../gse314817-fractional-descriptive/report.md) still cannot separate age from collection cohort. We did not refit an age model, pool cohorts, infer cell counts from marker transcripts or update the status of either biological claim.

The most informative comparison would be the actual producer's integer matrix, ordered and serialized as specified, against the candidate digest above. A disagreement should prompt examination of gene identifiers, counting rules, sample set and any further transformations. It would challenge the historical interpretation even if this mathematical result still held.

## Reproduce or challenge the result

Use Python 3.12.16 and a full Git checkout that contains [the public freeze](https://github.com/streamentry/OpenHypothesis/commit/e62601d5bdb6ce289aa16a90e2141f16371ebd71). Both programs use the standard library. The first command retrieves only the missing checksum-pinned [GEO liver file](https://ftp.ncbi.nlm.nih.gov/geo/series/GSE291nnn/GSE291420/suppl/GSE291420_Ageing-mouse-liver_Normalized-Counts.txt.gz), 6,336,587 compressed bytes. Omit `--download` for offline verification with the existing cache.

```sh
python3 tools/gse291420_count_scale.py --verify --download
python3 tools/certify_gse291420_scale.py
```

The [primary execution](execution.json) pins inputs, implementation, runtime and original result. It started on 17 December at 17:31 UTC, which was 18 December in Vietnam. The original [protocol](protocol.json) and [plan](plan.md) precede this calculation. The first program requires exact replay of recorded floating-point summaries. If a platform differs, retain the discrepancy and report the exact checker separately. The [review note](../../../notes/2026-12-18-count-scale-review.md) records the implementation checks, source limits and editorial review. Please include the revision, source hash, result and any discrepancy in a [reproduction report](https://github.com/streamentry/OpenHypothesis/issues/new?template=reproduction-report.yml).
