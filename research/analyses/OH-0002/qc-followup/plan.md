# OH-0002: explicitly exploratory follow-up after the QC failure

- **Date:** 2026-12-12
- **Status:** post-QC exploratory specification; publish this plan/configuration before fitting its coefficients.
- **Parent record:** [original frozen analysis](../plan.md), [format amendment](../format-amendment-v1.1.md), [original result](../results.json).
- **Configuration:** [protocol.json](protocol.json).
- **Evidence role:** exploratory; no confirmatory inference, no replacement of the original outcome and no independent replication.

## Why this separate analysis exists

The original 35-animal analysis is **analysis_infeasible** and remains so. Its median-ratio normalization requires at least 1,000 genes positive in every retained specimen. The observed count table supplies only 10 such reference rows, with one retained 18-month library containing 22 mouse gene-assigned counts. The frozen original stopping rule prevents fitting its primary models or running its sensitivity family. The original outputs and execution record are preserved unchanged.

This follow-up asks what the same narrowly specified models show in the source libraries meeting the **already prespecified S5 threshold of at least 4,000,000 gene-assigned counts**. This is a new, explicitly exploratory primary subset after seeing QC, not an authorized continuation of the original primary analysis. A positive result here cannot convert the original failure into confirmation. The result may instead motivate a separately planned study with adequate technical quality and animal replication.

## Information already seen

Before this follow-up was specified, the original run had read the raw Cd38, Adgre1 and Csf1r counts for all 35 animals and produced their distributions, mouse gene-assigned library totals and the normalization failure. No OH-0002 regression coefficients, confidence intervals or sensitivity-model outputs had been computed, because the primary gate stopped fitting. The project's workflow had also communicated a **provisional contrary result from its separate independent-cohort analysis**. This follow-up is therefore not blinded to all external outcome information, even though its own coefficients have not been inspected.

The threshold is inherited from the original protocol rather than chosen to obtain a favorable coefficient. Nevertheless, deciding to use that threshold as a new primary subset after the original failure is a post-QC analytical decision. Preserve that distinction in every result summary and comparison table.

## Fixed source subset

Use the same count-file checksum, GENCODE M19 annotation, exact symbol mapping and metadata as the amended parent analysis. Select the same original adult male liver cohort, then retain only source libraries whose total across recognized mouse gene-symbol rows is at least 4,000,000. The threshold is **gene-assigned counts**, not the source authors' uniquely mapped reads.

The observed threshold fixes **33 source specimens** in original metadata order; [fixed-samples.csv](fixed-samples.csv) records them before fitting. Exactly two records are excluded:

| Source specimen | Sample name | Age, months | Mouse gene-assigned counts |
| --- | --- | ---: | ---: |
| Liver_44 | F3_384Bulk_Plate1_S123 | 18 | 22 |
| Liver_5 | P18_384Bulk_Plate1_S378 | 9 | 1,130,282 |

The retained counts are four animals at 3, 6, 12, 15, 21 and 27 months, and three at 9, 18 and 24 months. This selection is fixed. Missing samples, changed source checksums, unexpected retained IDs or any further proposed exclusion stop this follow-up. No target count, model residual, sign or significance can remove an additional specimen.

## Unchanged numerical specification

All numerical choices in the [parent v1.1 configuration](../protocol-v1.1.json) remain unchanged except the explicitly declared source subset and the resulting number of leave-one-animal-out fits:

- Re-estimate median-ratio factors using every mouse gene-symbol row positive in every retained sample; require at least 1,000 reference rows, rescale factors to geometric mean one, and transform each fixed transcript as `log2(1 + count / factor)`.
- Require at least 10 raw counts for every fixed gene in at least half of the relevant samples, rounded up; the rule applies to all three genes in every sensitivity subset.
- Fit the age-plus-plate and age-plus-plate-plus-Adgre1/Csf1r models with the original centered/scaled age, OLS/SVD, HC3 covariance, 97.5% Student-t intervals and all original sample/rank/age/condition/leverage/degrees-of-freedom gates.
- Run the same S1–S7 family with the same transformations, cutoff ages, marker sets and housing indicator. Re-estimate normalization for every subset and leave-one-animal-out fit. There are **78 sensitivity fits**: 12 for S1–S6 and 66 leave-one-animal-out fits. S5 selects the same 33 already high-depth libraries here; keep this redundant diagnostic transparently instead of replacing it with another cutoff.
- Apply the same ordered computational classification: infeasible, contradiction of the narrow positive prediction, conditional support under the full sign/estimability rule, or inconclusive. Every classification is qualified as **post-QC exploratory**. The word support never implies primary confirmation, independent replication or causal identification.

Retain the same housing/diet, untracked litter/cage, incomplete batch, cell-composition, RNA/protein and generalizability limitations. Do not interpret coefficient attenuation as mediation or change the markers, age range, threshold or scientific question after inspecting the follow-up result.

## Preservation and reproduction

Use the separate `tools/bulk_qc_followup.py` runner. It checks the original public freeze and format-amendment commits, then this follow-up's public freeze commit before expression fitting. It verifies the original result and execution hashes pinned in this configuration, ensuring that the original failure was not overwritten. Outputs go only in this `qc-followup` directory and include separate provenance, derived samples, all model coefficients and uncertainty, and the classification.

Publish this plan, its full configuration and fixed specimen list before running the follow-up. Record the new commit in execution provenance. Deterministic verification must check numerical outputs, original source identities, the original failure, execution provenance and output hashes. Report this follow-up alongside the original infeasibility and the independently analyzed cohort; disagreement remains visible.
