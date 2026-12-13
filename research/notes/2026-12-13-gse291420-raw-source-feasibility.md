# GSE291420: source records and the remaining producer gap

**Date:** 2026-12-13. **Status:** draft, metadata-only source audit. **Related record:** OH-0002. The existing same-cohort outcomes are already known. No read-file contents or new expression values were downloaded, no expression analysis was performed, and no frozen record was changed.

## Decision

Public archive metadata now links **all 45 frozen liver samples to 45 distinct, public, single-end RNA-seq runs**, with exact GEO, BioSample, experiment and sample-title agreement. A complete run inventory, original filenames, provider-reported checksums and storage requirements are preserved in the [new source manifest](../../data/manifests/2026-12-13-gse291420-raw-source-feasibility.json).

This makes a bounded one-sample technical check concrete. It does **not** identify the producer of the GEO/Table S1 matrix, establish whether those values are logged, recover the original count matrix, or determine whether normalization was fitted within liver or across organs. The [earlier representation-audit result](../analyses/OH-0002/measurement-audit/report.md) and all provisional interpretation flags remain intact.

The smallest decisive next evidence is still the original export code and parameters. A new quantification from archived reads would have a different role: it could establish a declared, reproducible measurement procedure, but it would not automatically reproduce the authors' undisclosed procedure or become another biological cohort.

## What changed since the previous audit

The additions are **newly inspected metadata**, not a newly released dataset or new biological result:

- The prior ENA run-table attempt timed out. A current NCBI SRA experiment-package export succeeds for the exact 45 experiments in the frozen sample map. It resolves every experiment to one public run and its file representations.
- ENA experiment/run XML and a small, exact-run file report now independently resolve the first mapped sample. A direct HTTP HEAD request verifies the listed full-quality SRA object's availability and length, without reading its body.
- The institutional dataset catalog and the article's file listing were inspected. The catalog points back to GEO; the article listing includes a restricted supplementary ZIP whose contents remain unknown.
- The author's public `main` remains at the same previously inspected commit. Its public releases collection is empty. The three-commit history, five downstream notebooks and full expression-matrix comparison were not repeated.

The 45-run NCBI metadata response was **419,655 bytes**, SHA-256 `8b39b76a5b13a9e04b9a7b6ed2cd00f0153a505ab532c8ff003e6bd4e9d6adc9`. The manifest retains the exact query and parsed records. It does not claim that the full source XML was archived.

## Producer and archive checks

| Primary surface | Current observation | Boundary |
| --- | --- | --- |
| [Author repository](https://github.com/ehningerd/Morsy-Scifo_et_al_mouse_aging_transcriptome) | `main` is still `2c8fb7af4122ace525f3b4749ebebc0292e3ecd0`; tree `8ad650ea9f29807688f3546970c647dc5b480bf4`; last push 2026-01-14. Public releases API returns an empty list. | No changed code or release asset was available to inspect. A tag-namespace request returned HTTP 404; no exhaustive tag-absence claim is made. |
| [Paper data/code availability](https://doi.org/10.1111/acel.70357) | Directs readers to GSE291420 and the previously corrected author GitHub repository. | No separate producer archive was identified in this availability statement. |
| [DZNE dataset record 285054](https://pub.dzne.de/record/285054/) | Record `DZNE-2026-00178` links the study to the same GEO accession. | A catalog entry is not an additional count representation. |
| [DZNE article file listing](https://pub.dzne.de/record/283153/files/) | Lists the article PDFs and `DZNE-2026-00049 SUP.zip`, version 1, displayed as 23.64 MB, dated 2026-01-28, marked restricted. | The ZIP was not requested. Its contents cannot be inferred from its filename or size. |
| [Crossref DOI metadata](https://api.crossref.org/works/10.1111/acel.70357) | Empty `relation` object; links point to publisher article formats; Portico is listed as a preservation archive. | This does not prove that no dataset or producer exists elsewhere. |

Targeted title/DOI/repository searches did not identify another public producer archive. This is a bounded source check, not a systematic proof of absence. The restricted institutional ZIP is an uninspected lead, not evidence that an export script is present or absent.

## Complete liver run inventory

The fixed population is the existing [45-row sample map](../analyses/OH-0002/replication/samples.csv), SHA-256 `62c69915276c119fcdee0f48f00d8ff0818b7d027c3718dd126f41704c33c0c6`. The metadata query contains exactly its SRA experiment accessions. All returned records match the frozen GEO accession, BioSample and source title, belong to SRA study `SRP568759`, and describe liver, male, wild-type, single-end RNA-seq on an Illumina NovaSeq 6000. Each record has one distinct public run and one originally submitted FASTQ file.

| Metadata quantity | Verified value |
| --- | ---: |
| Frozen liver samples / returned experiments / distinct runs | 45 / 45 / 45 |
| Total spots | 765,269,114 |
| Total bases | 68,270,648,209 |
| Spots per run, minimum–maximum | 7,897,948–28,096,960 |
| Provider-reported mean read length across runs | 72.67–102.52 bases |
| Originally submitted FASTQ.gz files | 32,967,520,110 bytes |
| Full-quality SRA-format files | 25,086,298,837 bytes |
| SRA Lite files | 19,507,288,621 bytes |
| Smallest / largest originally submitted FASTQ.gz | 328,193,717 / 1,231,658,945 bytes |

These are archive metadata counts and file sizes, not independent measurements of downloaded contents. The manifest preserves both `RUN/@size` and each `SRAFile/@size`; file totals use the latter because those fields differ slightly for some archive representations.

**Every originally submitted filename ends in `_R1_trimmed.fastq.gz`.** This verifies a naming convention, not a particular trimming operation, filter, software version or parameter set. Together with the reported read lengths, it makes an assumption of untouched 111-base sequencer output inappropriate without further evidence. The original paper reports 111-base sequencing reads, but the archive metadata cannot establish how the deposited reads reached their current lengths. An archive label of “Original” identifies the submitted file; it does not certify that the submitter had performed no preprocessing.

The [NCBI format documentation](https://www.ncbi.nlm.nih.gov/sra/docs/sra-data-formats/) distinguishes full per-base qualities in SRA Normalized Format from simplified qualities in SRA Lite. **“SRA Normalized” is a storage-format label here, not a claim of normalized RNA expression.** Lite is therefore not a silent substitute for a full-quality source-reconstruction check.

## A precisely identified one-sample candidate

The candidate was selected as **row 1 of the existing frozen sample map before examining the run metadata**, without choosing on new expression values or sequencing quality. It remains a post-outcome technical candidate.

| Identifier | Value |
| --- | --- |
| Matrix column | `Lv_3M_c940` |
| GEO sample | `GSM8835121` |
| BioSample | `SAMN47268067` |
| SRA sample | `SRS24289164` |
| SRA experiment | `SRX27919360` |
| SRA run | `SRR32614114` |
| Study / BioProject | `SRP568759` / `PRJNA1233337` |
| Spots / bases | 15,606,733 / 1,277,794,439 |

The [NCBI experiment package](https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=sra&id=SRX27919360&retmode=xml), [ENA experiment XML](https://www.ebi.ac.uk/ena/browser/api/xml/SRX27919360?download=false) and [ENA run XML](https://www.ebi.ac.uk/ena/browser/api/xml/SRR32614114?download=false) establish this linkage. ENA's [exact-run file report](https://www.ebi.ac.uk/ena/portal/api/filereport?accession=SRR32614114&result=read_run&fields=run_accession,fastq_ftp,fastq_md5,fastq_bytes) supplies a FASTQ locator.

| Representation | Metadata size | Provider MD5 | Access observed in this audit |
| --- | ---: | --- | --- |
| Submitted `AGEING_GMC_BL6J_3M_mm_sr_SCIFO_ET4_c940_liver_R1_trimmed.fastq.gz`, version 1 | 638,176,241 bytes | `4b25f47668806e8a30bb5c02f5d85302` | Metadata only; original object is listed through Cloud Data Delivery. |
| Full-quality SRA object `SRR32614114`, version 1 | 478,884,262 bytes | `c8dfc591d17f7313ed2ac0f3ae17d031` | [Exact HTTPS object](https://sra-pub-run-odp.s3.amazonaws.com/sra/SRR32614114/SRR32614114) returned HEAD 200 and the matching Content-Length; no body read. |
| ENA-generated `SRR32614114.fastq.gz` | 678,927,090 bytes | `f22c5fd0a267f221f65ac19451d90ee3` | API file metadata succeeded; a HEAD request to the listed HTTPS path returned 503. No absence inference is made. |

The different representations have different sizes and checksums. No byte-level or read-level equivalence between them was tested. All MD5 values above are provider-reported; none was verified against downloaded read contents. The SRA object's multipart ETag was not treated as an MD5 checksum.

## Attainable next step and stopping conditions

At 2026-12-13 02:03 UTC, the workspace had **18,633,756,672 bytes free**. Each complete cohort representation listed above exceeds that available cache space before references, indexes or intermediate files. This rules out caching the whole cohort here at once. It does not rule out a separately designed sequential workflow, streaming approach or larger execution environment.

A bounded next technical step would require its own public freeze before any read inspection:

1. Keep the fixed first-sample choice and select one exact full-quality representation. Pin its byte count and provider checksum; record a local SHA-256 upon acquisition. Do not substitute Lite merely to fit the storage budget.
2. Acquire only that one complete run and check the declared format, sample identity, record count and global read properties against archive metadata. Predefine acceptance criteria and stop on source, integrity or identity failure. No target-gene or age-associated result should decide whether to continue.
3. Before alignment, pin the reference, annotation, software and counting rules, and measure the planned reference/index/intermediate storage budget. No such capacity check or alignment has been completed in this audit.
4. If quantification is later undertaken, call it a **newly declared quantification of the existing cohort** until exact author producer choices are supplied and reproduced. A successful one-run technical test cannot reconstruct cohort-wide DESeq2 size factors or determine whether the authors fitted normalization within liver, across the six new organs, or across all eight organs including reused data.

The source investigation stops here: an exact producer was not found in the checked public surfaces, a restricted archive remains uninspected, and the raw-run linkage and resource sizes are now concrete. More transformations of the existing expression matrix cannot replace the missing producer documentation. The author clarification should identify the exact raw-count input, export operation, logarithm/pseudocount or other transformation, gene aggregation policy, normalization parameters, and the sample set used to fit them. The filenames also justify asking what preprocessing preceded submission and whether the untrimmed inputs and recipe are available.

No outside message was sent, no restricted content was requested, no raw-read pilot was executed, and no new analysis protocol was claimed frozen by this note.

## Review and provenance

AI assistance: ChatGPT, identified by the environment as GPT-6 Astra Pro, inspected primary archive metadata, checked exact identifiers, calculated deterministic metadata totals and drafted the bounded feasibility assessment. The observations are new source evidence; they are not a new biological replication, verified expression scale, human editorial review or original-pipeline reproduction.

The [manifest](../../data/manifests/2026-12-13-gse291420-raw-source-feasibility.json) contains all 45 run records, source URLs, metadata-response hashes, file versions and reported checksums, failed-access details, storage observation, and explicit access boundaries. All previous protocols, reports and numerical artifacts were preserved.

Validation rechecked all 45 sample/experiment/BioSample joins, run uniqueness, every aggregate spot/base/file-size total, the frozen sample-map hash, and the selected object's HEAD Content-Length. All checks passed. The repository's `npm test` also passed all 47 tests; that software check does not resolve the producer gap or validate read contents.
