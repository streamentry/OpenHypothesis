# Can one unlogged count model reproduce the GSE291420 liver file?

**OH-0002 · 18 December 2026 · exploratory measurement diagnostic · draft**

## Decision and prior access

Would there be a concrete, reproducible reason to treat the deposited numbers as compatible with unlogged scaled integers? This matters because taking a logarithm of already logged measurements changes the interpretation of the published age models. A successful construction would establish a possible representation. The actual producer and upstream read assignments require their own evidence.

The [earlier audit](../measurement-audit/report.md) finished its two comparisons and stops there. Both files were previously parsed. Direct identity, the failed additional logarithm, the [range argument](../../../notes/2026-12-13-gse291420-log-range-clarification.md), fractional target values, previous age results and [run sizes](../../../notes/2026-12-13-gse291420-raw-source-feasibility.md) are known. This is a new post-outcome question. No new spacing, integer reconstruction, size factor, reference count or read-budget comparison was computed before this plan. Publish this plan and [protocol](protocol.json) in a public Git commit before the first such calculation. The split below checks prediction on withheld rows within one known data set. It cannot supply independent biological replication.

The [paper](https://doi.org/10.1111/acel.70357) names DESeq2 for library normalization and describes a log transformation in the Table S1 caption. The [reference algorithm](https://github.com/thelovelab/DESeq2/blob/050e50cb0ea2bd91fd6882e94d22f3b37e72aa69/R/core.R) and [normalized accessor](https://github.com/thelovelab/DESeq2/blob/050e50cb0ea2bd91fd6882e94d22f3b37e72aa69/R/methods.R) motivate a single candidate. These inspected functions specify the mathematical comparator. The authors' exact software version and export settings are unknown.

## Inputs and stopping rules

Use the [frozen source specification](../measurement-audit/protocol.json) for its GEO object only. Require the exact compressed length and SHA-256, header matching the fixed [map](../replication/samples.csv), all 51,810 unique ordered nonempty symbols with their original sequence digest and exactly 45 explicit finite nonnegative numbers per row. Preserve source order. Join the [run inventory](../../../../data/manifests/2026-12-13-gse291420-raw-source-feasibility.json) using the literal column, GEO, BioSample, experiment and source title. Require 45 unique single-end runs with positive spot counts. Unavailable or invalid inputs, identities or anchors stop the check. No redistributing source or candidate matrices, read-file acquisition, filtering, imputation, age fitting, outcome-selected genes or alternate normalization.

## Fixed checks

1. **Integer spacing.** Number data rows from one after the header. In each sample j take the smallest strictly positive entry from **odd** rows as the unit u[j]. Assume the calibration rows contain an entry corresponding to one count. Never learn or refine this unit using even rows. For every supplied value x, let q = x / u[j] and K be its nearest integer (ties to even). Require 0 ≤ K ≤ 2,147,483,647, K = 0 iff x = 0 and |q − K| ≤ 1e-10 + 1e-12 × |K|. Record odd and even failures, maximum absolute errors, positive cells and occurrences of K = 1 by sample. Every one of the 2,331,450 cells must pass. A failure rejects this particular calibration, which can also fail when a unit value is missing. Stop before the normalization check on any failure.
2. **Forward prediction.** From K alone take every row strictly positive in all 45 columns. If none exists, stop with the dedicated label. For each reference row subtract its mean natural log count across all columns from each log count. For each column exponentiate the median of those residuals, averaging the two central log values for even reference size. Call the result s[j]. No fitted scale, recentering, extra control genes, external samples or fitted log transform. Compare s[j] to 1/u[j] and every x to K/s[j]. For each use |observed − expected| ≤ 1e-10 + 1e-12 × |expected|. Require all 45 factors and all cells. The holdout pertains only to step 1. Step 2 uses the entire candidate matrix.
3. **Independent physical constraint.** After a complete spacing pass, sum K in each column to give T[j]. Compare with the corresponding number of archived single-end spots S[j]. If the same library was used and each read could contribute at most one assigned count, then T[j] ≤ S[j]. Report floor(S[j]/T[j]) for each column. Zero contradicts this conditional budget. One excludes a whole-column multiplier of two or larger under those assumptions. Higher values leave such multipliers possible from this budget alone. This contextual check cannot decide either mathematical gate. Overlapping assignments, different input reads, and processing differences can invalidate the assumptions.

Use binary64, accurate sums of logs and natural logs. Tolerances accommodate decimal serialization and numerical arithmetic and are much smaller than half a count over the entire allowed integer range. Record per-column counts and worst errors, aggregate outcomes, reference count, a deterministic candidate SHA-256 over ASCII decimal integers joined by tabs with LF per data row (no header or symbols), and the environment, commands, timestamps, input and code hashes. Preserve the first record. Rechecks compare outputs read-only. Use synthetic counterexamples and a separately implemented numerical check before interpretation. No inferential tests or intervals apply to a deterministic file comparison.

## What would change

| Outcome | Decision |
| --- | --- |
| `input_gate_failed` | No substantive result. Resolve source identity or completeness first. |
| `spacing_rejected` | No full integer representation by this calibration. Keep the scale unresolved. |
| `no_reference_rows` | Spacing is compatible but the declared normalizer cannot be evaluated. |
| `spacing_only` | A scaled-integer interpretation fits. The full 45-column default-ratio construction fails. Other normalization inputs or settings remain possible. |
| `full_ratio_compatible` | A candidate integer matrix reproduces the supplied values under the specified unlogged model. This supports that interpretation while leaving actual production unverified. |

The forward check is a consistency test on a matrix inferred from the same export. It is possible for different processes to yield identical values. A match cannot identify the original reads, count software or parameters. A failure cannot establish a logged representation. Keep all prior results, provisional measurement flags and original stopping decisions. No expansion to other estimators, tolerances or organs after seeing this result. Producer documentation and human review remain separate questions.
