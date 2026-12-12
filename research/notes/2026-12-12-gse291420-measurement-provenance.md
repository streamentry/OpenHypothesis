# GSE291420: measurement provenance and the Table S1 equivalence lead

**Date:** 2026-12-12. **Status:** draft source audit. **Related record:** OH-0002. This audit was conducted after the 45-sample repeat's outcome was known. It does not alter that outcome, its frozen protocol, or the original GSE132040 analyses.

## Decision

The exact GEO export semantics remain unresolved. A concrete primary-source connection is now available: the paper's Table S1 workbook has **all 45 liver sample names and all 51,810 unique gene symbols in exactly the same order** as the deposited liver matrix. The article describes Table S1 as log-transformed, DESeq2-normalized abundance. This provides a narrowly testable equivalence hypothesis, not an established numerical identity.

No Table S1 expression values were converted, displayed, retained in an extracted matrix, compared with GEO values, or used in a fitted model during this audit. The next step is a separately public-frozen full-matrix equivalence check. A match would connect the deposited representation to the author's documented supplementary representation; it would not reproduce the raw-read pipeline or recover unknown normalization parameters.

The [machine-readable manifest](../../data/manifests/gse291420-measurement-provenance.json) records source hashes, actual access depth, identifier checks, unsuccessful retrievals, and the remaining gate.

## Evidence and its limits

| Source | Verified observation | What remains unresolved |
| --- | --- | --- |
| [GEO series](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE291420&targ=self&form=text&view=brief) and [representative liver sample](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSM8835121&targ=self&form=text&view=brief) | The series supplies six organ matrices named `Normalized-Counts`; sample processing text describes supplementary gene counts as raw. | The actual operation that produced the deposited liver file. |
| [Paper, DOI 10.1111/acel.70357](https://doi.org/10.1111/acel.70357), methods and Table S1 caption | Methods describe count generation with GenomicAlignments followed by DESeq2 normalization. The Table S1 caption identifies normalized abundance after a logarithmic transform. | Caption alone gives neither logarithm base nor pseudocount; it does not identify the deposited GEO file by checksum. |
| [Author code at commit 2c8fb7a](https://github.com/ehningerd/Morsy-Scifo_et_al_mouse_aging_transcriptome/tree/2c8fb7af4122ace525f3b4749ebebc0292e3ecd0) | Five analysis notebooks consume existing CSV/XLSX expression tables. All three public commits were inspected. | No count-generation, DESeq2-normalization, or GEO export producer was found in that repository history. |
| [Released sample-derived values](../analyses/OH-0002/replication/sample-derived.csv) | Each of the 135 already released Cd38, Adgre1 and Csf1r supplied values is noninteger. | This is inconsistent with unchanged, unweighted integer read assignments, but does not identify a normalization method. Fractional values can have other causes. |
| [Official accession download listing](https://www.ncbi.nlm.nih.gov/geo/download/?acc=GSE291420&type=rnaseq_counts) and GDS filtered query | No NCBI-generated count representation was listed or returned by the accession-specific filter at access time. | This bounded negative check does not establish that raw reads, other processed representations, or future NCBI counts are absent. |
| [Table S1 archived workbook](https://ftp.ebi.ac.uk/pub/databases/biostudies/S-EPMC/705/S-EPMC12783705/Files/ACEL-25-e70357-s002.xlsx) | Exact sample-name and gene-symbol sequences agree with the GEO matrix. | Numerical equality under a specified transformation has not been tested. |

### Author code coverage

The public repository contains seven tracked files at `2c8fb7af4122ace525f3b4749ebebc0292e3ecd0`: a README, license, and five R Markdown notebooks. Its history has three commits, beginning with the README/license and then adding the notebooks. The notebooks cover organ correlations, clustering/heatmaps, mixed models, senescence markers, and intersection plots. They read previously processed expression tables; their outputs are downstream summaries or cluster tables. None was executed in this audit.

`HeatMaps_MfuzzClusters.Rmd` applies `log2(x + 1)` to an input DEG-expression table. That is evidence that the authors used this transformation in a downstream analysis. It does **not** establish that the same operation generated Table S1 or the GEO export. The distinction matters when defining the next comparison hypothesis.

### NCBI-generated counts check

The [official counts documentation](https://www.ncbi.nlm.nih.gov/geo/info/rnaseqcounts.html) describes a separate NCBI processing resource. The accession's download page returned only submitter-supplied organ matrices and metadata. An Entrez query combining `GSE291420[ACCN]` with the `rnaseq counts` filter returned zero records; the accession-only positive control returned 272 records, including the series. Both response bodies and the download listing were saved and hashed.

No raw-read processing was attempted. A future documented raw-count representation of these same animals could address measurement provenance, but it would not constitute a new independent biological cohort or a prospectively independent confirmation after the existing result is known.

## Table S1 retrieval and identifier audit

The publisher lists `acel70357-sup-0006-TableS1.xlsx` as a 136.7 MB attachment. The indexed [PMC article](https://pmc.ncbi.nlm.nih.gov/articles/PMC12783705/) explicitly associates Table S1 with the archive name `ACEL-25-e70357-s002.xlsx`. [BioStudies metadata](https://www.ebi.ac.uk/biostudies/api/v1/studies/S-EPMC12783705) lists that file, and its [public directory metadata](https://www.ebi.ac.uk/biostudies/api/v1/studies/S-EPMC12783705/info) supplies the archive location. Publisher download requests returned HTTP 403; the official BioStudies file returned HTTP 200 and a range request returned HTTP 206 with a valid XLSX ZIP signature.

| Property | Verified value |
| --- | --- |
| Workbook size | 143,297,541 bytes |
| Workbook SHA-256 | `972f28d197282fb21f32090686433f808019dcb372139fae4752331d9ff4f507` |
| Liver sheet | `Liver`; internal path `xl/worksheets/sheet1.xml` |
| Declared liver range | `A1:AT51811` |
| First cell | `Gene Symbol` |
| Sample columns | 45 unique names; same sequence as the frozen sample map |
| Gene identifiers | 51,810 nonempty, unique symbols; same sequence as GEO |
| Identifier-sequence SHA-256 | `a70c46c2af0768a87a08f151227e57195ab88d6a33a13d3236fad2f60dfb8cd1` |
| Target identifier occurrences | Cd38: 1; Adgre1: 1; Csf1r: 1 |

The identifier hash is defined as the UTF-8 gene-symbol strings joined by newline, with one final newline. The exact five `b` aliases from the frozen map are present without renaming. Sample identity is based on the existing [45-row map](../analyses/OH-0002/replication/samples.csv), SHA-256 `62c69915276c119fcdee0f48f00d8ff0818b7d027c3718dd126f41704c33c0c6`.

Access was limited to workbook ZIP metadata, the shared text dictionary, sheet dimensions, first-row headers, and the liver's gene-identifier column. An XML parser necessarily streamed through the sheet, but expression cell payloads were cleared without numerical conversion, retention, display, or comparison. The GEO file was re-downloaded and matched its existing frozen SHA-256 `ac51111d4573346d573c40209593b88915d88485079861478940b7087708f909`; only its header and gene identifiers were examined in this new comparison. The prior released target values were separately checked for fractionality, as disclosed above.

## Proposed finite equivalence audit

This section is a proposal. It is **not** a claim of public freeze or execution. The execution protocol and source checksums must first be made public at an immutable commit, with explicit disclosure that the previous age-association outcome is known. The later execution record must identify the implementation and its hash.

1. Pin the two input checksums and the frozen sample map. Recheck 45 unique sample names and 51,810 unique gene identifiers, with complete sequence equality. Stop on missing, duplicate, extra, reordered, or ambiguous identifiers unless the public protocol has explicitly defined a deterministic exact-identifier reordering policy beforehand.
2. Restrict the comparison to the complete liver matrix: **2,331,450 cells**. Do not select genes, samples, or subsets by agreement, abundance, age, or prior result. Do not search other organs for a favorable correspondence.
3. Specify `S1 = log2(1 + GEO)` as a candidate relationship, motivated by the caption and the author's downstream code but not established by them. Predeclare direct identity, `S1 = GEO`, as a separate diagnostic for an inaccurate log-transformation caption. These are two fixed checks, not fitted transformations. No estimated scale, shift, pseudocount, log base, regression, or post-result expansion is allowed.
4. Require complete, finite, nonnegative numeric inputs, one numeric cell per gene/sample pair, and no unresolved formulas or spreadsheet error cells. Do not coerce missing values to zero. Stop on any failure.
5. Compare in the forward direction with a fixed criterion such as `abs(observed - expected) <= 1e-10 + 1e-12 * abs(expected)`. Publish the tolerance before execution. Report the number of cells tested, cells outside tolerance, and maximum errors for **both** relationships, including failed relationships. A full-matrix equivalence claim requires every cell to pass. Three target-gene matches, a high correlation, or similar distributions are insufficient.
6. If precisely one relationship passes, report that specified representation equivalence and its documentary support. If neither passes, preserve the failure and leave export semantics unresolved. If more than one passes, report ambiguity. Do not respond to failure by loosening tolerance or trying new transformations within the same audit.
7. Preserve the original analyses and their provenance. A successful log mapping supports interpreting the GEO file as the unlogged counterpart of the paper's documented normalized abundance. It does not establish the exact DESeq2 options, size factors, original count matrix, or biological validity. Direct identity would instead expose a further caption/data inconsistency and requires correspondingly limited wording.

## Bounded fallback: a scale-cancelling contrast

If the source-equivalence audit remains unresolved, one separately frozen exploratory question could use `log2(Cd38) - 0.5*log2(Adgre1) - 0.5*log2(Csf1r)` on the same 45 animals. Algebraically, a common positive per-sample multiplicative factor cancels. Fixed gene-specific multipliers contribute only an intercept shift. A pseudocount would break exact cancellation; nonpositive target values would require a declared stop rather than ad hoc replacement.

This is a different estimand from the existing marker-adjusted regression: it fixes the marker coefficients rather than estimating them. Marker regulation can drive the contrast, and unknown nonlinear or sample-by-gene transformations need not cancel. A finite primary contrast and explicitly declared single-marker, early-age, and leave-one-animal-out sensitivities could diagnose one normalization-nuisance class. It cannot identify raw counts, cell abundance, cell-intrinsic induction, causality, or independent replication. No such contrast or outcome was computed here.

## Review and provenance

AI assistance: ChatGPT, identified in this environment as GPT-6 Astra Pro, retrieved primary metadata, inspected unexecuted source code, implemented the identifier-only audit, drafted this record, and assessed the bounded fallback. The same-model agent roles are not independent reviewers. No human domain review, author clarification, new biological validation, or external reproduction is claimed.

The strongest remaining objection is that a publication can describe its own supplement inaccurately. Even exact numerical correspondence to that supplement would establish a traceable representation link, not independently verify the upstream algorithm. An actual raw count matrix with producer code and normalization parameters would be stronger evidence. Raw source files remain in the ignored cache; their redistribution or relicensing is not asserted.
