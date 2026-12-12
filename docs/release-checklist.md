# Operational research release checklist

The finite target for **v0.1** is a reusable, auditable research workflow demonstrated on public data. A release can contain null, contradictory or inconclusive results. A successful build, a plausible mechanism, or a favorable AI review does not establish a biological finding.

This document defines acceptance criteria; it does not announce a version tag, published release, DOI, live website, human editorial approval, or completion of the long-term project mission.

## Required evidence for v0.1

| Gate | Evidence required to close it |
| --- | --- |
| Narrow scientific question | A stable OH identifier, bounded estimand, explicit rival explanations, falsification criteria and linked primary-source evidence map. Prior overlap and unverified source access are disclosed. |
| Prospective analysis | A versioned plan frozen before outcome inspection, with sample unit, eligibility, confounding checks, multiplicity, uncertainty and stop rules. Amendments preserve the earlier version and state whether outcomes had been inspected. |
| Executed public-data analysis | At least one actual analysis of the planned estimand with saved outputs and an interpretation within its measurement limits. A metadata feasibility audit is useful but does not alone close this result gate. If eligibility fails, retain the stop decision and identify a feasible new question rather than quietly relaxing the rule. |
| Reproducibility | Source accession/version and terms, acquisition provenance and checksums, execution command, parameters, software/environment versions, analysis code revision and output links. A second run from the documented inputs reproduces reported quantities within any declared tolerance. Synthetic tests are labeled as such. |
| Source and status integrity | Consequential claims link to inspected sources at the recorded access depth. Draft status and the absence of independent replication remain visible. The [review rubric](review-rubric.md) governs any promotion to `reviewed`; AI checks do not supply its required human editorial approval. |
| Reusable package | [Licensing scope](licensing.md), complete license texts, valid [CITATION.cff](../CITATION.cff), contribution instructions, dataset terms and a documented way to run the analysis and report corrections. No third-party inputs are silently relicensed. |
| Engineering checks | The exact release candidate passes root research checks and website checks/build validation. Review the diff for accidental raw data, credentials, missing links and unsupported claims. Record the commit and actual CI result. |
| Versioned distribution | Merge the verified candidate, then attach an actual tag/release to that commit with result and limitation notes. Record its URL. Add citation version/date only when they describe that real release; add a DOI only when one has actually been issued. |

Publication of a draft as part of a software/research package does not promote it to a reviewed scientific publication. The existing human editorial gate applies when claiming `reviewed` status. A tested measurement still does not establish a broader mechanism that the measurement cannot discriminate.

## Verification commands

From the repository root, use the runtime versions documented in the [root README](../README.md), [tool guide](../tools/README.md) and [website guide](../website/README.md):

```sh
npm run check
python3 -m pip install -r requirements-analysis.txt
npm run test:numerical
npm run reproduce:bulk
npm ci --prefix website
npm run check --prefix website
npm test --prefix website
npm run verify:matrix --prefix website
```

The root checks cover the research tools and record metadata. Website matrix verification covers local-preview and public-subpath builds. Reproducing a real research analysis requires its own recorded command and inputs; passing this suite is not a substitute.

Validate `CITATION.cff` against the [official CFF 1.2.0 schema](https://citation-file-format.github.io/1.2.0/schema.json) when citation metadata changes. Record schema validation separately from scientific review.

## Website deployment readiness

Read-only inspection on **12 December 2026** found that the [GitHub repository metadata](https://api.github.com/repos/streamentry/OpenHypothesis) reported `has_pages: false` and `homepage: null`. The repository now includes an opt-in [Pages workflow](../.github/workflows/pages.yml) and [deployment instructions](deployment.md). Adding this workflow does not enable the Pages setting or establish that a live deployment exists.

A minimal hosting path is a GitHub Pages project site. It reuses the repository's existing static build and requires no new application service. With the current owner and repository name, configure the build and verification consistently:

```sh
SITE_URL=https://streamentry.github.io BASE_PATH=/OpenHypothesis/ npm run build --prefix website
SITE_URL=https://streamentry.github.io BASE_PATH=/OpenHypothesis/ npm run verify --prefix website
```

To deploy this path, first enable **GitHub Actions** as the Pages publishing source in repository settings, then manually run the Pages workflow with `deploy=true`. The implemented workflow runs research, numerical and website checks on the intended main revision, uploads only `website/dist`, verifies the configured destination and deploys that artifact. Only the dependent deployment job receives `pages: write` and `id-token: write`. Actions are pinned, credentials are not persisted, and pull requests cannot trigger publishing. The official [GitHub custom Pages workflow documentation](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages) and [Astro Pages guide](https://docs.astro.build/en/guides/deploy/github/) describe the supported integration.

The source records must already exist on `main`, because supporting-document links point there. Use the same `SITE_URL` and `BASE_PATH` for build, verification and preview; the website reads process environment variables directly. A custom domain would require updating these settings and rebuilding, then verifying canonical URLs and source links.

After a deployment, verify the actual HTTPS page, a research record, the subpath assets, RSS, JSON index, sitemap, `robots.txt` and draft `noindex` behavior. Record the successful deployment/run URL and resulting public URL. Until then, describe the site as built and deployment-ready. A versioned GitHub research release can exist before a hosted site; do not advertise an unverified website as live.

## Release validation record

This record is prepared with the candidate and updated after observed distribution. The [prerelease workflow](../.github/workflows/release.yml) adds the exact successful main SHA and CI URL to the actual release notes. Pending entries remain unresolved; a workflow definition is not evidence of publication.

| Item | Evidence |
| --- | --- |
| Candidate commit | The exact tested main commit is recorded automatically in the published prerelease; candidate merge and publication are pending at this edit. |
| Frozen plan and executed result | [OH-0002 report](../research/analyses/OH-0002/report.md): original freeze `d2a07ec`, format amendment/independent repeat `88a4963`, separately exploratory follow-up `f84049c`. Original failure, exploratory inconclusive result and measurement-provisional contrary repeat are all retained. |
| Documented reproduction command and result | `npm run reproduce:bulk` acquires pinned sources without rewriting outputs, then verifies the three executions. The independent [review note](../research/notes/OH-0002-code-review.md) records actual re-extraction and all 176 fit comparisons, not only synthetic tests. |
| Local verification | 47 Node research tests, 20 metadata tests, 37 numerical tests and 5 website tests passed. Astro reported zero errors/warnings/hints; preview and public-subpath builds each verified nine HTML pages plus discovery files. All three actual analyses passed offline verification. Actionlint 1.7.12 passed for all three workflows; figure input/output digests matched. |
| CI run and outcome | Required for the exact main commit by the publisher; actual release/CI evidence will be recorded after the candidate merge. |
| CFF schema validation | The unchanged CFF 1.2.0 file passed the official schema during preparation of [PR #4](https://github.com/streamentry/OpenHypothesis/pull/4). No release date, version or DOI has been invented. Validate again when actual released-version metadata is added. |
| Human editorial review, if any | None recorded. The reasoned AI computational-package assessment is 19/20; unresolved measurement semantics reduce Evidence to 1/2. The human editorial hard gate remains unmet, and both hypotheses remain draft. |
| Tag/release URL | Candidate version `v0.1.0`, experimental prerelease; not yet claimed as published in this record. See [release notes](../release-notes.md) and the [release procedure](releasing.md). |
| Live site/deployment, if any | No verified live deployment. Settings activation and the first successful deployment remain required; the workflow is opt-in. |

## Long-term mission: evidence that must come from outside the build

The [project brief](../README.md) sets a 12–24 month aim: useful hypotheses or literature maps cited or tested by others, tools adopted by researchers, and reasoning that others can audit and improve. Closing v0.1 does not establish those outcomes.

Track actual external reproduction, concrete corrections from domain researchers, documented use of an analysis/tool, and experiments that distinguish a hypothesis from its rivals. Link the observable evidence and preserve negative feedback. Page views, number of records, AI agreement and passing tests cannot substitute for these outcomes. Continued work should prioritize the smallest analysis or feedback request likely to change a research decision; retain a question as unresolved or stop it when available measurements cannot distinguish its central alternatives.
