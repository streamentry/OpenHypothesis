---
{
  "id": "LM-0001",
  "title": "CD38, macrophage composition and aging liver",
  "description": "A primary-source map of CD38 aging research, prior atlas analyses, competing macrophage observations and replication limits.",
  "date": "2026-12-12",
  "updated": "2026-12-12",
  "status": "draft",
  "tags": ["aging", "CD38", "macrophages", "liver", "evidence-map"],
  "sources": [
    "https://doi.org/10.1038/s42255-020-00305-3",
    "https://doi.org/10.1038/s42255-020-00298-z",
    "https://doi.org/10.1038/s41586-020-2496-1",
    "https://doi.org/10.1038/s41467-021-25960-2",
    "https://doi.org/10.3389/fimmu.2024.1357444",
    "https://doi.org/10.1096/fj.202302282R",
    "https://doi.org/10.1038/s42255-020-00328-w"
  ]
}
---

# LM-0001: CD38, macrophage composition and aging liver

Date: 2026-12-12 | Status: draft | Related hypothesis: [OH-0001](../hypotheses/2026-12-12-cd38-macrophage-composition.md)

## Summary

The broad biological mechanism and the distinction between cell accumulation and increased expression have substantial prior work. OH-0001 can contribute an auditable decomposition of an existing atlas, conditional on an eligible design. It cannot claim discovery of the mechanism, independent replication of the same atlas, or measurement of tissue NAD metabolism.

## Search scope

This is a targeted primary-source audit, not a systematic review. On 2026-12-12, searches used each DOI, the Covarrubias correction DOI, and combinations of `CD38`, `composition`, `expression`, `Tabula Muris Senis`, `Kupffer`, and `aging liver`. Inclusion: original studies relevant to CD38, liver macrophage subsets, the proposed dataset or biological replication. Commentary and reviews were excluded from the evidence ledger. Citation chaining and a comprehensive recent-literature search remain incomplete.

## Evidence ledger

Grades follow [the project methodology](../../docs/methodology.md) and apply only to the scoped claims below. They are editorial judgments, not calibrated probabilities.

| ID | Verified primary source and inspected location | Finding relevant to OH-0001 | Grade and boundary |
| --- | --- | --- | --- |
| S1 | Covarrubias AJ et al. (2020), [DOI](https://doi.org/10.1038/s42255-020-00305-3), [PMC author manuscript](https://pmc.ncbi.nlm.nih.gov/articles/PMC7908681/). Liver Results, Fig. 6 legend and data availability. | Fig. 6d–i already uses Tabula Muris Senis liver data. The authors report higher Kupffer-cell Cd38 expression at older ages and an increased Cd38-positive Kupffer-cell fraction. | C for this atlas association; the paper also contains mechanistic experiments. Same-data reanalysis is not independent replication. No dominance decomposition was identified in the inspected passages. |
| S2 | Chini CCS et al. (2020), [DOI](https://doi.org/10.1038/s42255-020-00298-z), [PMC author manuscript](https://pmc.ncbi.nlm.nih.gov/articles/PMC8752031/). First Results section and Fig. 1 legend. | The paper reports greater CD38-positive immune-cell frequencies in aging liver and adipose tissue, and higher CD38 fluorescence per cell. It explicitly considers both cell accumulation and increased expression. | B for the mechanistic context; the age comparisons are observational. Fluorescence, RNA and enzyme activity are distinct measurements. The proposed competing components were already recognized. |
| S3 | Tabula Muris Consortium (2020), [DOI](https://doi.org/10.1038/s41586-020-2496-1), [PubMed](https://pubmed.ncbi.nlm.nih.gov/32669714/), [institutional author manuscript](https://escholarship.org/content/qt7429b0mh/qt7429b0mh.pdf). Abstract, indexed methods/data-availability passages and extended-data captions. | The atlas covers 23 tissues/organs and describes both compositional and expression changes. It provides droplet and FACS data with age-dependent coverage. | C. Atlas-wide cell totals do not establish eligible liver mouse counts. A separate sample-level audit is required before inference. |
| S4 | Squair JW et al. (2021), [DOI](https://doi.org/10.1038/s41467-021-25960-2), [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC8479118/). Results on biological replication and Figs. 3–4 legends. | Benchmarks show that ignoring biological replicate variation can produce false differential-expression findings. Randomly partitioning cells into pseudo-replicates does not restore biological replication. | B for the methodological finding. This supports retaining mouse identity; it does not validate OH-0001's specific bootstrap, sample floor, normalization or decision thresholds. |
| S5 | Noh JY et al. (2024), [DOI](https://doi.org/10.3389/fimmu.2024.1357444), [publisher full text](https://www.frontiersin.org/journals/immunology/articles/10.3389/fimmu.2024.1357444/full). Animal-model methods, liver Results and Fig. 2 legend. | In their male-mouse comparison, liver infiltrating macrophages increased, while the resident Kupffer-cell fraction did not; CD38-positive macrophages increased. | C for the baseline age comparison. Different ages, gating and endpoints prevent a direct contradiction test against S1. This is a substantive qualification to a generic macrophage-abundance hypothesis. |
| S6 | Lin Y et al. (2024), [DOI](https://doi.org/10.1096/fj.202302282R), [PubMed](https://pubmed.ncbi.nlm.nih.gov/38334462/), [publisher abstract](https://faseb.onlinelibrary.wiley.com/doi/abs/10.1096/fj.202302282R). Abstract and data-availability statement only. | The abstract describes aging-associated liver compositional changes, including monocyte-derived macrophages. The accessible data statement points to supplements. | C, provisional. Full methods, sample independence, raw-data accession and suitability for replication were not verified. This is an overlap lead, not a confirmed usable independent dataset. |

## Correction record

Covarrubias et al. have an [author correction, DOI 10.1038/s42255-020-00328-w](https://www.nature.com/articles/s42255-020-00328-w), published online 2020-12-10. The notice fixes Fig. 3e plotted points, missing significance symbols in Fig. 7l, and an omitted discussion citation to the related same-issue study. The indexed publisher notice was read; figure images and underlying values were not independently rechecked. It does not report withdrawal of the mechanism or supply the OH-0001 decomposition. Consult the corrected article when reproducing its figures.

## What the evidence does and does not justify

The defensible question is quantitative and dataset-specific: how do predefined cell-fraction, conditional-expression and covariance terms contribute to a captured-cell RNA difference? None of the inspected sources establishes the exact OH-0001 dominance prediction. The source set motivates an audit; it does not privilege a positive outcome.

Kupffer cells, all macrophages and CD38-positive macrophages are different populations. Selecting cells by Cd38 positivity would make the membership rule depend on the outcome. A fixed annotation mapping must be recorded before expression inspection. Likewise, increased fraction among recovered cells does not imply increased absolute tissue abundance: a change in the denominator or cell recovery can produce the same observation.

The contribution of a cell class is also not the entire tissue signal. RNA capture and normalization, total RNA content, protein abundance, enzyme localization and catalytic activity lie between this analysis and NAD metabolism. A result in this atlas cannot identify these causal links or be generalized to humans.

## Access and review limitations

This audit inspected selected article text and figure legends, not every figure, supplement or raw dataset. Publisher direct opens intermittently failed; accessible PMC author manuscripts, publisher search-index text and an institutional manuscript were used with access depth recorded above. No biological experiment or Cd38 outcome analysis was performed. A separate AI reviewer produced this source check; it is not independent biological validation or human editorial approval.
