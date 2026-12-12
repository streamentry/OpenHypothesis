# Independent aging-liver cohort screen

**Date:** 2026-12-12. **Scope:** three candidate studies; primary-source metadata and platform annotation only. **Result:** no independent cohort qualified for the proposed Cd38 age-association replication in this screen. This is a bounded feasibility result, not a claim that no suitable cohort exists.

The screening target was normal-aging mouse liver with a usable processed expression matrix, identifiable independent mice, known sex, at least five independent animals in each age group for a two-group comparison, and enough technical metadata to assess age/batch separation. Bulk RNA-seq was preferred. A microarray cohort was checked as a possible independent, cross-platform alternative. OH-0001 and its stopped status were not changed.

No candidate Cd38 expression values, age effects, or fitted outcomes were inspected. No expression matrix was downloaded. GEO web-search results incidentally included generic, truncated array-value previews; these were not used, and neither platform had a verified Cd38 probe in the deposited annotation. The downloaded GEO `view=brief` metadata file contains zero `!sample_table_begin` blocks. Platform annotation tables contain probe identities, not expression outcomes.

## Decisions

| Candidate | Verified metadata | Decision for this analysis |
| --- | --- | --- |
| Nikopoulou et al. 2023, DOI [10.1038/s43587-023-00513-y](https://doi.org/10.1038/s43587-023-00513-y) | New hepatocyte scRNA-seq and spatial data each use two young and two old mice. The paper's bulk RNA-seq source is GSE132040. | New experiments fail the independent-animal threshold; hepatocyte sorting also excludes the macrophage population. The reused bulk cohort cannot supply independent replication of GSE132040. |
| Lin et al. 2024, DOI [10.1096/fj.202302282R](https://doi.org/10.1096/fj.202302282R) | Publisher abstract, data-availability statement and supplementary-file index were accessible. The statement points to supplementary material; no donor-resolved expression matrix or repository accession was verified. | Unresolved access/metadata, not a demonstrated biological failure. Do not infer donor counts, pool structure, sex balance or usable controls from the abstract. |
| AGEMAP liver [GSE9905](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE9905), within GSE9909 | 64 array records correspond to 32 mouse IDs. Approximately six-month versus 24-month cohorts contain nine versus eight mice. Both platforms lack a verified Cd38 identifier in their annotation. | Reject for the current Cd38 analysis. Replication counts alone do not make the target measurable; processing batch remains unresolved and one mouse has conflicting metadata. |

## 1. Nikopoulou et al.: independent experiments are too small

The full article was retrieved as XML from [Europe PMC](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC10645594/fullTextXML). Its data-availability section identifies [GSE132040](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE132040) as its Tabula Muris Senis bulk RNA-seq source. Therefore an analysis of that publication's bulk results would reuse the same underlying cohort considered for OH-0002.

Two official ArrayExpress/BioStudies records establish the independent biological sample counts directly:

- [E-MTAB-12579](https://www.ebi.ac.uk/biostudies/arrayexpress/studies/E-MTAB-12579), [metadata API](https://www.ebi.ac.uk/biostudies/api/v1/studies/E-MTAB-12579): two young male mice aged 3–5 months and two old male mice aged 18–20 months. Viable hepatocytes were sorted after liver perfusion. The record reports 545 retained hepatocytes; these are not 545 independent animals. A processed count file, `YoungOld_Liver_tissue_countmatrix.txt` (25,704,587 bytes), and annotation file (77,364 bytes) are listed. Neither was downloaded because the animal threshold already fails.
- [E-MTAB-12809](https://www.ebi.ac.uk/biostudies/arrayexpress/studies/E-MTAB-12809), [metadata API](https://www.ebi.ac.uk/biostudies/api/v1/studies/E-MTAB-12809): spatial transcriptomics from two young and two old mice, with processed files for young1, young2, old1 and old2. Spots and sections cannot increase the number of independent mice. Expression files were not downloaded.

The paper describes male C57BL/6N mice. The more specific age ranges above come from the deposited scRNA-seq study description; the paper's general animal-methods ranges are 3–4 and 18–22 months. The difference is retained rather than silently harmonized. The [author code repository](https://github.com/ptessarz/aging_liver) was inspected at the file-index level; code availability does not alter the sample-size limitation.

## 2. Lin et al.: public sample independence remains unverified

The [publisher page](https://faseb.onlinelibrary.wiley.com/doi/full/10.1096/fj.202302282R) supplies the abstract, a data-availability statement referring to supplementary material, and an index containing figures S1–S4 and tables S1–S9. This screen did not retrieve donor-level metadata or a count matrix. A targeted title/DOI/accession search did not establish a linked primary repository record.

The stopping reason is insufficient verified information for a reproducible analysis. It is **not** evidence that no raw data exist, that the study pooled animals, or that the authors used too few animals. Reopening this candidate requires an actual matrix plus a cell/library-to-mouse mapping, ages, sexes, intervention labels and processing batches. A published biological result or a differential-expression table cannot substitute for these inputs.

## 3. AGEMAP: apparent replication disappears without a valid target mapping

Primary sources are the [GSE9905 record](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE9905), its [metadata-only SOFT export](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE9905&targ=all&form=text&view=brief), deposited platform annotations [GPL738](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GPL738) and [GPL782](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GPL782), and the [original AGEMAP article](https://doi.org/10.1371/journal.pgen.0030201).

The two complementary 17K array halves assay the same mouse IDs. Deduplicating the `AMC` identifier in sample titles gives these counts; each platform has the same donors:

| Approximate age | Male mice | Female mice | Total independent mouse IDs |
| --- | ---: | ---: | ---: |
| 1 month | 4 | 4 | 8 |
| 6 months | 5 | 4 | 9 |
| 16 months | 3 | 4 | 7 |
| 24 months | 4 | 4 | 8 |

For the adult six-month group, recorded ages range from 174–194 days. Old mice range from 712–743 days. All are annotated C57BL/6, liver and ad-libitum regular feed. The very young group spans 17–44 days and should not be silently substituted for adult controls. The six- versus 24-month comparison clears five mice per age group, but not five per sex per age group.

Mouse identity is imperfectly recorded: GSM250534 and GSM250566 have a title and age characteristic identifying old male AMC76, 714 days, but a description copied from young male AMC185, 43 days. The counts above use the title; that choice is descriptive and does not resolve the inconsistency for an analysis. Submission and update dates are present, but an experimental processing-batch field was not found. Absence of an annotated batch is not proof of absence of batch effects.

Each platform annotation contains 8,448 rows. Exact gene-symbol/alias checks (`Cd38`, `Cd38-rs1`, `I-19`, `ADPRC 1`) and checks of the **ENTREZ_GENE column**, specifically, yield zero matching Cd38 probes. Mouse Cd38 is [NCBI Gene 12494](https://www.ncbi.nlm.nih.gov/gene/12494). GPL782 does contain a **probe ID** `12494`, but its annotation is `Braf`, GenBank `BQ551199`, Entrez Gene `109880`. Treating the probe identifier as an Entrez gene identifier would produce a false Cd38 analysis.

This establishes failure to verify a usable Cd38 probe in the deposited annotation, not proof that every unannotated clone could never be remapped to Cd38. A rescue would require independent sequence-based probe remapping and a new documented decision before viewing target expression. It is not justified to choose a convenient probe or another gene after seeing outcomes.

## Provenance and reproducibility

The companion [manifest](../../data/manifests/independent-cohort-screen.json) records source URLs, retrieved-file sizes and SHA-256 checksums, verified counts, access depth and rejection reasons. Downloaded metadata, platform tables and source-text caches are under ignored `data/raw/independent-cohort-screen/`; upstream data are not redistributed in the repository. The article's open-access license does not automatically establish a license for every separate repository file.

Reproduce the AGEMAP screen by downloading the exact metadata SOFT URL above, splitting at `^SAMPLE =`, extracting the AMC identifier, sex and age from `!Sample_title`, and grouping unique mice rather than arrays. Parse only the `!platform_table_begin` blocks of the two platform exports, identify columns by name, and test `GENE_SYMBOL` and `ENTREZ_GENE` separately from `ID`. No expression download is needed for either check.

**Consequence:** an OH-0002 analysis may be a new, explicitly scoped analysis of an existing bulk cohort, but this screen provides no independent external replication. It supplies no novelty, adoption, human-health or causal claim. A positive within-cohort result would still require independent replication before biological generalization.

## Prospective OH-0002 review

This review was delivered to the coordinating agent while only the proposed design and sample metadata were available to this reviewer, before inspecting target outcomes. The proposal concerned 35 adult male liver samples aged 3–27 months; median-ratio normalization; `log2(1 + normalized count)` outcomes; literal 384-well processing-plate adjustment; and joint inference on an age slope with and without two macrophage-associated expression markers.

The design is defensible for a narrow descriptive conditional association if the following choices are frozen before outcomes:

1. Specify the two primary formulas exactly: outcome on age plus categorical plate, and outcome on age plus categorical plate plus separate log-transformed Adgre1 and Csf1r covariates. Single-marker models should remain predefined sensitivities.
2. Check rank, residual degrees of freedom, leverage and within-plate age overlap. HC3 intervals using a t reference are approximate; two 97.5% intervals supply a nominal Bonferroni 95% joint statement, not an exact finite-sample guarantee.
3. Fix the pseudocount, gene eligibility for median-ratio normalization, zero-library rules, and whether size factors are recomputed after filtering or leaving out a mouse. Apply that rule consistently. Define the full set of sensitivity signs required for support and treat a singular or otherwise unestimable required fit as inconclusive, rather than omitting it.
4. Limit the interpretation. Both markers can change expression with age and share library/compositional effects with Cd38. Conditioning on them cannot identify macrophage fraction, cell-intrinsic induction or causality. A sensitivity for the housing-policy threshold above 18 months describes fragility; it does not causally separate housing from age.

These comments are an AI statistical review of the proposed design, not human editorial review or validation of an eventual result.
