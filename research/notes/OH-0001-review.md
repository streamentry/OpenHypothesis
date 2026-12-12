# OH-0001 targeted source and critique log

Date: 2026-12-12. AI collaborator: ChatGPT; the exact model revision for the original session was not recorded. An earlier draft named a revision without adequate provenance; that label has been removed. Task: bootstrap project; identify tractable first replication/refinement; challenge novelty and proxy validity. No independent reviewer or human scientific review was recorded. The later instruction to merge the repository work does not establish biological validation.

**Historical review:** This note records the initial proposal. See the [subsequent source audit](OH-0001-source-audit.md) and [executed metadata feasibility audit](../analyses/OH-0001/feasibility.md) for current findings.

Search queries included "CD38 macrophages aging NAD senescent cells Covarrubias 2020", "Tabula Muris Senis single cell transcriptomic atlas aging mouse tissue cell type age", "CD38 aging macrophage Tabula Muris Senis pseudobulk composition expression analysis", and "CD38 aging liver macrophages expression composition single cell mouse aging atlas CD38 2024 2025 2026". Targeted web search, not systematic database search.

| Source | Access depth / relevance |
| --- | --- |
| https://doi.org/10.1038/s42255-020-00305-3 | Publisher abstract and accessible PMC excerpt; prior TMS use verified in data availability; check full methods and author correction before release |
| https://doi.org/10.1038/s42255-020-00298-z | Publisher abstract and PubMed record; full figures not audited |
| https://doi.org/10.1038/s41586-020-2496-1 | Publisher abstract and data availability; metadata and license still to be audited |
| https://doi.org/10.1038/s41467-021-25960-2 | Publisher abstract and accessible methodological results; supports replicate-aware inference |
| https://pmc.ncbi.nlm.nih.gov/articles/PMC11361940/ | Accessible excerpt reports age-associated liver macrophage infiltration and CD38-positive changes; reinforces prior overlap |
| https://doi.org/10.1096/fj.202302282R | Abstract reports aging liver inflammatory cell composition changes; additional overlap/replication candidate |

## Adversarial assessment

The strongest objection is that the parent mechanism is known and prior work used the same atlas. Accordingly the proposal is explicitly replication/refinement; no novelty claim. Another critical objection is that cell capture and assay selection can generate compositional artifacts; the estimand is restricted to recovered cells and requires assay and recovery sensitivity checks. RNA is not activity. The abundance term is algebraic, not a causal intervention. Covariance is retained rather than silently assigned to either mechanism. Low animal counts or confounded sex/batch can make the hypothesis untestable.

## Provisional editorial self-assessment

Scope 2; evidence 1 (full methods not audited); mechanism 1 (proxy only); rivals 2; falsifiability 2; novelty 1 (targeted search); feasibility 1 (metadata unverified); statistics 1 (interval implementation pending); reproducibility 1 (no dataset extraction); integrity 2. Total 14/20. This is a single AI self-assessment, not independent review. Human approval absent and source checks incomplete: remains draft. No outcome data seen.
