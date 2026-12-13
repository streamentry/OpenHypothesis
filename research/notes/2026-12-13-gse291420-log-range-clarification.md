# GSE291420: a conditional clarification of the logarithmic scale

**Date:** 13 December 2026. **Status:** post-outcome interpretation note; editorial draft. **Related record:** OH-0002. This note uses the already published complete-matrix audit. No new expression file was downloaded or parsed, no age model was fitted, and no additional transformation was searched.

## Finding and boundary

The supplied liver matrix and Table S1's liver sheet cannot **uniformly be direct, unscaled `log2(1 + x)` outputs of finite, nonnegative ordinary double-precision values**. Their recorded range is incompatible with that specific interpretation.

This narrows the earlier statement that both files could already share a logarithmic transformation. It does **not** establish raw counts, the exact normalization procedure, DESeq2 size factors, or the scale of every individual target gene. Post-log rescaling, another representation, mixed units, or an inaccurate caption remain possible. The existing `measurement_provisional: true` and unresolved raw-count-replication gate remain appropriate.

## Evidence already in the archive

The [complete liver representation audit](../analyses/OH-0002/measurement-audit/report.md) tested 51,810 genes × 45 samples. Its [saved result](../analyses/OH-0002/measurement-audit/results.json), SHA-256 `1471477000692b499d8a96cf2e862c91b1d8b9d1fc9e3676bc5bbbee80d6cc94`, records:

- Both source matrices passed the finite, nonnegative numeric-input gates.
- Direct identity passed for every entry, with maximum absolute discrepancy `3.637978807091713e-12`.
- The additional mapping `Table S1 = log2(1 + GEO)` had maximum absolute error `688553.2249107626`.

These are existing aggregate results, not a new selection of genes or animals.

## Conditional argument

For a finite, nonnegative IEEE-754 binary64 value,

\[
0 \le x \le (2-2^{-52})\,2^{1023}.
\]

The exact `log2(1 + x)` is less than 1024; ordinary rounded evaluation can reach 1024. An overflow would produce a nonfinite result, not a finite value near 688,000. R's official [.Machine documentation](https://stat.ethz.ch/R-manual/R-devel/library/base/html/zMachine.html) describes ordinary double arithmetic and its maximum exponent, while its [logarithm documentation](https://stat.ethz.ch/R-manual/R-devel/library/base/html/Log.html) defines `log2` and `log1p`.

Suppose all observed Table S1 values were at most 1024. The audit's computed `log2(1 + GEO)` values would also lie between zero and 1024, so their absolute differences could not approach the recorded error of 688,553. Therefore at least one observed Table S1 value exceeds 1024. The direct-identity bound also places the corresponding supplied GEO value above 1024.

Consequently the full matrix cannot have been exported uniformly as the ordinary unscaled logarithmic output specified above. This is a necessary-range check, not identification of the actual producer operation. The assumption concerns ordinary finite-double log inputs; it does not cover arbitrary-precision custom objects, post-log scale changes or other transformations.

## Reproduce the archived-summary check

Run from the repository root with standard-library Python:

```python
import hashlib
import json
import math
from pathlib import Path
import sys

path = Path("research/analyses/OH-0002/measurement-audit/results.json")
data = path.read_bytes()
assert hashlib.sha256(data).hexdigest() == (
    "1471477000692b499d8a96cf2e862c91b1d8b9d1fc9e3676bc5bbbee80d6cc94"
)
result = json.loads(data)
comparisons = {item["mapping"]: item for item in result["comparisons"]}
assert result["all_input_gates_passed"]
assert comparisons["identity"]["every_cell_passes"]
bound = math.log2(sys.float_info.max + 1.0)
assert bound == 1024.0
assert comparisons["log2p1"]["max_absolute_error"] > bound
print(bound, comparisons["log2p1"]["max_absolute_error"])
```

Actual check on 13 December 2026, Python 3.12.16: `1024.0 688553.2249107626`. Only the archived JSON was read. The argument above supplies the implication; the short check verifies its numerical premises.

## Decision

Use this clarification when interpreting the existing caption conflict and seeking the exact input object/export operation. The [prepared producer question](2026-12-13-gse291420-provenance-request.md) already requests that evidence. Its proposed message remains unchanged while authorization is pending.

Do not reinterpret the original regression as a verified raw-count analysis or use this bound to justify another age-model family. A producer script with source inputs and parameters, or a separately documented count representation, is still needed. The original frozen comparisons and published outcomes are retained as historical records.

AI assistance: ChatGPT, identified in this environment as GPT-6 Astra Pro, derived and checked the conditional bound, verified its archived numerical premises, and obtained a separate same-model adversarial review. That review is not human scientific approval or independent biological evidence.
