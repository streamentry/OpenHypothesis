# OH-0002 format amendment v1.1

- **Date:** 2026-12-12
- **Original frozen protocol:** [plan.md](plan.md) and [protocol.json](protocol.json), public commit [`d2a07ec2faa20723569a8ae203528f542f7f07ee`](https://github.com/streamentry/OpenHypothesis/commit/d2a07ec2faa20723569a8ae203528f542f7f07ee).
- **Amended configuration:** [protocol-v1.1.json](protocol-v1.1.json).
- **Stage:** after the first count-file download and identifier-only format inspection, before inspection or numeric parsing of any target expression values, correlations, fitted coefficients or target-dependent quality measures.
- **Scope:** sample-header decoding and gene-identifier representation only. All cohort, normalization, model, count-depth, sensitivity, uncertainty and decision rules remain unchanged.

## Why the original execution stopped

The first v1 execution downloaded and hashed the source, then failed the exact sample-name join before reading any numeric count rows. The delivered column names append the literal suffix `.gencode.vM19`, which is absent from the sample metadata. A subsequent identifier-only check showed gene symbols in the first column rather than the Ensembl identifiers expected in v1. The initial `analysis_infeasible` result and execution provenance are preserved in [format-check-v1](format-check-v1/results.json); the original frozen plan and configuration remain unchanged. The exact first-executed engine is also preserved there as `engine.py.txt`, matching its execution checksum.

## Outcome-blind identity evidence

[The reproducible format audit](../../../tools/bulk_format.py) reads the header and the first field of each count-file row, without converting or summarizing numeric expression fields. It compares them with the pinned metadata and the official [GENCODE mouse M19 annotation](https://www.gencodegenes.org/mouse/release_M19.html). That release identifies its assembly as GRCm38.p6, consistent with the GEO genome statement. The full audit is in [format-metadata-audit.json](format-metadata-audit.json).

The count source has 40,106,215 compressed bytes and SHA256 `f42e5df6722093f85bd3bd6c2d09823a24a2cbd94894452edffb55f2e159fc65`. All **947** sample headers end with exactly `.gencode.vM19`; removing that suffix produces a one-to-one exact match to all **947** original metadata sample names. No duplicate or unexplained sample identifier remains.

The official annotation was downloaded from:

`https://ftp.ebi.ac.uk/pub/databases/gencode/Gencode_mouse/release_M19/gencode.vM19.annotation.gtf.gz`

It has **26,367,716 bytes**, SHA256 `020b4ea45ab1d1e68c91012ac01a16e12ed9ebfa77a23b8ccbcb7863ad4d46a1`, 54,446 stable gene IDs and 54,352 distinct `gene_name` labels. All 54,352 biological count-row labels occur in that annotation. The remaining five count rows are the previously excluded HTSeq summary rows. There are no ERCC rows, unknown row labels or duplicate row labels in this exact file.

The three prespecified targets each have an exact one-to-one mapping in the annotation and appear exactly once in the matrix identifier column:

| Fixed symbol | Fixed Ensembl stable ID | Annotation names for that ID | IDs for that symbol | Matrix rows |
| --- | --- | ---: | ---: | ---: |
| Cd38 | ENSMUSG00000029084 | 1 | 1 | 1 |
| Adgre1 | ENSMUSG00000004730 | 1 | 1 | 1 |
| Csf1r | ENSMUSG00000024621 | 1 | 1 | 1 |

Across the entire annotation, 93 recognized symbols correspond to more than one stable gene ID. None is a target. Keep every source row once for the supplied count table's library totals and normalization; do not expand, duplicate, split or discard a row because its non-target symbol maps to multiple annotation IDs. The audit lists all such symbols. The observed representation is therefore described precisely as mouse **gene-symbol rows**, not as a guaranteed one-row-per-Ensembl-gene matrix.

## Amended parser rules

1. Require every sample column to end with the exact literal `.gencode.vM19`; remove that suffix once. Require a unique, complete bijection to all 947 metadata samples, then select the same 35 adult male liver records in original metadata order. A missing, repeated or unexpected sample still stops execution.
2. Validate the official annotation's pinned bytes and SHA256. Interpret biological row identifiers as exact GENCODE M19 `gene_name` values. Require each fixed symbol and Ensembl ID to map one-to-one in both directions. No synonym search, case folding, nearest match or target substitution is allowed.
3. Keep all recognized mouse symbol rows exactly once. The existing HTSeq and exact ERCC identifier exclusions remain available and are reported; other unknown labels or duplicated source-row identifiers still stop execution. Mouse gene-assigned library totals and normalization use the recognized source symbol rows without creating additional observations.
4. Apply every original numerical rule unchanged. The original three genes, 35 specimens, pseudocount, size-factor method, gates, two primary models, 82 sensitivity fits and ordered outcome classification are identical to v1.

This amendment and its complete configuration must be published to public Git history **before** the numeric expression pass. Record both the original freeze commit and the amendment commit in execution provenance. Retain the original failure; describe the final run as a transparently amended reanalysis rather than claiming that v1 parsed the delivered table successfully.
