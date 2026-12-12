# GSE291420 and Table S1: direct equivalence, unresolved caption conflict

**Date:** 2026-12-12. **Status:** executed computational source audit; editorial draft. **Related record:** OH-0002. The same-cohort age-association and separately frozen ratio outcomes were known before this audit's public freeze, as disclosed in the [plan](plan.md). This is a representation audit, not a new independent biological test.

## Result

The complete GEO liver matrix is numerically equivalent to the paper's Table S1 liver sheet by **direct identity** at the frozen tolerance. The proposed `S1 = log2(1 + GEO)` relationship fails. The predeclared decision is **`equivalent_identity_caption_conflict`**.

That decision label records unresolved interpretation. Equality is also compatible with both files already containing logged values; the audit does not establish which documentary description is correct. It rejects only the declared additional `log2(1 + GEO)` relationship between these two files.

All source, worksheet, identifier, shape, and numeric gates passed. Every one of the **51,810 genes × 45 samples = 2,331,450 cells** was compared under both relationships. No gene or sample was dropped, reordered, relabeled, or selected by agreement.

| Frozen relationship | Cells tested | Cells outside tolerance | Maximum absolute error | Maximum error / allowed tolerance | Every cell passes? |
| --- | ---: | ---: | ---: | ---: | --- |
| Primary: `S1 = log2(1 + GEO)` | 2,331,450 | 879,141 | 688,553.2249107626 | 5,767,103,391,057,701 | No |
| Diagnostic: `S1 = GEO` | 2,331,450 | 0 | 3.637978807091713 × 10⁻¹² | 0.00021494360215252987 | Yes |

The fixed cell criterion was `abs(S1 - expected) <= 1e-10 + 1e-12 * abs(expected)`. These are numerical comparison errors, not biological effect estimates or uncertainty intervals. Machine-readable evidence is in [results.json](results.json), [per-column.csv](per-column.csv), and [execution.json](execution.json). The per-column table contains 90 aggregate rows: one per sample and relationship. It contains no raw expression values.

## What this establishes

The two checksum-pinned files represent the same complete liver matrix to the stated tolerance. This is stronger than matching three target genes, matching a subset, observing a high correlation, or noticing a similar distribution. All sample names and gene symbols also agree in the same sequence.

The [primary paper](https://doi.org/10.1111/acel.70357), Table S1 caption, describes DESeq2-normalized abundance after a logarithmic transform. The [PMC article](https://pmc.ncbi.nlm.nih.gov/articles/PMC12783705/) associates Table S1 with `ACEL-25-e70357-s002.xlsx`; the official [BioStudies record](https://www.ebi.ac.uk/biostudies/api/v1/studies/S-EPMC12783705) supplies that file. The earlier [source audit](../../../notes/2026-12-12-gse291420-measurement-provenance.md) records these documentary links and the independent accession/file checks.

The direct match establishes a numerical connection to that author-described supplementary representation. It does **not** verify every part of the caption. The specific hypothesis that Table S1 contains `log2(1 + GEO)` is contradicted by the complete comparison. The caption does not itself specify the logarithm base or pseudocount, and no other transformation was tested. Direct equality alone cannot establish whether both exports have undergone some other processing.

## What remains unresolved

The exact producer of the deposited export, original count matrix, normalization settings, and size factors remain unverified. GEO's raw-count description, the normalized-count filename, and the author's normalized/logarithmic supplement description are not fully reconciled. The existing fractionality check is inconsistent with unchanged unweighted integer read assignments, but it does not identify the operation that produced the values.

The audit therefore does not relabel the old data as independently verified raw counts, reconstruct the original GenomicAlignments/DESeq2 pipeline, or establish the accuracy of the author's upstream documentation. It resolves the **relationship between the two available representations** while retaining the **processing-semantics conflict**. A source export script with exact inputs and parameters, or a documented raw count matrix that reproduces the export, would be stronger evidence.

This uncertainty changes the biological interpretation of downstream transformations. **If the supplied values are already logarithmic**, the earlier repeat's `log2(1 + supplied value)` applies another nonlinear transformation. Likewise, a ratio calculated from already logged values is a ratio of those transformed numbers, not the underlying abundance ratio; it need not cancel multiplicative scaling of the original unlogged abundances. **Direct identity does not establish that the supplied values are logged.** The previous computations remain reproducible and valid for their explicitly declared supplied-value estimands, while an interpretation in terms of underlying abundance remains conditional on the unresolved processing semantics.

No age model, ratio contrast, or normalization was fitted or recalculated here. All earlier numerical analyses, protocols, and execution records remain unchanged. Representation equivalence cannot address cage dependence, unverified sample-level batches, survivor selection, marker regulation, cell abundance, cell-intrinsic induction, or causality.

## Freeze, execution, and reproduction

The [plan](plan.md), [configuration](protocol.json), source note, and manifest were publicly frozen at commit [`3fea35cf7cb3ea3f6ef819b8af4ce4264e6bdbb4`](https://github.com/streamentry/OpenHypothesis/commit/3fea35cf7cb3ea3f6ef819b8af4ce4264e6bdbb4) before numerical comparison. The engine verified historical plan/configuration/sample-map bytes and both source file checksums before numerical access. The configuration and tolerance were not changed after inspecting the result.

The standard-library [implementation](../../../../tools/gse291420_measurement_audit.py) streams the complete matrices and retains only error summaries. Its [synthetic tests](../../../../tools/gse291420_measurement_audit_test.py) cover the two distinct mapping decisions, ambiguous mappings, a single late mismatch, tolerance boundaries, missing/duplicate/extra cells, reordered identifiers, cached formulas, invalid cell types, date formatting, source/freeze mismatch, and protection of prior outputs. Nineteen synthetic tests passed before real execution. These tests check software behavior, not the correctness of author documentation.

The first run completed on 2026-12-12, from 12:59:48 to 13:00:04 UTC, using the exact command and environment in the immutable execution record:

```sh
python tools/gse291420_measurement_audit.py --freeze-commit 3fea35cf7cb3ea3f6ef819b8af4ce4264e6bdbb4
```

The original engine refuses to overwrite recorded artifacts. Its strict replay passed with byte-identical results and per-column summaries, while preserving the execution record. The command uses cached inputs and performs no network requests or writes:

```sh
python tools/gse291420_measurement_audit.py --freeze-commit 3fea35cf7cb3ea3f6ef819b8af4ce4264e6bdbb4 --verify
```

If the ignored source cache is missing, an execution into a separate output directory can use `--download` to acquire and verify the pinned source files. A full clone containing the public freeze commit is required. The archived workbook remains an input cache; no full matrix is redistributed.

The original strict replay includes the recorded Python version in its identity check. A separate [read-only replay tool](../../../../tools/verify_gse291420_measurement_audit.py) removes only that version-equality requirement. It preserves the first engine and outputs, verifies the exact source/engine/freeze identities, and requires exact regenerated verdicts, mismatch counts, and serialized numerical summaries. It reports the actual original and current runtime versions explicitly. Three additional [synthetic tests](../../../../tools/verify_gse291420_measurement_audit_test.py) verify that a changed runtime is permitted while altered sources, code, freeze, or other provenance are rejected.

```sh
python tools/verify_gse291420_measurement_audit.py --freeze-commit 3fea35cf7cb3ea3f6ef819b8af4ce4264e6bdbb4
```

The separate replay passed on the real inputs and confirmed that all three original artifacts remained byte-identical. Both the first execution and this replay used Python 3.12.16 on the same Linux platform; the runtime-version exception was exercised by synthetic tests, not by an actual second Python installation. Exact aggregate-error serialization can still differ across platforms or math libraries. No additional numerical tolerance was introduced. Any such discrepancy must be reported separately; it cannot change the frozen per-cell equivalence rule or overwrite the original execution.

## Review record

AI assistance: ChatGPT, identified in the environment as GPT-6 Astra Pro, retrieved the sources, drafted the protocol, wrote the parser and synthetic tests, and executed the fixed comparison. A same-model coordinating agent inspected the implementation. These roles are not independent biological evidence or human domain review. The record remains an editorial draft; no external reproduction or experimental validation is claimed.

The [separate numerical and documentary review](../../../notes/2026-12-12-OH-0002-measurement-audit-review.md) used openpyxl and lxml without importing the project audit engine for its reconstruction. It matched all 2,331,450 cell comparisons and all 90 per-column summaries exactly, independently retrieved the primary Table S1 caption-to-filename association, and verified that replay preserved 61 protected files. This is an additional implementation and source check within the same AI-assisted session. Its 19/20 editorial rubric score does not replace the missing human-approval gate.

The decisive remaining objection is that an author's supplement can be incorrectly documented. Full numerical identity establishes a traceable connection to the supplement, but it cannot turn that supplement's description into an independently reproduced pipeline.
