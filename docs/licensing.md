# Licensing and attribution

OpenHypothesis adopts MIT for original software and Creative Commons Attribution 4.0 International (CC BY 4.0) for original research and documentation prose. These licenses cover different parts of the project; they do not offer alternative licenses for the same material. An explicit notice on a third-party item takes precedence for that item.

## Scope

| Material | License and boundary |
| --- | --- |
| Original programs, analysis scripts, tests, configuration, website implementation, code comments and executable code examples | [MIT](../LICENSES/MIT.txt), copyright (c) 2026 OpenHypothesis contributors. This includes code examples embedded in otherwise CC-licensed documents. |
| Original research prose, literature maps, hypotheses, analysis reports, notes and research templates | [CC BY 4.0](../LICENSES/CC-BY-4.0.txt), to the extent the contributors hold rights in the material. |
| Original project documentation and prose | CC BY 4.0, including the original project brief in `README.md`, `CONTRIBUTING.md`, `docs/`, documentation in other directories, and prose displayed by the website. Rendering a research record on the website preserves its license. |
| Figures, diagrams and other non-code media created for the project | Use the license explicitly stated with the item. The prose license does not silently relicense unmarked artwork or third-party media. |
| Third-party publications, quotations, figures, datasets, copied metadata and dependencies | Their existing licenses, notices and applicable terms. Inclusion, citation, download or analysis does not make them MIT or CC BY 4.0. |

Code and prose may share one file: the code portions are MIT and the original prose portions are CC BY 4.0. The reference to documentation in the MIT text applies to software material designated MIT here; it does not override the separate CC BY 4.0 designation for project and research prose.

This grant covers only rights the contributors can license. It makes no ownership claim over facts, public-domain material, or material without copyright protection. AI-assistance disclosures describe how work was made; they do not establish rights in third-party inputs or invent human authorship.

## Reusing software and research text

For software, retain the copyright and permission notices required by [MIT](https://opensource.org/license/mit). The complete, unmodified license terms are reproduced in [LICENSES/MIT.txt](../LICENSES/MIT.txt); only the year and copyright-holder placeholders have been filled.

For shared research and documentation prose, follow the [CC BY 4.0 legal code](https://creativecommons.org/licenses/by/4.0/legalcode.en), including attribution, a license notice, and an indication of changes. Preserve supplied creator/attribution information and relevant notices. Attribution must not suggest endorsement. The [Creative Commons attribution guide](https://wiki.creativecommons.org/wiki/Recommended_practices_for_attribution) provides examples; the legal code controls.

A practical attribution identifies the record title, its OH identifier when applicable, the credited contributors, a source URL at the exact commit or release, and CC BY 4.0. State whether and how you changed it. For a record with no individual byline, use **OpenHypothesis contributors**; retain any more specific supplied byline rather than replacing it with the project name. For example, after replacing the placeholders:

> Adapted from “[record title]” ([OH identifier]), OpenHypothesis contributors, [source URL at commit/release]. Licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Changes: [description]. No warranties; see the license.

Scientific citation and license attribution serve different purposes. Cite primary papers and datasets for their underlying findings; cite the OpenHypothesis record for its analysis or interpretation. [CITATION.cff](../CITATION.cff) describes the repository software, so its `license` field is `MIT`. The [CFF 1.2.0 schema](https://citation-file-format.github.io/1.2.0/schema.json) treats an array of licenses as alternatives; listing MIT and CC BY 4.0 there would incorrectly suggest a license choice for the software. No DOI, release date or version is claimed before an actual release exists.

## Third-party data and derived outputs

Dataset-specific provenance and terms belong in the [data records](../data/README.md) and relevant manifests. Public access and a paper's open-access license do not automatically establish a dataset's license. Record the source, accession/version, acquisition date, checksum, terms checked and any unresolved restrictions.

The project licenses do not authorize redistribution of source data, papers, figures or substantial third-party database contents. Retain required notices and follow the source's terms. A derived analysis may contain both original commentary and third-party material; the CC BY 4.0 grant covers the original commentary only, unless an explicit output notice establishes broader rights. These scope rules add no restrictions to rights already granted by a third-party license or to uses that do not require permission.

## License-text provenance

The complete legal texts are preserved in `LICENSES/`. They have not been shortened or supplemented with new conditions.

| File | Source checked on 12 December 2026 | Integrity |
| --- | --- | --- |
| `LICENSES/MIT.txt` | [OSI MIT license](https://opensource.org/license/mit); text downloaded from the [SPDX license-list-data source](https://github.com/spdx/license-list-data/blob/main/text/MIT.txt), with the copyright placeholders filled | Standard MIT grant, notice condition and disclaimer retained. |
| `LICENSES/CC-BY-4.0.txt` | [Official Creative Commons plain text](https://creativecommons.org/licenses/by/4.0/legalcode.txt), downloaded from the [Creative Commons legal-tools source](https://github.com/creativecommons/cc-legal-tools-data/blob/main/docs/licenses/by/4.0/legalcode.txt) | Exact upstream Git blob `da6ab6cc8f333d7e89a99812866df8f24374d47c`; SHA-256 `9ba9550ad48438d0836ddab3da480b3b69ffa0aac7b7878b5a0039e7ab429411`. |

The CC legal text itself is dedicated to the public domain by Creative Commons; that notice is part of the copied text. The licenses provide their stated warranty disclaimers. Neither license nor a citation implies that a hypothesis has been reviewed, independently reproduced, or biologically validated.
