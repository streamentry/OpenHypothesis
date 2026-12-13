# Independent aging-liver cohort screen, 13 December 2026

**Result: no cohort passed the strict screen.** Six new accessions were checked using primary repository metadata and paper methods. GSE314817 has a credible raw-count export and 51 independently identified male liver animals across six ages, but its collection design does not separate age from collection cohort. That failure remains recorded even if a separate descriptive analysis proceeds.

The [manifest](../../data/manifests/2026-12-13-independent-cohort-screen.json) contains source URLs and byte hashes, all 51 animal mappings, the complete count-file header, access limits and candidate decisions. No expression row, gene identifier row, Cd38/Adgre1/Csf1r value, or target association was inspected. A later, explicitly authorized header-only request is described below.

## Scope fixed before outcomes

The target was independent mouse whole-liver bulk RNA-seq with a documented raw gene-count export, individual-animal identities, known age/sex, comparable untreated controls, and no known complete age/collection/processing-batch confounding. Priority went to designs compatible with OH-0002's **at least 20 animals and four adult ages**. The broad discovery floor of four young and four old animals did not authorize relaxing those gates. A two-age, smaller-sample, female-only or genetically heterogeneous design would require its own scope and protocol.

The original GSE132040 failures, the provisional GSE291420 measurement interpretation, the [OH-0001 screen](../analyses/OH-0001/cohort-screen.md), the [earlier bulk-cohort screen](2026-12-12-independent-cohort-screen.md), and the [Morsy screen](2026-12-12-morsy-cohort-screen.md) were reviewed first. Previously rejected or unresolved cohorts were not treated as new evidence.

This was a bounded targeted search, not a systematic review. Discovery queries covered multi-age mouse liver RNA-seq, raw counts, four biological replicates, the Williams multiomic study, the Yin multi-organ study and the Shavlakadze atlas. The manifest records representative queries. Ranking uses metadata feasibility, not published target-gene outcomes.

## Candidate decisions

| Rank | New accession | Verified design and file evidence | Strict decision |
| --- | --- | --- | --- |
| 1 | [GSE314817](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE314817) | 51 unique male liver animal IDs; ages 6/12/18/21/24/27 months; declared raw-count TSV; exact header maps every selected library. | **Failed collection-cohort separation.** Strongest source for a separately scoped descriptive check. |
| 2 | [CRA019461](https://ngdc.cncb.ac.cn/gsa/browse/CRA019461), [Yin et al.](https://doi.org/10.1073/pnas.2423142122) | Paper describes 30 mice across five ages and both sexes, with STAR gene counts. Repository availability explicitly covers FASTQ. | **Unresolved.** Actual eligible liver animals and reachable processed raw-count export were not verified. |
| 3 | [GSE225576](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE225576) | 16 male WT liver records: four each at 6/15/24/30 months, treatment “None.” RSEM extraction followed by DESeq2 normalization is documented. | **Fails n≥20.** Deposited liver-file scale is also not established as pre-normalization raw counts. |
| 4 | [GSE310411](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE310411) | 150 deposited liver records across 40 strains; 76 female chow, 72 female high-fat, one male chow and one male high-fat. Files are labeled FPKM and log2. | **Wrong available export/population for this continuation.** No documented raw-count object; strong genotype/diet structure. |
| 5 | [GSE57809](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE57809) | Four 3-month and three 21-month liver records. Per-sample RSEM files include expected_count, TPM and FPKM. | **Fails old-arm floor and multi-age/n gates.** Sex was not in inspected GEO characteristics. |
| 6 | [GSE34378](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE34378) | 18 liver array records: three at each of six ages, 13–130 weeks. Affymetrix GPL14996, CEL files. | **Wrong assay and n<20.** This search lead is not RNA-seq. |

GSE310411's 150 deposited records must not be confused with the Williams article's larger RNA cohort. The deposited processing description explicitly includes length normalization and a subsequent log transform; the word “counts” within an FPKM filename does not establish raw counts. Its 76 female chow records span 157–764 days, but a different population and model would still need genotype/age overlap and batch assessment.

For CRA019461, the primary [methods](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC12280941/fullTextXML) describe randomized age/sex dissection order over four days, which is more favorable than complete age/day separation. They do not establish an accessible, animal-resolved liver count table in this screen. Direct GSA retrieval returned HTTP503; web access also failed. The total number of study mice is not the number of usable adult male liver libraries. No source-table or matrix download was used to fill that gap.

A discovery lead without a new accession was also rejected: [Fonseca Costa et al. 2017](https://doi.org/10.1371/journal.pone.0169615) collected 96 livers across four ages, then pooled 24 animals into **one RNA-seq library per age**. The separate Nanostring experiment measured a limited gene panel. Animal totals therefore do not supply independent RNA-seq replication.

## GSE314817: source identity is stronger than its age identification

The new [Shavlakadze et al. atlas](https://doi.org/10.1126/sciadv.ady8401) is distinct from TMS; the paper separately reanalyzes TMS as an external comparison. Four previously published muscle tissues are identified as reuse in GEO, whereas the present screen selects only liver.

The [GEO metadata-only export](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE314817&targ=all&form=text&view=brief) has 2,432 samples and zero sample-value table blocks. Of 101 liver records, 51 are male. Joining their BioSample accessions to ENA or NCBI BioSample verifies **51 different explicit animal_ID values**, not merely 51 sequencing libraries. GEO and the individual-animal records agree on strain C57BL/6J, male sex, liver and age.

| Age, months | Unique male animals |
| --- | ---: |
| 6 | 8 |
| 12 | 8 |
| 18 | 8 |
| 21 | 7 |
| 24 | 10 |
| 27 | 10 |
| **Total** | **51** |

The fixed [sample map](../analyses/OH-0002/gse314817-descriptive/samples.csv) uses increasing numeric library-ID order, selected from metadata. Its SHA-256 is 1561a3aa875e832042ef94e84f91c0f3dd4727c0b4e66a325b01e496edc8ebfe (3,665 bytes, LF). Fifty animals were verified through ENA XML; one timed-out ENA record, SAMN48892713, was resolved through the official [NCBI BioSample XML API](https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=biosample&id=SAMN48892713&retmode=xml). The manifest preserves the actual source for each row.

All 51 source records identify Jackson Laboratory as provider and give collection_date only as **2022**. The [primary methods](https://www.ncbi.nlm.nih.gov/research/bionlp/RESTful/pmcoa.cgi/BioC_xml/PMC13082319/unicode) say mice arrived at different ages, spent about 12 weeks at the study facility, and were housed four to five per cage on common chow. They also describe collection over several months, with each age group collected on its own day. This statement occurs in the shared mouse/rat methods and is not restricted to rats. Exact mouse day assignments and cage/litter identifiers remain unavailable.

The paper reports common extraction and simultaneous sequencing within tissue. **That does not remove collection-day or animal-source-cohort aliasing.** The precise contribution of handling date, storage interval, birth cohort, prior husbandry and selective survival cannot be estimated from these metadata. Numeric library IDs are not verified batch labels.

No orthogonal per-animal macrophage-count measurement was verified. The article uses an external PanSci reference for computational deconvolution; this is not a measured cell fraction in the same mouse. A marker-adjusted bulk association would retain the existing limits on composition and cell-intrinsic interpretation.

## Raw-count object and authorized header inspection

The listed object is [GSE314817_mouse_raw_counts_wo_muscle.txt.gz](https://ftp.ncbi.nlm.nih.gov/geo/series/GSE314nnn/GSE314817/suppl/GSE314817_mouse_raw_counts_wo_muscle.txt.gz). A HEAD request returned 200, compressed size **80,287,289 bytes**, and Last-Modified **22 December 2025, 22:45:02 GMT**. No ETag was returned. The separate processed-data tarball was not acquired.

GEO describes tab-separated raw counts generated with ArrayStudio11.7.4/mm10. The paper identifies a RefSeq-based internal gene model. Its later edgeR/limma transformations are analysis steps; the [author README](https://zenodo.org/api/records/18190271/files/readme.txt/content) explicitly directs readers to GEO for the raw input. These sources support a **submitter-described pre-normalization count export**. They do not independently establish read-assignment semantics, numerical integrality or nonoverlap among underlying features.

After the strict failure was reported, the coordinating analyst separately authorized inspection of only the first decompressed header line to assess a new descriptive scope. The request was bounded to compressed bytes 0–65,535 and returned HTTP206. Python consumed 6,144 compressed bytes; 355 bytes remained unconsumed in the decompressor at the stop. Decompression was limited to one output byte per step and stopped at the first newline. Compressed read-ahead was not inspected; transport buffering is not measured.

The exact header is 19,465 bytes, ends with LF, and has SHA-256 98067c614b8480ee3c2fef15321ded88fff647ab929b2f365bccaceccecd5595. It contains **GeneName followed by 2,432 unique bare numeric library IDs**. All 2,432 IDs match unique GEO library descriptions; all 51 male liver IDs match once without aliases. The full ordered header fields are retained in the manifest. No gene row was decompressed into an inspected expression record, and no gene value was parsed.

## Duplicate-name handling: a separate pre-outcome methods decision

The author's [preprocess.ipynb](https://zenodo.org/api/records/18190271/files/preprocess.ipynb/content) was inspected as code only. Its second code cell calls the input mouse_cnt.txt raw counts from GSE314817 and immediately applies grouping and summation by GeneName. The notebook bytes have SHA-256 2a681fac658be06a8d86e75d36c272c240924a2c6264499256f5acc56955682c; embedded outputs were not inspected or persisted. No source code was executed.

Initially, a unique-name stop was considered because the public header has no feature IDs. After reviewing the accession-linked reader, the coordinating analyst and a separate AI methods reviewer accepted **summing every source row exactly once by exact GeneName, across all genes**, for the new descriptive scope. The future execution must retain multiplicities and aggregation totals. This choice was made before any expression row or result was viewed.

The code's generic local filename and matching schema do not reconstruct the exact export or establish that repeated names correspond to distinct, nonoverlapping biological features. The accepted rule defines an auditable estimator; it is not independent validation of the producer's quantification. It does not change the strict collection-cohort failure.

## Consequence and reproducibility

The strict search stops with **no eligible replication cohort verified**. GSE314817 can inform a **new descriptive age/collection-cohort comparison**, contingent on its own public protocol and review. Such a comparison must preserve the failure above and avoid treating animal-level uncertainty as independent replication of age across collection cohorts. No new analysis was run as part of this screen.

Metadata caches and the executable metadata-only helper are under ignored data/raw/2026-12-13-independent-cohort/. Run python3 data/raw/2026-12-13-independent-cohort/audit_metadata.py to check the cached GEO-to-BioSample joins, identifiers, ages and uniqueness; the --download-missing flag retrieves only missing metadata. The companion header_only.py reproduces the bounded first-line request without parsing a data row. Both generated helper sources are embedded in the manifest with SHA-256 checksums, so they can be reconstructed if the ignored cache is lost. Upstream files remain local; their URLs, source hashes and the complete derived mapping are committed in the manifest.

This screen is AI-assisted and has no recorded human domain review. It establishes data-access and design limits, not novelty, mechanism, medical relevance, outside adoption or biological confirmation.
