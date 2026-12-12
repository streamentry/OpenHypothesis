# Data provenance

Do not commit large raw datasets or data without redistribution permission. Document dataset accession, version, URL, access date, license/terms, file checksums, organism, assay, sample metadata, preprocessing, exclusions and derived-data lineage. Prefer retrieval scripts and small permitted derived summaries. Never publish identifiable or restricted human data.

## OH-0001: metadata audit, expression analysis stopped

- [Tabula Muris Senis GSE132042](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE132042)
- [Processed-data release](https://doi.org/10.6084/m9.figshare.8273102.v2)
- [Primary publication](https://doi.org/10.1038/s41586-020-2496-1)

Status: official per-assay GEO metadata downloaded and audited; expression matrices not accessed. The proposed liver 3-month versus 24-month comparison fails the prespecified sample/cell criteria. See [feasibility report](../research/analyses/OH-0001/feasibility.md) and [source manifest](manifests/oh-0001.json) for exact files, checksums, source versions and licensing boundaries. Derived metadata summaries are distinguished from the raw source files. No biological expression result was generated.

## OH-0002: executed bulk studies with separate evidence roles

The [combined report](../research/analyses/OH-0002/report.md) interprets the three executions without replacing failed analyses or pooling incompatible measurements.

| Source / use | Fixed samples and result | Provenance |
| --- | --- | --- |
| [GSE132040](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE132040), original analysis | 35 adult male liver records; **infeasible** because the normalization reference-gene requirement failed | [Metadata/source manifest](manifests/oh-0002-candidate.json), [count checksum](../research/analyses/OH-0002/counts-source.json), [amended format configuration](../research/analyses/OH-0002/protocol-v1.1.json) |
| Same GSE132040 data, post-QC follow-up | 33 records meeting the previously specified four-million gene-assigned-count threshold; **inconclusive**, explicitly exploratory | [Separate plan](../research/analyses/OH-0002/qc-followup/plan.md), [fixed sample map](../research/analyses/OH-0002/qc-followup/fixed-samples.csv), [execution](../research/analyses/OH-0002/qc-followup/execution.json) |
| [GSE291420](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE291420), separate cohort | 45 male liver samples; **contradiction of the narrow positive prediction on supplied values** | [Candidate screen manifest](manifests/morsy-cohort-candidate.json), [executed matrix checksum](../research/analyses/OH-0002/replication/matrix-source.json), [fixed sample map](../research/analyses/OH-0002/replication/samples.csv) |

GSE132040's supplied count table uses gene symbols. The versioned [format amendment](../research/analyses/OH-0002/format-amendment-v1.1.md) pins GENCODE M19 annotation and distinguishes mouse gene rows from summary/spike-in rows. The original 35-sample failure remains intact. The post-QC subset uses the same source matrix and is neither an independent dataset nor a replacement primary outcome. Gene-assigned counts are not interchangeable with uniquely mapped read counts.

GSE291420's filename describes normalized counts while GEO text describes raw counts; the exact export/normalization remains unresolved. Its analysis uses supplied nonnegative values without renormalizing. Source-name aliases were fixed before numeric expression access. The original cohort-screen manifests describe the pre-outcome screening stage; the separate executed source and result files record subsequent authorized acquisition. Do not interpret the candidate manifest's historical access fields as the current execution status.

## Acquisition, caches and derived outputs

```sh
python3 -m pip install -r requirements-analysis.txt
npm run reproduce:bulk
```

This acquires missing checksum-pinned inputs and verifies all three OH-0002 records without overwriting their execution files. It requires full Git history containing all three public freeze commits; see the [tool guide](../tools/README.md). Cached verification is `npm run verify:bulk` and requires no network access.

Raw metadata, counts and the annotation cache stay under ignored `data/raw/OH-0002/`; the independent matrix stays under `data/raw/OH-0002-replication/`. OH-0001 retains its separate `data/raw/OH-0001/` cache. Large source matrices are not redistributed. Small sample-derived tables, all model/sensitivity outputs, execution records and figure provenance live beside each analysis under `research/analyses/OH-0002/`.

Preserve source byte counts, SHA-256 checksums, original identifiers and declared transformations. A changed source is a provenance failure, not permission to replace the pinned input silently. Source publications, datasets and annotation files retain their own terms; the repository's software/prose licenses do not automatically relicense them. See [licensing scope](../docs/licensing.md).
