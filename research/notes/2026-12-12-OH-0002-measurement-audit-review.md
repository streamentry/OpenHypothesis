# OH-0002 measurement audit: independent numerical and documentary review

Date: 2026-12-12. Reviewer: a separate ChatGPT agent pass, identified by the session as GPT-6 Astra Pro. Task: independently compare every cell under the two frozen relationships, audit schema/provenance, verify the Table S1 caption-to-file association, and challenge the interpretation. The reviewer did not implement the original audit engine. Author and reviewer are separate passes of the same model; this is AI-assisted software/source review, not independent biological evidence. No responsible human reviewer is recorded. Editorial status remains **draft**.

## Verdict

**No blocking numerical or input-identity discrepancy was found.** A separate parser/calculation reproduced the complete **51,810 × 45 = 2,331,450-cell** comparison and every one of the 90 per-column summary records exactly. The frozen decision `equivalent_identity_caption_conflict` is correct: direct identity passes every cell at the fixed tolerance; the forward `S1 = log2(1 + GEO)` hypothesis fails.

The primary-source caption is genuinely associated with this Table S1 workbook and explicitly includes liver. Nevertheless, the decision label is **not proof that the caption is wrong**. Equality is also compatible with both files sharing an already-transformed representation. Only the two declared relationships were tested; the result does not identify upstream processing or establish an unlogged abundance scale.

## Scope, provenance and immutable records

The reviewer read the complete frozen [plan](../analyses/OH-0002/measurement-audit/plan.md), [protocol](../analyses/OH-0002/measurement-audit/protocol.json), [source note](2026-12-12-gse291420-measurement-provenance.md), [manifest](../../data/manifests/gse291420-measurement-provenance.json), original [engine](../../tools/gse291420_measurement_audit.py), [tests](../../tools/gse291420_measurement_audit_test.py), [results](../analyses/OH-0002/measurement-audit/results.json), [per-column export](../analyses/OH-0002/measurement-audit/per-column.csv) and [execution](../analyses/OH-0002/measurement-audit/execution.json). All numerical cells in the liver sheet and GEO liver matrix were parsed for this review. No other organ, new mapping, fitted transformation, age model or ratio outcome was examined or calculated.

All four frozen documents and the fixed sample map are byte-identical to public freeze [`3fea35cf7cb3ea3f6ef819b8af4ce4264e6bdbb4`](https://github.com/streamentry/OpenHypothesis/commit/3fea35cf7cb3ea3f6ef819b8af4ce4264e6bdbb4). Both input files match the protocol's complete byte counts and SHA-256 values. Result/execution provenance agrees and the recorded output hashes match their files.

| First-execution artifact | SHA-256 |
| --- | --- |
| Original engine | `aca65eb7719236a1dfe664faa4bf7be29f81d99de72e48f7e49ed7d016ff07cc` |
| Results JSON | `1471477000692b499d8a96cf2e862c91b1d8b9d1fc9e3676bc5bbbee80d6cc94` |
| Per-column CSV | `8884f6fa2797bed484ce1dadc9e45d884a2a8cdd364d69b2b39d136a23611d7f` |
| Execution JSON | `aa745624289e892ccb325bd9a728d877e6f51820333bfbabc31d96e1a21864c3` |

The reviewer changed none of these files, the frozen documents, prior analyses or the original OH-0002 report. No raw expression matrix or target-expression excerpt was exported by the review.

## Separate full-matrix calculation

Environment: Python 3.12.16, openpyxl 3.1.5, lxml 6.1.1 and NumPy 2.3.5. The independent checker imported **no project audit module**. It read values using openpyxl's read-only cell iterator, paired them with a separately opened gzip/TSV stream, and accumulated binary64 comparison errors. It used the frozen `math.log2(1.0 + GEO)` expression and exactly `1e-10 + 1e-12 * abs(expected)` as the cell tolerance. No tolerance was fitted or enlarged.

A separate lxml inspection checked explicit worksheet structure so spreadsheet-reader coercion, inferred blanks or overwritten duplicate coordinates could not silently pass. It verified the unique Liver-to-`xl/worksheets/sheet1.xml` relationship, range `A1:AT51811`, all 51,811 rows including the header, and one explicit cell at every expected coordinate. All 2,331,450 expression cells contain literal finite nonnegative numbers with permitted numeric formatting; no formula, date, boolean, textual number, missing cell, extra cell or duplicate cell was accepted.

Both headers match the 45 literal frozen sample names in order, including all existing `b` suffixes. All 51,810 gene identifiers are unique, nonempty and identical in order across files. Their newline-terminated sequence hash is `a70c46c2af0768a87a08f151227e57195ab88d6a33a13d3236fad2f60dfb8cd1`. The complete GEO row widths, row count and end of file were checked; no filtering, sorting or aggregation occurred.

| Declared relationship | Cells tested | Outside tolerance | Maximum absolute error | Maximum error/tolerance |
| --- | ---: | ---: | ---: | ---: |
| `S1 = log2(1 + GEO)` | 2,331,450 | 879,141 | `688553.2249107626` | `5767103391057701.0` |
| `S1 = GEO` | 2,331,450 | 0 | `3.637978807091713e-12` | `0.00021494360215252987` |

Every aggregate and every numeric/string field in the 90 per-column records matches the saved output exactly. Identity means equivalence **within this declared tolerance**, not byte-identical files or identical decimal serialization. The rejected mapping is not rescued by the proportion of cells that happen to pass it.

## Caption-to-file binding

The [publisher's supporting-information listing](https://onlinelibrary.wiley.com/doi/10.1111/acel.70357) labels `acel70357-sup-0006-TableS1.xlsx` as Table S1. Its caption describes DESeq2 normalization and “Log-transformed normalized abundances,” explicitly listing liver among the eight organs. The statement applies to the supplied table, not merely to an unrelated figure or a generic analysis-method paragraph. Neither logarithm base nor pseudocount is specified there.

The reviewer independently retrieved the indexed [primary PMC article](https://pmc.ncbi.nlm.nih.gov/articles/PMC12783705/) with this exact search query:

```text
site:pmc.ncbi.nlm.nih.gov/articles/PMC12783705/ "ACEL-25-e70357-s002.xlsx" "Table S1"
```

The returned supporting-information passage contains the Table S1 caption immediately followed by the source locator `ACEL-25-e70357-s002.xlsx`. The next caption is Table S2 with a different locator, `ACEL-25-e70357-s006.xlsx`. This establishes the archived filename association directly; it was not inferred from matching dimensions, identifiers or file size. The [official BioStudies record](https://www.ebi.ac.uk/biostudies/api/v1/studies/S-EPMC12783705) separately lists the s002 file with the exact 143,297,541-byte size. Its pinned downloaded bytes contain the verified Liver sheet.

Access limitations are explicit: direct PMC access returned a browser challenge, the Europe PMC full-text XML attempt timed out, and the cached `article.xml` is BioC methods/article text without the supplementary caption. The caption/file association was checked in indexed primary PMC content, corroborated by the publisher's indexed caption. This review does not claim a successful full-JATS retrieval or direct publisher-workbook download.

## Failure handling and replay

All **19 original synthetic tests passed**. They cover fixed comparison decisions, a late mismatch, exact tolerance boundaries, malformed cells, reordered identifiers, formulas, date formatting, checksum/freeze failures, and protection of existing outputs. Code inspection confirms that an input-gate failure discards partial comparison summaries rather than declaring equivalence from an inspected subset. The original engine refuses to overwrite its existing output inventory.

The original `--verify` also compares the Python patch version embedded in provenance. That is a replay-portability limitation, not a discrepancy in the first calculation. A separate [replay verifier](../../tools/verify_gse291420_measurement_audit.py) waives only Python-version equality, rechecks source/engine/freeze identity and requires exact regenerated scientific results and CSV serialization. It prints original and current runtimes; it introduces no new numerical tolerance and does not rewrite historical provenance.

All **three replay-identity tests passed**. A real invocation of that separate verifier passed, with identical content hashes, byte counts and modification times for **61 protected files** before and after. Both original and reviewer runtimes were Python 3.12.16. This establishes successful replay here, not an observed reproduction on a different Python version or independent machine.

## Interpretation, strongest objection and next evidence

The strongest remaining objection is erroneous or incomplete producer documentation. Full numerical identity ties the exact GEO file to the author's exact supplementary representation. It does not prove the accuracy of that representation's description, recover raw counts, identify size factors or reproduce the GenomicAlignments/DESeq2 export pipeline. The test rejects `S1 = log2(1 + GEO)`; it does not reject every possible prior logarithmic transformation of both files.

This distinction matters for earlier analyses. **If** the supplied numbers already represent logarithms, the earlier `log2(1 + supplied)` regression applies an additional nonlinear transformation. The ratio diagnostic would then compare logged numbers, rather than underlying transcript abundances. Its algebraic invariance remains true for multiplicative factors applied directly to the supplied numbers, but a multiplicative factor on underlying abundance becomes an additive shift after a logarithm and need not cancel in that ratio. Neither possibility was selected or resolved by this audit.

The earlier arithmetic and frozen classifications therefore remain intact for their declared supplied-value estimands. They must not be promoted to verified abundance-scale associations or broad normalization robustness. A documented producer script with exact input identities and parameters, or independently obtained integer counts that reproduce the export, would address the remaining measurement question more directly. Reinterpreting an old output is not permission to overwrite its record or search extra transformations within this frozen audit.

## Editorial rubric

| Dimension | Score | Rationale |
| --- | ---: | --- |
| Scope | 2 | Two explicit representation relationships over one complete matrix. |
| Evidence | 1 | File/caption binding and numerical linkage verified; upstream measurement semantics remain unresolved. |
| Mechanism | 2 | Numerical mapping is distinguished from the unverified producer pipeline. |
| Rivals | 2 | Shared logged values, caption error and undocumented processing remain possible. |
| Falsifiability | 2 | Fixed all-cell tolerance and a rejected primary mapping are preserved. |
| Novelty | 2 | Provenance clarification is presented without a biological-discovery claim. |
| Feasibility | 2 | Complete sources, identities and actual execution are auditable. |
| Statistics | 2 | Deterministic tolerance decisions are separated from biological inference; no fitted mapping is selected. |
| Reproducibility | 2 | Independent complete comparison agrees; replay portability is bounded explicitly. |
| Integrity | 2 | First records are preserved; post-outcome/shared-model roles and access limits are disclosed. |

Total: **19/20**, an editorial-quality assessment rather than a probability of scientific truth. The absent human-approval gate keeps this record **draft**.
