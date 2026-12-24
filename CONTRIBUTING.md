# Contributing

OpenHypothesis welcomes corrections, competing explanations, replication attempts and documented negative results.

1. Check existing work and assign a unique OH identifier.
2. Describe the question and why its resolution matters.
3. Use the templates in research/templates. Cite primary sources using DOI or other stable identifiers; document the scope of your search.
4. Separate evidence from inference. Specify what would falsify the claim and what would merely leave it unresolved.
5. For computational work, link a frozen analysis plan, dataset manifest, runnable code, environment and results (including failures).
6. Run npm test; open a focused pull request with limitations and review status.
7. Obtain editorial human review before changing a draft to a reviewed publication. A record with status `reviewed` or `tested` must name that review in an `editorialReview` frontmatter link to a file in this repository; `npm run validate` fails without it. The check confirms a record is linked, not that a person approved it. Never imply independent biological validation unless it exists.

Please disclose material AI assistance, conflicts of interest and data/license restrictions. Report errors through a GitHub issue with the affected claim and a primary source if available. Do not include confidential, identifying or improperly licensed data.

## Licensing contributions

Original software, configuration, code comments and executable examples are licensed under MIT. Original research and documentation prose, including the templates and website prose, are licensed under CC BY 4.0. See [licensing and attribution](docs/licensing.md) and the complete terms in [LICENSE](LICENSE).

By submitting an original contribution for inclusion, you offer it under the corresponding license. You retain your copyright; this does not transfer ownership. Submit only material you have the right to license, preserve existing attribution and notices, and identify copied or adapted third-party material with its source and applicable terms. Dataset access does not itself grant redistribution rights: record dataset terms in the manifest and do not relicense third-party inputs under the project's licenses.

When copying a research template, retain the project/license attribution and add the actual contributors and source provenance for the new record. Do not invent author identities, affiliations, release dates or DOIs. A citation or license notice does not establish editorial review or biological validation.
