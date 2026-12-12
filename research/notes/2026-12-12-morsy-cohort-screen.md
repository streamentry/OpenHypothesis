# Morsy cohort: independent liver association candidate

**Date:** 2026-12-12. **Scope:** one additional candidate discovered after the bounded three-study screen. No Cd38, Adgre1 or Csf1r numeric expression values or fitted outcomes were inspected. Source metadata, methods, author code and the matrix's sample-name header were inspected.

## Decision

[GSE291420](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE291420) contains **45 male wild-type C57BL/6J liver samples**, at least five per age, and a reachable processed matrix whose 45 columns map uniquely to GEO. It is a credible candidate for an independent **directional repeat on supplied values**. The normalization description is inconsistent, so measurement remains provisional and the independent raw-count replication gate is unresolved.

The separate [proposed plan](../analyses/OH-0002/replication/plan.md) uses `log2(1 + supplied value)` without renormalization, preserving that uncertainty. It must be reviewed and publicly frozen before numeric expression access. It does not amend OH-0002's original GSE132040 analysis.

## Primary sources and access depth

- Morsy et al., *Deciphering the Transcriptomic Signatures of Aging Across Organs in Mice*, Aging Cell 25(2), e70357, [doi:10.1111/acel.70357](https://doi.org/10.1111/acel.70357), first published 2026-01-08. Full methods were retrieved through [Europe PMC XML](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC12783705/fullTextXML), PMCID PMC12783705.
- [GEO metadata-only export](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE291420&targ=all&form=text&view=brief): 270 records for six new organs, including 45 liver records. This export has zero sample-value table blocks. The paper reuses brain/spleen data from the same mice under GSE168068; these do not add independent animals.
- [Processed liver file](https://ftp.ncbi.nlm.nih.gov/geo/series/GSE291nnn/GSE291420/suppl/GSE291420_Ageing-mouse-liver_Normalized-Counts.txt.gz): HEAD status 200, compressed length 6,336,587 bytes. A range-limited HTTP206 request streamed only the first decompressed line for inspection and storage: 45 sample names, no numeric expression. The gzip reader may buffer compressed bytes beyond that line; no expression body was saved or downloaded in full, and no expression row was parsed.
- The paper's code link has a hyphen before `mouse` and returns 404. The official author's public-repository index identifies the functioning [Morsy-Scifo_et_al_mouse_aging_transcriptome](https://github.com/ehningerd/Morsy-Scifo_et_al_mouse_aging_transcriptome) repository. Its README identifies this paper. Inspected public scripts read already processed DEG tables and do not establish the deposited matrix's normalization/export. No code was executed to obtain expression results.

## Animal counts and sample identities

The paper reports 7–9 mice per age except five at 26 months. GEO title-derived counts agree:

| Age, months | Liver samples | Sex |
| --- | ---: | --- |
| 3 | 7 | Male |
| 5 | 9 | Male |
| 8 | 8 | Male |
| 14 | 9 | Male |
| 20 | 7 | Male |
| 26 | 5 | Male |
| **Total** | **45** | **Male** |

Each liver record has a unique GEO accession, sample title, BioSample, SRA experiment and library description. The paper's N=45 sampling design supports one liver record per animal; uniqueness of sequencing records alone would not establish this. `ET` and `c` components lack a retrieved data dictionary and remain uninterpreted codes.

Five matrix columns have an extra `b`: `Lv_5M_c2254b`, `Lv_5M_c2275b`, `Lv_8M_c1358b`, `Lv_14M_c2634b`, and `Lv_20M_c3580b`. Removing only these explicit suffixes gives unique age/code matches to GEO. They are not extra biological replicates; their suffix meaning is unknown. Exact source and matrix identities are preserved in [samples.csv](../analyses/OH-0002/replication/samples.csv).

## Sampling and confounding

The paper states that collection took two consecutive days and age groups were evenly represented on each day. This argues against complete age/dissection-day confounding. No per-sample collection-day, library-batch, flowcell or lane mapping was verified; one platform label does not establish a single batch.

Mice were housed in groups of two to five age-matched animals per cage, with standardized conditions and unrestricted food/water. Cage membership is unavailable, so mouse-level uncertainty does not account for possible cage dependence. The paper describes humane-endpoint exclusions; surviving old animals are a selected population. These data are cross-sectional and do not establish within-animal aging effects.

The paper presents this as a distinct experiment from GSE132040, with only brain/spleen reuse explicitly identified. Different organs from the same Morsy mouse remain dependent observations.

## Unresolved measurement semantics

The file's `Normalized-Counts` name and the paper's DESeq2 normalization description conflict with GEO's statement that supplementary matrices contain raw gene counts. Public author scripts do not settle the export procedure. Additional documentation differences include CutAdapt in the paper versus Trim Galore in GEO, and a TruSeq kit mention alongside a ligation-mediated library protocol. These are recorded rather than silently harmonized.

The header verifies column availability and identity, not gene coverage, abundance, library quality or normalization. A supplied-value repeat must not impose the original study's raw-count threshold, re-estimate size factors or label its result an independent raw-count confirmation. Biological mechanisms, human relevance and causal effects remain outside its scope.

## Artifacts

The [candidate manifest](../../data/manifests/morsy-cohort-candidate.json) records retrieved-source checksums, counts, header-only access, aliases and measurement limitations. Raw source caches are under ignored `data/raw/morsy-cohort-screen/`; the full matrix is absent.

Separately, [metadata-design.json](../analyses/OH-0002/metadata-design.json) verifies the original OH-0002 age/plate design without expression inputs: n=35, rank=4, residual df=31, scaled condition number 5.46724 and maximum leverage 0.181306. All leave-one-animal-out age/plate designs remain full rank. Marker-model diagnostics require expression covariates and were not computed. The completed original plan/configuration incorporate our earlier cautions about normalization, singular fits, nominal HC3 coverage and noncausal marker adjustment.
