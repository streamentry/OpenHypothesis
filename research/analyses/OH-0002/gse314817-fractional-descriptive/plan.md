# OH-0002: fractional-count format amendment for the GSE314817 descriptive check

Protocol version 1.1 | Research record date: 2026-12-13 | Analysis ID `OH-0002-GSE314817-fractional-descriptive-v1.1` | Editorial draft | Freeze before further expression-row access

## Scope and inherited protocol

This is a **pre-target format amendment after an executed integer-gate failure**. It accepts nonnegative fractional count estimates for the same descriptive question: what are the directions of the age/collection-cohort associations with normalized Cd38 RNA, before and after adjustment for Adgre1 and Csf1r, across the fixed full cohort and six whole-cohort deletions?

Except for the numeric representation and corresponding count-unit wording specified below, inherit the complete [v1 plan](../gse314817-descriptive/plan.md), [v1 protocol](../gse314817-descriptive/protocol.json) and [original sample map](../gse314817-descriptive/samples.csv) at public freeze [`9a854fd62ae933a5846ab63b960d0c0c3d4b9ce2`](https://github.com/streamentry/OpenHypothesis/commit/9a854fd62ae933a5846ab63b960d0c0c3d4b9ce2). This amendment and its [machine-readable protocol](protocol.json) must be published under a new full Git commit SHA before parsing further expression rows. Verify both freezes and the unchanged sample map before execution.

| Inherited file | SHA-256 |
| --- | --- |
| `plan.md` | `9ad2d7093f5dfdedc8385ade762844b7a9a3620c1c10c2bfa69a1a51bfe42d96` |
| `protocol.json` | `08434ce180b303259d410e1b13040c70d719ee4d52b0c4110ef9e1636e53c9d3` |
| `samples.csv` | `1561a3aa875e832042ef94e84f91c0f3dd4727c0b4e66a325b01e496edc8ebfe` |

The original v1 engine, protocol, [results](../gse314817-descriptive/results.json) and [execution record](../gse314817-descriptive/execution.json) remain unchanged. Its integer-format assumption genuinely failed during execution; this amendment neither erases that result nor treats it as evidence of biological absence. Use this separate analysis directory for all new records.

## Prior access and reason for the amendment

Under the original public freeze, the engine validated five complete expression rows, then stopped at source line 7, gene name `Tcea1`, library `1405838`, with token `6530.978`. A separate bounded check confirmed that token: it is finite, positive and fractional, within the original magnitude ceiling. It is not one of the three target genes. No later expression rows, target outcomes, marker correlations, normalizations or model fits were inspected to choose this amendment. No Cd38, Adgre1 or Csf1r outcomes are known for this cohort. Earlier metadata/header access and the project's earlier-cohort outcomes remain disclosed in the inherited plan. This amendment is **pre-target, not pre-data**.

The source clarification used primary documentation and code, without another matrix scan:

- [QIAGEN's OmicSoft FAQ, “Why count data are not integers from OmicSoft quantification?”](https://qiagen.my.salesforce-sites.com/KnowledgeBase/KnowledgeNavigatorPage?categoryName=BioX&id=kA4Sc0000000Pb7KAE) documents unnormalized counts formed by summing probabilistic read assignments from an expectation-maximization algorithm. Fractional gene-level count estimates can therefore precede normalization.
- [QIAGEN's Report Gene/Transcript Counts documentation](https://qiagen.my.salesforce-sites.com/KnowledgeBase/KnowledgeNavigatorPage?categoryName=BioX&id=kA46N0000008OwmSAE) distinguishes count output from normalized abundance and describes optional EM assignment and gene-level sums of transcript counts. This documents software capabilities, not the settings of this export.
- [Shavlakadze et al., Science Advances (2026)](https://doi.org/10.1126/sciadv.ady8401), [methods](https://pmc.ncbi.nlm.nih.gov/articles/PMC13082319/), identify ArrayStudio 11.7.4, mm10 and an in-house RefSeq-based model. They describe summing same-name raw counts before separate edgeR library-size normalization and limma processing. [GEO](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE314817) describes the deposited supplement as tab-separated raw counts.
- The [author code archive](https://doi.org/10.5281/zenodo.18190271), `preprocess.ipynb` code cell 2, identifies the mouse input as raw gene-expression counts from GSE314817, uses the observed `GeneName`/library-ID schema and sums all rows by gene name. Later code performs normalization. Only source code, not embedded notebook outputs, informed this review; the inherited protocol pins the notebook SHA-256.

Together these sources justify treating the matrix as **author-declared, symbol-aggregated supplied count estimates**. They do not prove the exact EM settings, independently reconstruct read assignments, or establish byte identity between the notebook's generic `mouse_cnt.txt` and this GEO object. The fractional token alone does not distinguish read-assignment estimates from other units. Missing unique feature identifiers and upstream export details remain limitations. Current vendor documentation is not a version-specific audit of ArrayStudio 11.7.4.

## Fixed source and amended numeric representation

Use the same [compressed GEO object](https://ftp.ncbi.nlm.nih.gov/geo/series/GSE314nnn/GSE314817/suppl/GSE314817_mouse_raw_counts_wo_muscle.txt.gz), `GSE314817_mouse_raw_counts_wo_muscle.txt.gz`: **80,287,289 bytes**, SHA-256 **`8ce8d807e0bf76afc740a5459e2f473c33ca49bc5e7ea5c2bae6cf3658e0c338`**. Require this exact identity before parsing. Retain the original header/schema, sample identities and checksum gates; keep upstream expression data local.

Replace only the integer requirement with the following rules:

1. Parse every selected source entry as an exact finite nonnegative decimal value, including decimal scientific notation. Do not round to integers or infer the numeric domain from only the target rows. Retain all malformed-input, missing-value, name, row-width and sample-identity stop rules.
2. Sum every source row exactly once by its exact `GeneName`, for every selected library, using exact decimal arithmetic. Calculate source and aggregated library totals exactly, verify equality, and record the inherited multiplicities and row counts. Do not deduplicate numeric rows or selectively aggregate targets.
3. Retain `2^53 - 1` (`9007199254740991`) as the upper magnitude bound for each input value, symbol aggregate and selected-library total. For fractional values this is a magnitude bound, **not a claim of exact binary64 representability**. Reject negative/nonfinite values, out-of-bound values and zero-total libraries.
4. Check conversion of every selected source cell, symbol aggregate and library total to binary64. Exact zeros must remain zero; every positive exact value must convert to a finite positive value. For each positive value `x`, require `abs(exact(binary64(x)) - x) / x <= 1e-12`, evaluating this comparison exactly rather than with a rounded floating-point error estimate. Report the maximum observed relative conversion error separately for source cells, symbol aggregates and library totals. This is a computational tolerance, not a biological threshold. Use the validated binary64 aggregates for the unchanged normalization and model calculations; no integer rounding, silent positive underflow or infinity is permitted. Retain finite-value checks throughout those calculations.
5. The unchanged target-depth rule is now **at least 10 supplied count-estimate units in at least `ceil(n / 2)` included animals**, for each of the three targets in every retained set. Evaluate availability on the exact aggregated decimal estimates before binary64 conversion: for example, `9.99999999999999999` must not become eligible by rounding to 10. Use exact aggregate positivity to determine reference-set membership; the checked positivity-preserving conversion then supplies the unchanged numerical normalizer. The depth rule does not assert ten uniquely assigned reads or molecules. No threshold is lowered or chosen from the target values.

The descriptive estimator contains no discrete-count likelihood requiring integer observations. Fractional assignment uncertainty is not quantified by these point fits; this amendment does not convert them into inferential estimates.

## Unchanged analysis, gates and interpretation

Retain all 51 male C57BL/6J liver animals: ages 6/12/18/21/24/27 months with counts 8/8/8/7/10/10. Use only exact symbols `Cd38`, `Adgre1` and `Csf1r`. Fit the original two equal-animal-weight OLS models with `a = (age_months - 6) / 12`: `logCd38 ~ a` and `logCd38 ~ a + logAdgre1 + logCsf1r`. Omit each whole age cohort once and refit both models: exactly **2 full-cohort plus 12 deletion fit slots**.

For all seven retained-sample sets, independently re-estimate the strictly positive-in-every-retained-sample reference set, requiring at least 1,000 symbols. Use the ordinary median of count/geometric-mean ratios, rescale size factors to geometric mean one, and transform targets as `log2(1 + count / size_factor)`. Retain nonconstant transformed targets, minimum 20 animals, four ages, 10 residual degrees of freedom, full rank, scaled uncentered condition number at most `1e8`, and leverage below `1 - 1e-10`, with the original definitions. Retain all original summaries, fit diagnostics, runtime pins and numerical verification tolerances.

Apply the unchanged ordered classifier: `descriptive_check_infeasible`; `descriptive_sensitivity_family_incomplete`; `uniformly_positive_descriptive_direction`; `uniformly_negative_descriptive_direction`; otherwise `mixed_or_numerically_zero_descriptive_direction`. Complete-family direction requires all 14 age coefficients on the same side of the fixed numerical-zero band `[-1e-10, 1e-10]`. This band is not a biological effect threshold. Preserve every failed fit and stop after the fixed family; add no models, exclusions, transformations or alternative normalizations in response to its results.

The strict cohort screen still fails. Age and collection cohort cannot be separated; cage and earlier supplier history remain unresolved. No animal-level independence claim, confidence intervals, p-values, bootstrap significance, causal-age interpretation or confirmatory status is authorized. Marker transcripts do not identify cell abundance or cell-intrinsic Cd38 change. Source assignment settings remain unverified even if every numerical gate passes.

Record the new public freeze, original freeze, exact source identity, commands, code/runtime hashes, decimal-accounting checks, derived records and actual failures or point estimates. Verification must be read-only with respect to recorded outputs. Report the new outcome alongside the original format failure. Same-model AI review is computational/editorial review, not human approval or independent biological replication. Research status remains **draft**; external use and validation milestones remain open.
