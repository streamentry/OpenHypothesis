# OH-0002: prospective Table S1 / GEO representation-equivalence audit

**Protocol version:** 1. **Date:** 2026-12-12. **Status at creation:** planned; not executed. **Scientific role:** post-outcome source-provenance audit of the same 45-animal cohort. The 45-sample supplied-value age-association result is already known. This plan does not create an independent cohort, a new confirmatory biological analysis, or an amendment to any earlier analysis.

## Decision and evidence

Can the complete liver matrix deposited in GSE291420 be connected numerically to the author's Table S1 using either of two explicitly specified representations? The [source audit](../../../notes/2026-12-12-gse291420-measurement-provenance.md) and [manifest](../../../../data/manifests/gse291420-measurement-provenance.json) record the documentary conflict and exact access history.

The primary [paper](https://doi.org/10.1111/acel.70357), Table S1 caption, associates the supplement with DESeq2-normalized abundance after a logarithmic transform. The [PMC version](https://pmc.ncbi.nlm.nih.gov/articles/PMC12783705/) binds Table S1 to `ACEL-25-e70357-s002.xlsx`. The official [BioStudies study](https://www.ebi.ac.uk/biostudies/api/v1/studies/S-EPMC12783705) and [directory endpoint](https://www.ebi.ac.uk/biostudies/api/v1/studies/S-EPMC12783705/info) expose that exact file. The caption does not specify the logarithm base or pseudocount. The [author's clustering notebook](https://github.com/ehningerd/Morsy-Scifo_et_al_mouse_aging_transcriptome/blob/2c8fb7af4122ace525f3b4749ebebc0292e3ecd0/HeatMaps_MfuzzClusters.Rmd) applies `log2(x + 1)` to a downstream input table, which motivates a candidate comparison but does not establish how either source file was exported.

Before this plan, only ZIP/workbook metadata, shared text, headers, and the liver gene-identifier column were inspected in Table S1. All 45 sample names and 51,810 unique gene symbols match GEO in the same order. The prior published target values were checked for fractionality. No Table S1 numeric expression values were converted, displayed, extracted as an expression matrix, or compared; no new fitted age-association outcome was obtained.

At public freeze, a separately frozen relative-expression diagnostic has also completed on the already published three-gene derivatives, with a negative primary age slope. The two mappings and tolerance below were written before that result returned and are unchanged by it. This disclosure does not imply any numerical access to Table S1 before freeze.

## Freeze and immutable inputs

Publish this plan, [protocol.json](protocol.json), and the linked source-audit records at a public immutable Git commit before any numerical comparison. Record that commit in the later execution provenance. Execution must verify that the plan and configuration bytes match that historical commit and that the existing sample map matches its fixed hash. This plan and protocol remain unchanged after execution; failures or amendments receive separate records.

| Input | Exact bytes | SHA-256 |
| --- | ---: | --- |
| [GEO liver matrix](https://ftp.ncbi.nlm.nih.gov/geo/series/GSE291nnn/GSE291420/suppl/GSE291420_Ageing-mouse-liver_Normalized-Counts.txt.gz) | 6,336,587 | `ac51111d4573346d573c40209593b88915d88485079861478940b7087708f909` |
| [Table S1 workbook](https://ftp.ebi.ac.uk/pub/databases/biostudies/S-EPMC/705/S-EPMC12783705/Files/ACEL-25-e70357-s002.xlsx) | 143,297,541 | `972f28d197282fb21f32090686433f808019dcb372139fae4752331d9ff4f507` |
| [Frozen 45-sample map](../replication/samples.csv) | Hash-verified | `62c69915276c119fcdee0f48f00d8ff0818b7d027c3718dd126f41704c33c0c6` |

The Table S1 sheet is `Liver`, internal ZIP path `xl/worksheets/sheet1.xml`, with declared range `A1:AT51811`. Cell A1 is `Gene Symbol`; B1:AT1 are the sample labels. The GEO header contains the 45 sample labels without a gene-ID header; each data row has one symbol plus 45 values. The newline-terminated UTF-8 gene-identifier sequence has SHA-256 `a70c46c2af0768a87a08f151227e57195ab88d6a33a13d3236fad2f60dfb8cd1`.

## Fixed scope and input gates

Use every one of the **51,810 gene rows and 45 sample columns**, a total of **2,331,450 cells**, from the liver sheet and the deposited liver matrix. Other sheets, genes selected by effect, and subsets selected by numerical agreement are outside scope.

Require both source hashes and byte counts; exact sheet name, path, and declared dimensions; the expected header; all 45 unique sample names in the frozen order; and exactly 51,810 unique nonempty gene symbols in the frozen sequence. No sorting, fuzzy matching, alias removal, identifier aggregation, row filtering, or silent reordering is allowed. The five existing `b` suffixes remain literal names.

Require a complete rectangular numeric matrix for both sources. Every expected spreadsheet expression cell must be explicitly present once and have a literal numeric value. Reject formulas even when cached values are available, spreadsheet errors, booleans, dates, text-formatted numbers, blanks, missing cells, duplicate cells, unexpected data rows or columns, and nonfinite or negative values. Do not impute zero. The GEO matrix must have exact row widths and numeric finite nonnegative values. Zero is allowed.

The gate checks may be interleaved with a streaming calculation for memory efficiency. Any gate failure invalidates all provisional comparison accumulators. It must produce an `input_gate_failed` decision and an error description; it must not produce a partial-equivalence claim or treat the inspected subset as the analysis population.

## Exactly two predeclared relationships

Let `G` denote the deposited GEO value and `S` the corresponding Table S1 value.

1. **Primary mapping hypothesis:** `S = log2(1 + G)`.
2. **Caption-error diagnostic:** `S = G`.

These are fixed representation checks. No offset, scale, pseudocount, logarithm base, or other parameter is estimated. No alternative transformation is searched after seeing errors. A failed result does not permit tolerance relaxation, gene exclusions, or an expansion of the transformation family in this audit.

For each relationship, calculate expected values in the forward direction and require, for every cell:

```text
abs(S - expected) <= 1e-10 + 1e-12 * abs(expected)
```

Use IEEE-754 binary64 arithmetic. The primary expression is evaluated as `math.log2(1.0 + G)` in Python. The tolerance accommodates finite-precision serialization; it is not a fitted measure of expected biological variation. All cells must satisfy the same criterion. Do not substitute correlation, similarity of distributions, selected target-gene matches, or a high proportion of matching cells for complete equivalence.

## Output and decisions

Publish an aggregate `results.json`, an `execution.json`, and a `per-column.csv` containing one record per sample and relationship. For each relationship report the complete cell count, count outside tolerance, maximum absolute error, and maximum error divided by its cell-specific tolerance. Per-column records contain the same counts and error summaries, preserving the literal sample names. No full raw expression matrices or target-value excerpts are exported.

If numerical overflow prevents a finite error/tolerance ratio, represent the summary explicitly as a string such as `overflow`, not a nonstandard JSON infinity. It cannot convert a failing comparison to a passing comparison. Comparison pass/fail always follows the fixed absolute-plus-relative tolerance above.

| Decision | Required observation | Permitted interpretation |
| --- | --- | --- |
| `equivalent_log2p1` | All input gates pass; primary mapping passes every cell; identity fails | GEO is numerically the unlogged counterpart of the author's Table S1 under this exact mapping and tolerance. Documentary support identifies Table S1 as normalized abundance. |
| `equivalent_identity_caption_conflict` | All input gates pass; identity passes every cell; primary mapping fails | The two supplied representations agree directly, exposing an unresolved conflict with the log-transformation caption. No automatic relabeling as unlogged DESeq2 counts. |
| `ambiguous_both_mappings` | All input gates pass; both mappings pass | Numerical comparison does not distinguish the two relationships. |
| `no_equivalence` | All input gates pass; neither mapping passes every cell | Neither frozen relationship establishes complete equivalence. Preserve the failure and unresolved semantics. |
| `input_gate_failed` | Any structural, provenance, identifier, or numeric gate fails | No representation-equivalence verdict is available. Preserve the error without substituting a partial matrix. |

Execution provenance must identify the public freeze commit, command, timestamps, Python/platform versions, implementation hash, plan/configuration/sample-map hashes, input source hashes and paths, output hashes, and any failure. A later replay must compare deterministic scientific outputs without overwriting the original execution record.

## Interpretation and stopping rule

This audit stops after the two complete comparisons or a gate failure. It does not fit an age model, recompute the existing outcomes, calculate the proposed marker ratio, re-estimate normalization, or process raw reads.

Successful numerical linkage establishes representation equivalence under the stated inputs and tolerance. Together with the author's caption it can narrow the deposited file's interpretation, but it does not reproduce the original GenomicAlignments/DESeq2 pipeline, recover size factors or options, prove that the author's documentation is correct, establish raw-count identity, or create biological independence. The previous age-associated result remains the same measured result with its original provenance. Any revised interpretation belongs in a new narrative record; the three earlier frozen numerical records remain untouched.

AI assistance: this prospective source-audit plan was drafted with ChatGPT, identified in the environment as GPT-6 Astra Pro. AI review is not human domain review or independent biological validation. The strongest objection is inaccurate author documentation: numerical equality to a supplement cannot independently establish the supplement's upstream processing.
