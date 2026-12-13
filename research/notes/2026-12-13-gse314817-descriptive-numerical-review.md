# GSE314817 descriptive check: separate numerical review

Date: 2026-12-13 | Editorial status: draft | Review type: AI computational review

## Scope and access boundary

This review evaluates whether the implementation and numerical outputs follow the [frozen descriptive plan](../analyses/OH-0002/gse314817-descriptive/plan.md) and [protocol](../analyses/OH-0002/gse314817-descriptive/protocol.json). It is a separate implementation by an AI reviewer, not human scientific review, an independently collected cohort, or biological validation. The reviewer read the primary engine before writing the checker; the separation concerns executable parsing, normalization and fitting paths, not blinded authorship or external peer review.

The public freeze is [9a854fd62ae933a5846ab63b960d0c0c3d4b9ce2](https://github.com/streamentry/OpenHypothesis/commit/9a854fd62ae933a5846ab63b960d0c0c3d4b9ce2). Before expression access, the reviewer matched the local plan, protocol, sample map, metadata-screen note, and metadata-screen manifest byte for byte to that commit. The review implementation and its synthetic tests were prepared before opening any real expression rows or primary numerical outputs.

**Review outcome: the recorded input-gate failure is reproduced exactly. The scientific analysis remains `descriptive_check_infeasible`, with zero model fits.** The review's `pass` status means that this failure and its preserved records agree with an independent bounded parse; it does not mean that GSE314817 passed the analysis gates.

## Actual-source result

The [primary execution](../analyses/OH-0002/gse314817-descriptive/execution.json) recorded `invalid_count` at 2026-12-13T02:19:57.333007Z. After the source cache and that failure were announced, the reviewer received authorization to hash the source and inspect only the prefix through the first rejected token. The original plan, protocol, sample map and primary outputs were preserved.

| Check | Independently observed result |
| --- | --- |
| Compressed source size | 80,287,289 bytes |
| Compressed source SHA-256 | `8ce8d807e0bf76afc740a5459e2f473c33ca49bc5e7ea5c2bae6cf3658e0c338` |
| Header | Exactly 19,465 bytes; SHA-256 matches the frozen header |
| First rejected source line | 7, including the header as line 1 |
| Exact gene name | `Tcea1`; not one of the three fixed target genes |
| Selected library | `1405838` |
| Literal selected token | `6530.978` |
| Rejection reason | Finite, positive, fractional value; not an exact integer |
| Complete source rows validated before the stop | 5 |
| Normalization sets and model fits attempted | 0 and 0 |
| Retained model records | All 14 required slots are unavailable with `invalid_count` |
| Final classification | `descriptive_check_infeasible` |

The bounded independent parser stopped on the same token and library as the primary engine. It did not parse subsequent source lines or perform a target-row search. Gzip buffering may have read ahead internally; such bytes were not parsed or inspected. Hashing necessarily read the complete compressed object but did not decode its later expression rows. Exact token provenance and the access boundary are in [numerical-review.json](../analyses/OH-0002/gse314817-descriptive/review/numerical-review.json).

This establishes that at least one selected entry violates the protocol's exact-integrality gate. It does **not** establish how the producer obtained the fraction, whether it reflects count allocation, rescaling, an export artifact, or another processing step, or which other entries are fractional. A filename containing “raw counts” does not resolve that measurement question. The audit makes no conclusion about Cd38 direction, either marker, normalization suitability after a different rule, or whole-file integrality.

The review checked the exact classification, five-row validation prefix, all unavailable records in JSON and CSV, empty derived/normalization/cohort-summary records, source identity, frozen documents, execution hashes, and engine/dependency code identities. All agree. There are **no actual coefficient, size-factor or transformed-target deviations to report**, because none were calculated; zero comparison counts in the machine-readable deviation fields are not numerical-fit validation.

## Separate implementation

The [checker](../analyses/OH-0002/gse314817-descriptive/review/independent_check.py) imports no project normalization, fitting, or parsing engine. It requires the public freeze SHA, a pinned compressed-source SHA, and an existing primary execution before expression parsing. It has no download operation and writes only its own review report. Replay with `--verify` is offline and read-only.

For an eligible source, the checker is prepared to parse every selected entry, sum exact Python integers by exact `GeneName`, and check all multiplicities and 51 library totals. Its separate numerical path estimates seven fresh normalizations using scalar logarithms, compensated summation for geometric means, and the ordinary arithmetic median of ratios. It solves the 14 fixed point fits with pivoted QR; the primary engine uses SVD. It independently calculates scaled-design rank and condition gates, leverage, residual RMSE with denominator `n`, cohort means, and ordered descriptive labels. **Those normalization and fitting paths were exercised only on synthetic fixtures; the actual source failed before they were reached.**

Neither implementation computes confidence intervals or p-values for this descriptive check. The six cohort deletions remain overlapping sensitivity sets.

## Pre-execution findings and synthetic checks

No blocking code/plan mismatch was identified in the fixed measurement, two models, whole-age-cohort deletions, numerical gates, or ordered direction labels. The initial review requested a test that distinguishes the arithmetic median of ratios from exponentiating a median of log ratios when the reference-gene count is even; the implementation author added that fixture before execution.

The reviewer's eight [synthetic tests](../analyses/OH-0002/gse314817-descriptive/review/test_independent_check.py) pass. Seven were prepared before reviewer expression access. They cover exact integer parsing near the safe bound; preservation of identical duplicate reference and target rows; even-reference median semantics; analytically known library factors; newly eligible reference genes after deletion; recovery of known point coefficients with QR; full-cohort and deletion gate failures; numerical-zero labels; and rejection of altered numerical comparisons. After the primary failure was announced, an eighth fixture was added before independently parsing the real source. It verifies that the bounded parser records a fractional token, does not reach a deliberately malformed later row, and preserves all 14 unavailable slots without normalization or fitting.

```bash
python3 research/analyses/OH-0002/gse314817-descriptive/review/test_independent_check.py -v
```

## Reproduction and code identity

The actual review was produced with:

```bash
python3 research/analyses/OH-0002/gse314817-descriptive/review/independent_check.py \
  --freeze-commit 9a854fd62ae933a5846ab63b960d0c0c3d4b9ce2 \
  --source-sha256 8ce8d807e0bf76afc740a5459e2f473c33ca49bc5e7ea5c2bae6cf3658e0c338 \
  --expect-input-stop-line 7
```

Add `--verify` to replay the saved review. The actual offline replay passed; exact byte hashes, sizes, and modification times were unchanged for all six primary outputs, the source cache, and the review report. A complete Git clone containing the public freeze and the pinned local source object is required. This reviewer has no source-download command.

| Artifact | SHA-256 |
| --- | --- |
| Primary descriptive engine | `8ebfc0cda1c08994fc61cb52a58b8a9735983e6ca314054bedb2a729d0c0b8f0` |
| Separate checker | `e1940df529e58912e94bc71cb7ffadd474c901eec07a703aa9901b40e6a75857` |
| Reviewer synthetic tests | `13d5d8d9f4fb86371072fb04b44d3157357f52d6e359cdb48138cbed0a239037` |
| Actual review JSON | `aaffa981eb7c12001d18f3a8362280ef5139fa6f0b5a39145d37d1eb39f0737b` |

Runtime: Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0. The JSON report records all primary dependency and output hashes as well as the source and frozen document hashes.

## Interpretation limit

The [strict metadata screen](2026-12-13-independent-cohort-screen.md) remains failed because age and collection cohort are not separated. Numerical agreement cannot establish independence of animal-level age exposure, validate the unknown upstream feature assignments, turn marker RNA into cell counts, identify a causal aging mechanism, or supply human editorial approval.
