# Review of the OH-0002 count-scale diagnostic

**18 December 2026, Vietnam time · editorial draft · no human approval**

## Scope and evidence

The question is whether one prespecified ideal normalization formula can reproduce a particular deposit. The project owner requested a consequential advance. Codex (GPT-6.3 Astra) specified a falsifiable file-level test, wrote the primary Python implementation, executed the [published plan](https://github.com/streamentry/OpenHypothesis/commit/e62601d5bdb6ce289aa16a90e2141f16371ebd71), then wrote a separate rational-arithmetic checker and the [conditional uniqueness argument](../analyses/OH-0002/count-scale/uniqueness.md). Both roles used the same AI system. No other laboratory or human reviewer contributed to this result.

- **Authors and study.** The [article](https://doi.org/10.1111/acel.70357), its archived NCBI text, [source history](2026-12-12-gse291420-measurement-provenance.md) and [prior comparison](../analyses/OH-0002/measurement-audit/report.md) motivated this test. The article identifies DESeq2 library normalization. The Table S1 caption and data relationship remain separate documentary claims. The public [author repository](https://github.com/ehningerd/Morsy-Scifo_et_al_mouse_aging_transcriptome/tree/2c8fb7af4122ace525f3b4749ebebc0292e3ecd0) still listed the same five downstream notebooks, README and license. No original producer or author confirmation was available for this analysis.
- **Comparator.** Inspected the Bioconductor [manual](https://bioconductor.org/packages/release/bioc/manuals/DESeq2/man/DESeq2.pdf) and the DESeq2 source at [050e50c](https://github.com/thelovelab/DESeq2/tree/050e50cb0ea2bd91fd6882e94d22f3b37e72aa69), specifically `estimateSizeFactorsForMatrix` in R/core.R and `counts.DESeqDataSet` in R/methods.R. The check uses the default ratio path with no external geometric means and no gene-specific normalization factors. A targeted search for reconstruction of integer RNA-seq counts from normalized DESeq2 values informed the method review. No methodological priority or biological novelty claim is made.
- **Measured object.** The [source record](../analyses/OH-0002/replication/matrix-source.json) identifies the public GSE291420 mouse liver deposit. Its cached GEO file from the prior acquisition was rechecked on 18 December local time. All expression entries were processed. The 45 samples were matched to the [existing run inventory](../../data/manifests/2026-12-13-gse291420-raw-source-feasibility.json) using original archive identifiers. No workbook reread, read download or new age model was needed. The research article is identified as CC BY in its NCBI text. The [project licensing scope](../../docs/licensing.md) leaves third-party data under their respective terms. The deposit has no separately established redistribution license here. Only code, aggregate checks, input identities and derived column diagnostics are published.

## Checks and strongest objections

The [primary result](../analyses/OH-0002/count-scale/results.json) and [execution](../analyses/OH-0002/count-scale/execution.json) were recorded with Python 3.12.16. Nine synthetic tests include a held-out value below the chosen unit, regularly spaced values that fail normalization, absent anchors, zero/reference handling, identifier errors and a conditional budget failure. A read-only replay matched the original results.

The separate [exact implementation](../../tools/certify_gse291420_scale.py) uses its own input reader and exact decimal arithmetic, rational order statistics and interval intersections. It reconstructs the candidate without the primary parser, primary factors or a supplied integer matrix. It checks the original results after computing the candidate and the proof conditions. Three synthetic tests exercise even and odd medians, exact error boundaries, and failure outside the uniqueness bounds. The [exact record](../analyses/OH-0002/count-scale/exact-check.json) agrees. All decisions were deterministic and no random seed applied.

The strongest objection is that recovering one matrix that fits a model says little about whether that model was historically used. Conditional uniqueness rules out alternative integer matrices **inside** that model. An explicit counterexample outside it is to multiply an underlying count column and its externally supplied normalization factor by the same positive integer. Those outputs are identical even though the inputs differ. That procedure breaks the assumption that the specified median-ratio estimator alone determines the factors. The archive read budget alone also leaves multiple scales possible in 37 columns.

The full table was already known in earlier work. Only the unit estimation withholds even rows, and the second step uses all rows. The two computational checks share the same source, protocol and authorship. A sample count of 45 and a table with over two million entries do not supply millions of independent tests. The computed values are algebraic diagnostics. This changes the interpretation of the supplied scale while preserving all earlier outcomes and the unverified producer label. The post-outcome proof is explicitly separated from the prior protocol.

## Rubric

| Dimension | Score | Reason |
| --- | ---: | --- |
| Scope | 2 | One file, one model, one declared tolerance. |
| Evidence | 1 | Complete deposit and comparator code, missing producer. |
| Mechanism | 1 | Explicit data-generating operation, unresolved biological mechanism. |
| Rivals | 2 | Alternative scaling, reference population, offsets, fractional assignment and log-processing limits are explicit. |
| Falsifiability | 2 | A single incompatible entry fails a gate. A second admissible matrix would refute uniqueness. |
| Novelty | 1 | Targeted prior work check with no priority claim. |
| Feasibility | 2 | Executed on a pinned public file using the standard library. |
| Statistics | 2 | Deterministic full comparison with an explicit internal prediction split, limits and no biological inference. |
| Reproducibility | 2 | Historical freeze, runtime records, separate arithmetic implementation and candidate fingerprint. |
| Integrity | 2 | Prior access, post-outcome inference, unresolved questions and unchanged biological outcomes are visible. |

**17/20.** This is an AI editorial assessment. The authors' export code or exact input comparison, domain review and outside reproduction are still needed for their respective claims.
