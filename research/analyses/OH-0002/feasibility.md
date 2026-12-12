# OH-0002: metadata-only feasibility audit

- **Date:** 2026-12-12
- **Dataset:** GEO GSE132040, Tabula Muris Senis bulk RNA sequencing
- **Scope:** sample identities, age, sex, possible technical covariates and public study methods; no expression matrix, Cd38 values or target outcomes were opened for this audit.
- **Decision:** the public metadata supports a conditional, distinct bulk-liver age-association analysis. It does not repair OH-0001's failed single-cell eligibility gate or identify a cell-composition mechanism.

## Observed metadata

The exact metadata download contains 947 records, comprising 933 records assigned to 17 tissues and 14 records whose source labels are `NA1`–`NA14`. The latter lack usable age/sex information; their biological or control identity is not inferred. Liver contributes 55 source records. Sample name, full source name, SRA run and BioSample accession are each unique across all 947 records. These counts are reproduced by [the audit script](../../../tools/bulk_metadata.py) and recorded in [metadata-audit.json](metadata-audit.json). The compressed input is 17,294 bytes with SHA256 `d2cb023abc8399401e227da38d040a15ab4395cee10dca36a812fa59399b4430`. Source URLs, methods snapshots and hashes are in [the candidate manifest](../../../data/manifests/oh-0002-candidate.json).

| Age, months | Male liver source records | Female liver source records |
| --- | ---: | ---: |
| 1 | 4 | 2 |
| 3 | 4 | 2 |
| 6 | 4 | 2 |
| 9 | 4 | 2 |
| 12 | 4 | 2 |
| 15 | 4 | 2 |
| 18 | 4 | 2 |
| 21 | 4 | 2 |
| 24 | 3 | 0 |
| 27 | 4 | 0 |

An adult male cohort spanning 3–27 months has **35 source records before expression QC**. Their exact join keys and metadata are in [candidate-samples.csv](candidate-samples.csv). A separate young 3–6 versus old 24–27 month comparison would have eight versus seven male records; this is a feasibility count, not an additional prespecified test. Sex cannot be adjusted to recover a female late-life contrast because no female records occur at 24 or 27 months. One-month samples include development and are excluded from the adult candidate cohort.

## Biological unit and specimen identity

The [original primary paper](https://doi.org/10.1038/s41586-020-2499-y), available as [PMC7757734](https://pmc.ncbi.nlm.nih.gov/articles/PMC7757734/), describes four male mice per age and two female mice per included age, with all 17 organs isolated from each animal. Figure 1 identifies organ observations as independent samples; Extended Data Figure 4 explicitly describes independent male and female animals for liver and other organs. Together with distinct within-liver source names, SRA runs and BioSample accessions, this supports treating one liver source record as one animal-derived specimen. The 55 deposited liver records differ from the intended 56; the missing 24-month male is not imputed.

The metadata does **not** provide a global animal ID, litter ID or technical-replicate map. Distinct sequencing IDs alone are not proof of biological independence, so the inference rests on the primary study design as well as the identity audit. No duplicated identifiers were found, and technical replication is not represented as repeated source names. Unrecorded dependence or specimen duplication cannot be independently ruled out from this table.

**Numeric source-name suffixes must not be used to pair organs.** For example, `Brain_47` is an 18-month male record while `Liver_47` is an 18-month female record. The script detects conflicts for numeric suffixes across organs, retains full source names and never promotes the suffix to an animal identifier. This analysis is restricted to liver.

## Technical covariates and recovery limits

Sample names contain `384Bulk_Plate1`, `384Bulk_Plate2` or `384Bulk_Plate3`. The adult male liver cohort includes all three labels, and several ages occur on multiple labels. These are observed **sample-name plate labels**, not a verified complete batch definition. The [published protocol](https://doi.org/10.17504/protocols.io.2uvgew6) describes 96-well cDNA synthesis, reformatting into 384-well plates, library preparation in those plates and pooling by library plate. This supports a technical interpretation of the labels, but an explicit mapping from sample names to original preparation batches was not found. Adjustment can use the literal labels while preserving the possibility of residual batch confounding. Absence of a dedicated batch column does not imply a single batch. The complete age/sex/label cross-tabulation is retained in the audit JSON.

The original methods report randomization of dissection order and cDNA-plate preparation, no blinding and no prior sample-size calculation. Littermates were not tracked. The following recovery and housing variables remain material:

- Mice older than 18 months were housed at the VA facility starting at 18 months; younger animals were housed there for less than two weeks before collection. The supplier and VA used different diets. Later age therefore covaries with housing duration and diet exposure, and this observational dataset cannot separate those effects.
- Organs were collected over several days and a broad daytime interval. Exact dissection day/time is not provided for each metadata record.
- RNA extraction yield, tissue weight, RNA integrity, per-sample mapped-read totals and original 96-well preparation identifiers are not present in the supplied table.
- Whole-tissue sampling avoids treating captured cells as independent animals, but it remains sensitive to tissue composition, sampling, RNA yield and per-cell transcription. A two-marker covariation adjustment would not measure macrophage abundance or establish cell-specific causation.

## Count format and QC handoff

[GEO's sample-processing metadata](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSM3835182) describes a comma-separated count table across all organs and ages, generated with HTSeq 0.6.1p1 (`stranded=false`, `intersection-nonempty`) after STAR alignment. The exact compressed count-file URL is preserved in the candidate manifest. This audit did not download its contents, inspect row/column orientation, verify gene identifiers or compute expression QC. Those steps belong to the separately frozen execution plan.

The GEO record states GRCm38/mm10plus; the [protocol PDF](https://www.protocols.io/view/smartseq2-for-htp-generation-of-bulk-rna-libraries-2uvgew6.pdf) instead states GRCm39.p6 with Gencode M19. That discrepancy is retained, not silently harmonized. Gene identifiers need to be verified against the delivered count table; mapping should not assume that either contradictory genome statement is decisive.

The original paper excludes samples with fewer than four million **uniquely mapped reads** and reports 50 liver observations in a figure, whereas the deposited metadata contains 55. A sum of **gene-assigned counts** is a different quantity and cannot reproduce the original filter by relabeling it. Metadata provides no mapping/QC column to recover the exact excluded liver list. Any own count-depth sensitivity must be fixed before target outcomes are opened and labeled as a new threshold. The primary cohort must not silently change based on target expression.

## Access, reproducibility and interpretation

The [GEO download policy](https://www.ncbi.nlm.nih.gov/geo/info/download.html) permits public bulk downloads. The [GEO disclaimer](https://www.ncbi.nlm.nih.gov/geo/info/disclaimer.html) imposes no NCBI restriction on data use or distribution while recognizing possible submitter intellectual-property claims. No separate per-file license is asserted here, and the companion single-cell Figshare license is not transferred to this dataset. Raw metadata and article snapshots are kept in ignored `data/raw/OH-0002`; the repository contains provenance, original audit code, derived summaries and minimal cohort join identifiers.

From the repository root:

```sh
python3 tools/bulk_metadata.py --download
python3 -m unittest discover -s tools -p '*_test.py'
```

`--download` fetches only the pinned metadata CSV when absent. Exact bytes and SHA256 are checked before parsing, including when a cached file is reused. Missing columns, malformed ages, invalid sex fields and duplicated sample/source/SRA/BioSample identifiers stop the audit. Candidate eligibility is outcome-free. The audit's positive feasibility conclusion means sufficient specimen records exist for a bounded exploratory association study; it is neither evidence for the biological hypothesis nor an assurance of causal identification, replication success or human relevance.
