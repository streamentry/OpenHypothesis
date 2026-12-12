# OH-0001: independent-cohort screen (rounds 1–2) and decision packet

Date: 2026-12-12. Status: **draft screen; no eligible cohort verified**. Metadata and paper-methods only. No expression matrix was downloaded and no Cd38 value was viewed for any dataset below.

## Why this screen

The [feasibility audit](feasibility.md) stopped OH-0001 because Tabula Muris Senis (TMS) liver has only two 24-month mouse-ID records per assay. The roadmap's next step is to find an eligible independent cohort, or write a new dated question, without loosening OH-0001's criteria. This file records what was checked so the search is not repeated and so no cohort is picked after seeing its outcome.

## Screening rule (fixed before any outcome access)

A cohort is a candidate only if all of these are verified from the record itself, not inferred:

1. Mouse liver, young adult vs old, public deposited data with an accession (not "on request").
2. At least four independent mice per age arm in one assay, with per-mouse identity in the metadata.
3. A recovered-cell denominator comparable to OH-0001: unsorted or whole non-parenchymal recovery. CD45-sorted data change the estimand (fraction among immune cells) and need a separately dated question.
4. Macrophage/Kupffer annotation possible without using Cd38.
5. Age not fully confounded with processing batch.

"Unresolved" means a rule could not be checked from accessible sources. Unresolved is not eligible.

## Result 0: no rescue inside TMS

Using only the aggregate per-mouse counts already in [metadata-audit.json](metadata-audit.json) (no new data access):

| Assay | Young records (≤3m) | Old records (18–30m) | Why no alternative contrast works |
| --- | --- | --- | --- |
| Droplet | 1m: 2, 3m: 3 (one pooled) | 18m: 1, 21m: 1, 24m: 2, 30m: 3 | Any young arm has <4 clean records; old ages would have to be pooled across 18–30m, which is a new estimand. |
| FACS | 3m: 4 | 18m: 3, 24m: 2 | 3m has 4 records, but two have 0 Kupffer cells and one has 14, so the 20-cell floor fails; 18m+24m pooling is also a new estimand. |

Changing ages, pooling old ages or merging assays would be choosing the contrast after seeing metadata, and still fails the floors. TMS is closed for OH-0001.

## External candidates checked

| # | Source | What was verified | Verdict |
| --- | --- | --- | --- |
| C1 | Liu Y et al., Hepatology 2023/2024, [DOI 10.1097/HEP.0000000000000590](https://doi.org/10.1097/HEP.0000000000000590), [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC10871588) | 3 young (10 wk) and 6 aged (18 mo) livers; CD45 MicroBead-sorted; KCs annotated; data "available from the corresponding author upon reasonable request". | **Ineligible**: no public accession; young arm <4; CD45-sorted denominator. |
| C2 | Yang W et al., Aging Cell 2023, [DOI 10.1111/acel.13968](https://doi.org/10.1111/acel.13968), [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC10577549) | Male, 3 vs 18 mo, 10x non-parenchymal cells, KCs and MDMs annotated; mice per group not stated; data on request. | **Ineligible**: no accession; per-mouse n unverified. |
| C3 | Wang D et al., Hepatol Commun 2023, [DOI 10.1097/HC9.0000000000000021](https://doi.org/10.1097/HC9.0000000000000021), [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC9894352) | 3 young vs 4 aged; cells FACS-selected as CD45⁻ CD11b⁻ CD31⁺ endothelium; GSA PRJCA014447. | **Ineligible**: macrophages excluded by design. |
| C4 | Nikopoulou C et al., Nature Aging 2023, [DOI 10.1038/s43587-023-00513-y](https://doi.org/10.1038/s43587-023-00513-y), [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC10645594/) | Smart-seq3 on sorted hepatocytes, "2 young … and 2 old … male mice"; a Kupffer cluster appeared only in old livers and was removed. | **Ineligible**: 2 vs 2; hepatocyte-sorted. |
| C5 | Lu J et al., Aging Cell 2026, [DOI 10.1111/acel.70482](https://doi.org/10.1111/acel.70482), [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC13096584/) | Male, 2 vs 18 mo; CD45⁺ scRNA-seq and unsorted snRNA-seq, each nominally 3 young vs 4 old; methods exclude samples Y2, O2 and Yn1; authors state young and old were "processed in separate batches"; GEO GSE327302 / GSE327303. | **Ineligible**: young arm <4 before exclusions; age fully confounded with batch. |
| C6 | Sinha S et al., Hepatology 2026;83(5):1143–1157 (epub 2025 Jul 4), [DOI 10.1097/HEP.0000000000001451](https://doi.org/10.1097/HEP.0000000000001451), PMID 40622856, [PMC12645568](https://pmc.ncbi.nlm.nih.gov/articles/PMC12645568/), GEO [GSE280513](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE280513), BioProject PRJNA1179314 | Direct NCBI GEO SOFT metadata audit (2026-12-12): unsorted snRNA-seq (10x Chromium 3' v2, 41,568 nuclei total, mm10, Cell Ranger v7.1.0), **4 samples total**: 2 young (`GSM8599550`, `GSM8599551`; 2-month-old male C57BL6/J) vs 2 aged (`GSM8599552`, `GSM8599553`; 30-month-old male C57BL6/J). Protocol explicitly states "for a total of two replicates for the young and aged conditions". | **Ineligible**: fails Rule 2 (2 vs 2 mice < 4 per arm); single-sex (male only). |
| C7 | Lin Y et al., FASEB J 2024;38(4):e23473, [DOI 10.1096/fj.202302282R](https://doi.org/10.1096/fj.202302282R), PMID 38334462 (evidence map S6) | Direct NCBI PubMed `esummary` + `elink` check (2026-12-12): paywalled (no PMC ID) and no NCBI ELink to GEO/GDS. | **Unresolved**: no verified public GEO accession; full methods not open-access. |

## Round 2 metadata audit detail: GSE280513 (C6)

Direct queries to NCBI GEO SOFT (`acc.cgi?acc=GSE280513&targ=self&form=text&view=full` and `targ=gsm&form=text&view=brief`) and NCBI E-utilities (`esummary` for PMID 40622856) on 2026-12-12 confirmed:

| GSM | Title | Strain | Sex | Age | Tissue | Assay |
| --- | --- | --- | --- | --- | --- | --- |
| `GSM8599550` | Young Replicate 1 (snRNAseq) | C57BL6/J | Male | 2-month-old | Liver | 10x snRNA-seq (nuclear RNA) |
| `GSM8599551` | Young Replicate 2 (snRNAseq) | C57BL6/J | Male | 2-month-old | Liver | 10x snRNA-seq (nuclear RNA) |
| `GSM8599552` | Aged Replicate 1 (snRNAseq) | C57BL6/J | Male | 30-month-old | Liver | 10x snRNA-seq (nuclear RNA) |
| `GSM8599553` | Aged Replicate 2 (snRNAseq) | C57BL6/J | Male | 30-month-old | Liver | 10x snRNA-seq (nuclear RNA) |

No supplementary expression matrices (`*.matrix.mtx.gz` or `GSE280513_RAW.tar`) were downloaded and no `Cd38` expression values were accessed. Because `GSE280513` has only 2 young vs 2 aged mice, it fails OH-0001's minimum 4-mice-per-arm feasibility floor without needing cell-level inspection.

## What this changes

- No verified eligible cohort exists across TMS or the seven external studies checked (6 ineligible, 1 unresolved without public GEO link). OH-0001 stays `draft / analysis infeasible`.
- Most aging-liver single-cell/single-nucleus studies use 2–3 mice per arm, sort cells (CD45⁺, endothelial, hepatocyte) or keep data on request. A per-mouse, unsorted, ≥4-vs-≥4 design is rare in public repositories. That is itself a finding about the field's replication base, not about Cd38.

## Owner Decision Packet: OH-0001 next fork

- **Decision Needed:** With both TMS liver (`GSE132042`) and the strongest unsorted external lead (`GSE280513`) failing the ≥4 independent mice/arm floor, which path should Milestone 1 take next?
  - **(A) Park OH-0001 and open OH-0002 on a verified-feasible public aging dataset:** Keep OH-0001 published as a transparent `draft / analysis infeasible` record, and run a metadata-only screen of public aging cohorts that pass `≥4` independent animals/arm (with known sex and batch) *before* drafting `OH-0002`.
  - **(B) Open a separately dated CD45⁺-sorted liver macrophage estimand:** Define a new estimand (macrophage fraction among recovered CD45⁺ immune cells rather than whole liver), contingent on first verifying a public CD45⁺ aging-liver cohort with ≥4 independent mice per arm and unconfounded batches.
  - **(C) Run a broader systematic GEO/ArrayExpress metadata screen for OH-0001:** Keep searching for an unsorted mouse aging-liver single-cell/single-nucleus cohort with ≥4 vs ≥4 independent mice before parking OH-0001.
- **Evidence & Tradeoffs:**
  - `feasibility.md` proved TMS liver has only 2 old mice per assay; this screen ruled out 6 external studies (including `GSE280513` at 2 vs 2).
  - Option (A) avoids sunk-cost chasing in a sparse 2-vs-2 niche and reaches Milestone 1's first auditable empirical result fastest while preserving OH-0001's strict no-floor-lowering integrity.
  - Option (B) changes the biological denominator and still faces the same small-n / batch-confounding pattern seen in C1 and C5.
  - Option (C) is low-cost metadata-only work, but has a high chance of returning another null screen given current liver scRNA/snRNA cohort sizes.
- **Recommended Default:** **(A)** — park OH-0001 cleanly as an auditable negative-feasibility record and open a metadata-first candidate screen for `OH-0002`.
- **Exact Next Action:** Owner picks `(A)`, `(B)`, or `(C)` (e.g., via PR comment or issue). Until decided, no OH-0001 criteria will be relaxed and no expression matrices will be downloaded.

## Limits

Not an exhaustive systematic review: targeted searches plus direct NCBI GEO SOFT and PubMed E-utilities checks on 2026-12-12. C1–C5 facts come from published PMC full-text methods; C6 (`GSE280513`) and C7 (`PMID 38334462`) were queried directly via NCBI GEO and E-utilities. AI-assisted screen; no human or domain review.
