# Operational research release checklist

The finite target for **v0.1** is a reusable, auditable research workflow demonstrated on public data. A release can contain null, contradictory or inconclusive results. A successful build, a plausible mechanism, or a favorable AI review does not establish a biological finding.

This document defines acceptance criteria and records the verified v0.1.0, v0.2.0 and v0.3.0 experimental prereleases below. The public website was separately deployed and checked. No DOI, human editorial approval or completion of the long-term project mission is claimed.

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
| Versioned distribution | Merge the verified candidate, then attach an actual tag/release to that commit with result and limitation notes. Record its URL. Align the candidate citation package version before tagging, omit stale or unobserved publication fields, and add the actual publication date/tag commit/release URL only after observing them. Add a DOI only when one has actually been issued. |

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

## Verified public website

An earlier inspection on **12 December 2026** found `has_pages: false` and `homepage: null`; that historical state is retained in the v0.1.0 record below. After Pages configuration and [PR #14](https://github.com/streamentry/OpenHypothesis/pull/14), [deployment run 48979324721](https://github.com/streamentry/OpenHypothesis/actions/runs/48979324721) successfully published commit `2927aa10a9147611e6428a064a93222e57dc35ee`.

Direct HTTPS checks at **13:29:37–13:30:17 UTC** (20:29:37–20:30:17 Asia/Ho_Chi_Minh) verified [the public site](https://streamentry.github.io/OpenHypothesis/): 24 same-origin URLs in total, including all 13 HTML pages, returned HTTP 200; report bodies, canonical URLs, JSON/RSS, sitemap exclusion and draft `noindex` passed the rendered verifier; all three PNGs matched their source hashes. The [durable record](verification/2026-12-12-live-pages.json) links the successful build/deployment jobs and records the checks and limits. It is a point-in-time HTTP observation, not browser visual review or a guarantee of future availability.

A minimal hosting path is a GitHub Pages project site. It reuses the repository's existing static build and requires no new application service. With the current owner and repository name, configure the build and verification consistently:

```sh
SITE_URL=https://streamentry.github.io BASE_PATH=/OpenHypothesis/ npm run build --prefix website
SITE_URL=https://streamentry.github.io BASE_PATH=/OpenHypothesis/ npm run verify --prefix website
```

Pages now uses **GitHub Actions** as its publishing source, with automatic publication after successful main-push builds and optional manual runs. The implemented workflow runs research, numerical and website checks on the intended main revision, uploads only `website/dist`, verifies the configured destination and deploys that artifact. Only the dependent deployment job receives `pages: write` and `id-token: write`. Actions are pinned, credentials are not persisted, and pull requests cannot trigger publishing. The official [GitHub custom Pages workflow documentation](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages) and [Astro Pages guide](https://docs.astro.build/en/guides/deploy/github/) describe the supported integration.

The source records must already exist on `main`, because supporting-document links point there. Use the same `SITE_URL` and `BASE_PATH` for build, verification and preview; the website reads process environment variables directly. A custom domain would require updating these settings and rebuilding, then verifying canonical URLs and source links.

After changes that affect published content or hosting, verify the actual HTTPS pages, subpath assets, RSS, JSON indexes, sitemap, `robots.txt` and draft `noindex` behavior. Record the successful deployment/run URL and resulting public URL. Versioned research distribution and website deployment remain separate checks; neither supplies scientific validation.

## Historical v0.1.0 release validation record

Updated after observed distribution on 12 December 2026. The release tag, published prerelease object, successful main CI and publisher completion were checked directly. The [prerelease workflow](../.github/workflows/release.yml) also appends the exact successful main SHA and CI URL to the actual release notes.

| Item | Evidence |
| --- | --- |
| Released commit | [`eb0f91bf9b45605fee83a203913a65fc9c9589b5`](https://github.com/streamentry/OpenHypothesis/commit/eb0f91bf9b45605fee83a203913a65fc9c9589b5), merged by [PR #7](https://github.com/streamentry/OpenHypothesis/pull/7). The `v0.1.0` tag resolves exactly to this commit. |
| Frozen plan and executed result | [OH-0002 report](../research/analyses/OH-0002/report.md): original freeze `d2a07ec`, format amendment/independent repeat `88a4963`, separately exploratory follow-up `f84049c`. Original failure, exploratory inconclusive result and measurement-provisional contrary repeat are all retained. |
| Documented reproduction command and result | All three offline verifications passed in a fresh full Git clone of PR #7 head `d4d4afa`, using the checksum-pinned input cache and pinned NumPy/SciPy versions. All three public freeze commits were present; tracked files remained unchanged. Its Git tree `3935f9baaac5af35c4ab60a566b4fdda4beed973` equals the released tree. `npm run reproduce:bulk` safely acquires inputs before those verifications. The [review note](../research/notes/OH-0002-code-review.md) records separate re-extraction and all 176 fit comparisons. |
| Local verification | 47 Node research tests, 20 metadata tests, 37 numerical tests and 5 website tests passed. Astro reported zero errors/warnings/hints; preview and public-subpath builds each verified nine HTML pages plus discovery files. All three actual analyses passed offline verification. Actionlint 1.7.12 passed for all three workflows; figure input/output digests matched. |
| CI run and outcome | [Release-commit Research checks](https://github.com/streamentry/OpenHypothesis/actions/runs/48965287649): research on Node 20 and 24, numerical analysis and website all successful. [Prerelease publisher](https://github.com/streamentry/OpenHypothesis/actions/runs/48965322672): preparation and publication both successful. |
| CFF schema validation | CFF 1.2.0 validated against the official schema after adding the observed release version `0.1.0`, date `2026-12-12`, exact released commit and release URL. No DOI is claimed. |
| Human editorial review, if any | None recorded. The reasoned AI computational-package assessment is 19/20; unresolved measurement semantics reduce Evidence to 1/2. The human editorial hard gate remains unmet, and both hypotheses remain draft. |
| Tag/release URL | [v0.1.0](https://github.com/streamentry/OpenHypothesis/releases/tag/v0.1.0), published 12 December 2026 at 10:50:57 UTC (17:50:57 Asia/Ho_Chi_Minh). Verified `prerelease: true`, `draft: false`; tag target equals the successful release-commit CI SHA. |
| Live site/deployment at this release | [Pages build](https://github.com/streamentry/OpenHypothesis/actions/runs/48965287690) and artifact upload succeeded; deployment was skipped as configured. Repository metadata then reported `has_pages: false`, `homepage: null`. The later successful deployment and live checks are recorded separately above. |

## Verified v0.2.0 release

[v0.2.0](https://github.com/streamentry/OpenHypothesis/releases/tag/v0.2.0) was published on **12 December 2026 at 13:43:23 UTC (20:43:23 Asia/Ho_Chi_Minh)**. Its tag resolves to `6f89305418bbad8c2cd9677d22d2237cf71bdf08`, with the reviewed candidate tree `a7eaadb2173365347d090d7b38c5bb26544dca27`. [Exact main CI](https://github.com/streamentry/OpenHypothesis/actions/runs/48981199404) and both jobs in the [publisher run](https://github.com/streamentry/OpenHypothesis/actions/runs/48981239502) succeeded. GitHub reports `draft: false`, `prerelease: true`. The [machine-readable release proof](verification/2026-12-12-v0.2.0-release.json) preserves those observations and content hashes. Citation metadata now describes this actual release; readiness is reset to false.

The bounded follow-ups add information without changing the original analyses or their evidence roles. The ratio diagnostic was publicly frozen after its parent outcome was known, uses the same 45 animals, and is explicitly exploratory. The complete comparison of the GEO liver matrix with Table S1's liver sheet was separately frozen with two specified mappings; it did not examine the other organ sheets, search additional transforms or fit another age model. Separate AI implementations reproduced all 49 ratio fits and all 2,331,450 gene-by-sample entries; these are computational reviews, not human editorial approval or new biological evidence.

| Gate | Observed evidence |
| --- | --- |
| New scientific records | [Ratio diagnostic](../research/analyses/OH-0002/normalization-robustness/report.md), [measurement audit](../research/analyses/OH-0002/measurement-audit/report.md), their public freezes, outputs and separate review notes. The original report and three original numerical analyses remain unchanged. |
| Hosted fresh-input reproduction | [Run 48980446026](https://github.com/streamentry/OpenHypothesis/actions/runs/48980446026), attempt 1, source `c421ee8a9cd37527e41c92ce9954f3fdb1325697`, tree `f6883ffbc04943480ae9b6b93bb6302385f74401`. All four source files began absent and matched their frozen bytes/hashes after download. All four analysis/diagnostic verifiers passed. All 195 tracked files and 16 recorded result/execution/CSV artifacts remained unchanged. |
| Actual annotation transport | Original `https://ftp.ebi.ac.uk/…/gencode.vM19.annotation.gtf.gz`, first attempt, HTTP 200, 26,367,716 bytes, frozen SHA-256. The hosted success did not use the official mirror. Two earlier connection-refused failures remain preserved. |
| Durable hosted-run record | [JSON](verification/2026-12-12-fresh-inputs-success/verification.json), [summary](verification/2026-12-12-fresh-inputs-success/verification.md), [artifact provenance](verification/2026-12-12-fresh-inputs-success/artifact-provenance.json). Artifact `16619526841`, 4,418 bytes, archive SHA-256 `9066c28b6eea7dfe1912bfe9016f3b38b7424dd9dfb75208f816e3aa1ef00612`; exact extracted bytes retained. |
| Runtime and scope | Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0. The ratio verifier uses archived derived values. The separate 143 MB supplementary-workbook audit is not included in this hosted run. The run is project automation, not independent researcher reproduction. |
| Historical freeze retention | The released commit retains the five original public freeze objects in Git ancestry, using four minimal additional candidate parents and a normal PR merge. The reviewed file tree is unchanged by this history join. A fresh single-branch candidate clone verified all five objects without separate SHA/branch fetches; ancestry was rechecked against the actual released commit. Their original dates and post-outcome evidence labels are unchanged. |
| Current engineering suite | 47 Node tests and 53 standard-library Python tests pass without NumPy/SciPy; the separate pinned-dependency suite passes 61 tests. All four jobs in the exact [release-commit Research checks](https://github.com/streamentry/OpenHypothesis/actions/runs/48981199404) passed, including website checks. Both publisher jobs succeeded for that same commit. |
| Website | Successful deployment and direct HTTP checks are recorded above; canonical reports remain draft/noindex. |
| Publication integrity | The published [v0.2.0 notes](../release-notes-v0.2.0.md) preserve the checked-in text and append the exact source commit and successful CI URL. The original v0.1.0 tag still resolves to `eb0f91b`; its notes remain unchanged. The new version's citation fields were added only after observing its actual release. |

Direct identity between the supplied matrix and Table S1 does not establish that either contains raw or unlogged values. They could already share an upstream transform. Therefore neither the additional log mapping's failure nor the ratio diagnostic resolves the deposited values' biological measurement scale. No scientific record is promoted from draft.

## Long-term mission: evidence that must come from outside the build

The [project brief](../README.md) sets a 12–24 month aim: useful hypotheses or literature maps cited or tested by others, tools adopted by researchers, and reasoning that others can audit and improve. Closing v0.1 does not establish those outcomes.

Track actual external reproduction, concrete corrections from domain researchers, documented use of an analysis/tool, and experiments that distinguish a hypothesis from its rivals. Link the observable evidence and preserve negative feedback. Page views, number of records, AI agreement and passing tests cannot substitute for these outcomes. Continued work should prioritize the smallest analysis or feedback request likely to change a research decision; retain a question as unresolved or stop it when available measurements cannot distinguish its central alternatives.


## Historical v0.3.0 candidate evidence — 13 December 2026

The operational candidate adds the separately frozen GSE314817 description while preserving its original input stop and all prior outcomes. [PR #19](https://github.com/streamentry/OpenHypothesis/pull/19) merged at `2a806da3deca147c477cf410e097473592150f74`, retaining all seven public scientific freezes in ancestry. All four [PR jobs](https://github.com/streamentry/OpenHypothesis/actions/runs/49058175147) and [main jobs](https://github.com/streamentry/OpenHypothesis/actions/runs/49058255859) passed.

- The [separate numerical review](../research/notes/2026-12-13-gse314817-fractional-descriptive-review.md) reproduced all 14 fits and seven normalizations, with read-only primary/reviewer replays and unchanged protected artifacts. Its editorial assessment is **16/20**; human approval is absent and status remains draft.
- The [publication review](../research/notes/2026-12-13-gse314817-publication-review.md) records the concrete wording and staged-index corrections. No scientific model or threshold changed after outcomes.
- The [downloaded fresh-runner evidence](verification/2026-12-13-gse314817-fresh-inputs/artifact-provenance.json) confirms genuine acquisition, both preserved outcomes and unchanged scientific/tracked/index state.
- The [live-site proof](verification/2026-12-13-live-pages.json) verifies 15 pages, 27 resources, four figures and all five reports' draft boundaries at the same candidate revision.
- The [candidate CFF validation](verification/2026-12-13-v0.3.0-citation-candidate.json) checks version `0.3.0` against the official schema, omitting unobserved publication fields so the new immutable package does not cite v0.2.0.

The subsequent release-ready change adds documentation, durable verification records, citation metadata and the explicit manifest decision. Scientific artifacts, engines and public freezes remain unchanged. This checklist authorizes an **experimental draft package** after the exact release-ready main commit passes CI; it does not record an already published v0.3.0 release. The publisher outcome and exact tag target must still be observed and recorded.

## Verified v0.3.0 release — 13 December 2026

[v0.3.0](https://github.com/streamentry/OpenHypothesis/releases/tag/v0.3.0) was published at **02:58:34 UTC (09:58:34 Asia/Ho_Chi_Minh)**. The tag resolves to `907978a14ea2057943c5645cc127711d1e490ba8`, tree `ba0977cc11dc9122fbc373e37c715cddb390b7a3`. All four jobs in [exact main CI](https://github.com/streamentry/OpenHypothesis/actions/runs/49059026977) and the preparation/publication jobs in [publisher run 49059071625](https://github.com/streamentry/OpenHypothesis/actions/runs/49059071625) succeeded. GitHub release `480039834` has `draft: false` and `prerelease: true`. The [release proof](verification/2026-12-13-v0.3.0-release.json) records the observed object, tag and workflow evidence.

The [exact-tag fresh-input run](https://github.com/streamentry/OpenHypothesis/actions/runs/49059026959/attempts/1) separately verified the preserved v1 stop and v1.1 result. The shared input began absent and matched its frozen size/hash; all 12 scientific artifacts, 260 tracked files and staged content remained unchanged. The [downloaded record and independent Git-object comparison](verification/2026-12-13-v0.3.0-gse314817-fresh-inputs/artifact-provenance.json) are preserved alongside the earlier candidate run. All seven public scientific freezes remain ancestors, and the v0.1.0/v0.2.0 tags are unchanged.

The finite v0.3.0 distribution milestone is complete. The separate [live-site observation](verification/2026-12-13-live-pages.json) retains its actual source commit `2a806da3deca147c477cf410e097473592150f74`. Age/collection confounding, exact upstream assignment settings, GSE291420 normalization provenance, outside use and human review remain unresolved; scientific status stays **draft**.
