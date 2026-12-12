# OH-0001: metadata feasibility result

Date: 2026-12-12. Status: **the proposed liver analysis is infeasible under plan v0.1**. This is an executed metadata audit, not a test of the biological hypothesis. No expression matrix was downloaded or opened, and no Cd38 effect was calculated.

## Decision

Both assays have only **two 24-month liver mouse-ID records**, below the plan's minimum of four independent mice per age arm. Droplet and young FACS samples also fail the per-mouse macrophage count floor. Keep the original stopping rule and stop the primary analysis before examining expression. The hypothesis remains unresolved; this is neither support nor biological falsification.

The critical distinction is between the atlas's total size and the replication available for this tissue, age contrast, assay and cell population. Large cell counts elsewhere cannot repair missing independent observations in the target comparison.

## Sources and version selection

The audit uses the deposited official per-cell metadata from GEO samples [GSM4505404 (droplet)](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSM4505404) and [GSM4505405 (FACS)](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSM4505405), both public and last updated on 2020-04-30 according to their SOFT records. They belong to [GSE149590, Tabula Muris Senis](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE149590), within the broader GSE132042 SuperSeries. The [atlas publication](https://doi.org/10.1038/s41586-020-2496-1) identifies GEO, Figshare and the public data repository.

The original proposal cites [Figshare 8273102 version 2](https://figshare.com/articles/dataset/Processed_files_to_use_with_scanpy_/8273102/2), published in 2019. That landing page directs readers to the [official July 2020 release, Figshare 12654728 version 1](https://figshare.com/articles/dataset/Tabula_Muris_Senis_Data_Objects/12654728/1). This audit explicitly selects the 2020 GEO metadata; it does not assume different releases or annotations are interchangeable. No earlier Figshare matrix was inspected. The manifest records identifiers and publisher checksums for both versions' liver files, which remain undownloaded.

Both versioned Figshare dataset pages display **MIT**. The API returned null license fields on the audit date; that discrepancy is recorded rather than discarded. The [upstream code repository's license](https://github.com/czbiohub-sf/tabula-muris-senis/blob/master/LICENSE) is BSD-3-Clause, a separate licensing statement. No separate license is asserted for the individual GEO metadata files, and raw metadata is not redistributed in this repository. Original audit code and aggregate counts are provided with attribution. URLs, byte counts, SHA-256 checksums and access date are in [the source manifest](../../../data/manifests/oh-0001.json).

## What was counted

The downloaded metadata has 245,389 droplet rows and 110,824 FACS rows, with unique cell barcodes within each assay. The audit retains **all deposited liver rows**, including every mouse-ID record with zero macrophages. It does not claim that these deposited rows include every originally captured cell or every mouse studied upstream.

The exact candidate macrophage label is `Kupffer cell`, selected from the available annotation names without inspecting the target expression. The broader label `myeloid leukocyte` is not a specific macrophage annotation and is not silently added. This is an audit of the available resident-macrophage annotation, not proof of complete coverage of all liver macrophage subtypes. Even a broader label cannot resolve the shortage of 24-month mouse records.

| Assay | Age | Mouse-ID records | Deposited liver cells | Exactly annotated Kupffer cells | Records below 20 Kupffer cells |
| --- | --- | ---: | ---: | ---: | ---: |
| Droplet | 3 months | 3, including one pooled/ambiguous ID | 1,026 | 13 | 3 |
| Droplet | 24 months | 2 | 119 | 18 | 2 |
| FACS | 3 months | 4 | 731 | 47 | 3 |
| FACS | 24 months | 2 | 948 | 108 | 0 |

### Exact target-cohort records

| Assay | Mouse ID | Age | Sex | Liver cells | Kupffer cells |
| --- | --- | --- | --- | ---: | ---: |
| Droplet | `3-F-56` | 3m | Female | 387 | 12 |
| Droplet | `3-F-57` | 3m | Female | 179 | 1 |
| Droplet | `3-M-8/9` | 3m | Male | 460 | 0 |
| Droplet | `24-M-58` | 24m | Male | 76 | 0 |
| Droplet | `24-M-59` | 24m | Male | 43 | 18 |
| FACS | `3_11_M` | 3m | Male | 420 | 33 |
| FACS | `3_56_F` | 3m | Female | 82 | 0 |
| FACS | `3_57_F` | 3m | Female | 79 | 0 |
| FACS | `3_9_M` | 3m | Male | 150 | 14 |
| FACS | `24_58_M` | 24m | Male | 508 | 36 |
| FACS | `24_59_M` | 24m | Male | 440 | 72 |

These are metadata identifiers, not a certification of biological independence. In particular, `3-M-8/9` must not be split into two independent measurements. Assays must not be pooled to increase the apparent number of old mice; the old IDs also share mouse numbers across assays. The minimum sample-count rule already fails without needing to resolve every linkage.

## Other design limitations revealed before outcome access

- **Sex overlap is incomplete.** Both old records are male in each assay. Droplet has two young female records and one pooled/ambiguous male record; FACS has two young records of each sex. Restricting to males does not rescue replication.
- **Recovery and selection differ.** All old droplet liver cells carry `Hepatocytes` as the subtissue label. The pooled young male droplet record is also hepatocyte-labelled, while the young female records have missing subtissue labels. FACS young females have only hepatocyte-labelled cells; the young male and old male records have mixtures of hepatocyte and non-hepatocyte labels. These are sample-preparation/selection labels, not cell-type labels, and cannot establish comparable tissue sampling fractions.
- **Technical batch remains unresolved.** Neither downloaded CSV has an explicit batch column. Assay identity, a barcode or a mouse identifier is not a substitute for a verified technical batch. No age-versus-batch independence is claimed.
- **The result concerns deposited data.** Missing donor-level records or filtering history might further limit inference. Their absence cannot be used to invent additional biological replicates.

The complete count ledger for all available liver ages, including zero-macrophage records and original subtissue labels, is in [metadata-audit.json](metadata-audit.json). Other ages were retained for audit transparency, not substituted into the primary contrast.

## Reproduce

From the repository root, with Python 3.10 or later and no third-party dependencies:

```sh
python tools/tms_metadata.py --download
python -m unittest discover -s tools -p '*_test.py' -v
```

The first command fetches only two pinned gzip metadata files if absent, checks file sizes and SHA-256 hashes, validates cell uniqueness and per-mouse consistency, and writes the deterministic audit JSON. Without `--download`, it uses the verified local cache. A checksum change is an error requiring explicit source review; the tool does not accept an updated file silently. The command exits successfully when an audit completes even if the scientific design is infeasible; callers must read the JSON `status` rather than interpret exit code zero as biological feasibility.

Executed result: `infeasible`, droplet 3 versus 2 mouse-ID records, FACS 4 versus 2. Sixteen offline regression tests passed, covering duplicate barcodes, conflicting mouse metadata, zero retention, exact label matching, ambiguous IDs, missing batch information, sample-floor limits, schema checks, checksum rejection, opt-in downloading and rejection of incomplete, duplicated or misidentified manifest sources. Tests use synthetic metadata and provide software validation only.

A second run using an empty temporary cache downloaded both pinned sources and produced byte-identical audit output. The audit JSON SHA-256 is `2202b31faaa2c0069e89f3efae9bf9a3414e4a7453be6296a730a06012e06d5d`.

## Next research decision

Preserve this audit and plan v0.1. Do not run the originally planned primary Cd38 comparison or loosen the criteria to obtain a result. A later study needs a separately versioned proposal with a dataset whose independent replication, cell capture, annotations and batch information can support its own estimand. Any new tissue, age contrast or inclusion rule must be selected and documented before inspecting its target outcome. Metadata feasibility is the first gate for that proposal.

## Disclosure

AI-assisted source retrieval, code, metadata audit and interpretation on 2026-12-12. Source files were actually downloaded and parsed; no gene-expression values were examined. This is computational data-quality work, not independent domain review, external preregistration, experimental validation or a clinical conclusion.
