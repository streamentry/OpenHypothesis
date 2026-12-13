# GitHub Pages deployment

## Latest observed deployment — 13 December 2026

[Pages run 49058255884](https://github.com/streamentry/OpenHypothesis/actions/runs/49058255884) deployed `2a806da3deca147c477cf410e097473592150f74` after its build and deployment jobs succeeded; [main Research checks](https://github.com/streamentry/OpenHypothesis/actions/runs/49058255859) also passed. Direct HTTPS verification at 02:50:37–02:51:12 UTC fetched **15 HTML pages and 27 resources**, checked the canonical source/output contracts, matched all four figures byte-for-byte and confirmed all five analysis reports remain draft/noindex and excluded from the sitemap. The [complete live record](verification/2026-12-13-live-pages.json) includes exact run/job/step evidence, source tree and response hashes. The earlier deployment history below remains unchanged.


The project is published at **[https://streamentry.github.io/OpenHypothesis/](https://streamentry.github.io/OpenHypothesis/)**. The [GitHub Pages workflow](../.github/workflows/pages.yml) automatically builds, verifies and publishes pushes to `main`. Manual runs remain available; their `deploy` input defaults to `false` for a build without publication. No repository-variable deployment gate is used.

## Verified deployment snapshot

On **12 December 2026, 13:29:37–13:30:17 UTC**, public HTTPS checks verified the deployment associated with commit [`2927aa10`](https://github.com/streamentry/OpenHypothesis/commit/2927aa10a9147611e6428a064a93222e57dc35ee). [Pages run 48979324721](https://github.com/streamentry/OpenHypothesis/actions/runs/48979324721), its deployment job and publication step, and [Research checks run 48979324568](https://github.com/streamentry/OpenHypothesis/actions/runs/48979324568) all succeeded for that revision.

The check fetched **24 resources in total, including 13 HTML pages**, from the same origin, validated the live HTML and discovery files, and matched all three original PNGs byte-for-byte to the canonical files at that commit. Both feedback links reached GitHub login with the intended issue-template return URLs. The [verification record](verification/2026-12-12-live-pages.json) preserves timestamps, workflow/job evidence, page statuses, canonicals and hashes. It is a point-in-time observation, not an availability guarantee or browser visual review. Research drafts remain `noindex` and outside the sitemap; publication does not confer human scientific review or biological validation.

## Trigger behavior

| Event | Build/check/upload | Publish |
| --- | --- | --- |
| Push to `main` | Yes | Automatically after a successful build |
| Manual run on `main`, `deploy=false` | Yes | No |
| Manual run on `main`, `deploy=true` | Yes | After a successful build |
| Manual run on another branch | Skipped | Skipped |
| Pull request | Existing [research CI](../.github/workflows/ci.yml) checks it | No Pages trigger |

The workflow's build job uses a read-only repository token. It installs the pinned numerical analysis requirements, runs the root standard-library research checks and separate numerical-engine tests, installs the locked website dependencies, checks content/types, runs site tests, builds the production destination and verifies the generated HTML/discovery files. Only `website/dist` is uploaded. A separate deployment job depends on that successful build and receives `pages: write` and `id-token: write`, using the `github-pages` environment. The `pages` concurrency group prevents simultaneous runs without cancelling a deployment already in progress.

The deployment job reads the existing Pages configuration and checks that its URL matches the built origin/base path before publishing. A custom domain or renamed repository therefore requires an explicit configuration update and rebuild. The workflow does not change environment protection rules; any existing `github-pages` rules continue to apply.

## First-time setup for a fork or another repository

The project repository is already configured. A fork must configure its own destination before publication:

1. Update both workflow jobs' `github.repository` guards for the new owner/repository, and set `SITE_URL` and `BASE_PATH` to its Pages destination. The copied workflow otherwise skips jobs outside `streamentry/OpenHypothesis`. Keep the intended branch restriction explicit.
2. With suitable repository permissions, select **GitHub Actions** in **Settings → Pages → Build and deployment → Source**, and ensure Actions is enabled for the repository. This workflow uses `enablement: false`; it reads an existing Pages configuration rather than creating or changing one.
3. Push the configured workflow and canonical sources to `main`, which triggers publication after checks pass. Alternatively, open **Actions → GitHub Pages → Run workflow**, select `main`, and set **Publish this main-branch build** (`deploy`) to `true`. Leave it `false` for a build-only manual run.
4. Inspect both jobs and perform the live checks below. Record the deployment/run URL, deployed commit and destination. No custom domain, additional secret or separate deployment branch is required for a standard project Pages URL.

See GitHub's [publishing-source configuration](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site) and the pinned [`configure-pages` action definition](https://github.com/actions/configure-pages/blob/983d7736d9b0ae728b81ab479565c72886d7745b/action.yml).

## Reproduce the build locally

Use Node.js 24 and Python 3.12, as the workflow does. From the repository root:

```sh
python -m pip install -r requirements-analysis.txt
npm run check
python3 -m unittest discover -s tools/tests -p 'test_*.py'
npm ci --prefix website
npm run check --prefix website
npm test --prefix website
SITE_URL=https://streamentry.github.io BASE_PATH=/OpenHypothesis/ npm run build --prefix website
SITE_URL=https://streamentry.github.io BASE_PATH=/OpenHypothesis/ npm run verify --prefix website
```

`SITE_URL` is the HTTPS origin; `BASE_PATH` is separate and case-sensitive. Use the same values for both commands. The build reads process environment variables, not a `.env` file. Source links resolve to GitHub `main`, so deployment follows the merge of those records.

## Check the live deployment

Confirm the root, index, hypothesis, literature, methodology, About and every registered analysis-report route return successful HTTPS responses. Verify the stylesheet, favicon, social image and original report figures load under `/OpenHypothesis/`; compare the figure hashes with the canonical files at the deployed commit. Check `/OpenHypothesis/rss.xml`, `/OpenHypothesis/hypotheses.json`, `/OpenHypothesis/analyses.json`, `/OpenHypothesis/sitemap.xml` and `/OpenHypothesis/robots.txt`. Canonical, local report and feed URLs must use the Pages origin and repository prefix. Draft records must retain `noindex` and remain absent from the sitemap, while their draft labels and evidence limits remain visible in the feed and JSON indexes. Failed input checks must show zero fitted estimates and preserve unavailable results. Check the critique and reproduction links without submitting a report.

Keep the deployment/run URL, deployed commit and public URL as evidence. Local build verification covers generated output; it does not prove that GitHub served that output correctly.

## Stop automatic publishing or recover from a failed change

To pause new publications, [disable the GitHub Pages workflow](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/disable-and-enable-workflows) in Actions. This prevents new workflow triggers; it does not cancel existing runs. Cancel a pending or running publication separately if it must be stopped. Re-enable the workflow before requesting another manual deployment. Changing a repository variable does not pause the current workflow. For manual-only publishing, change the workflow's push trigger or deployment condition through a reviewed commit.

Pausing the workflow does not remove the published site. If removal is required, [unpublish the site in Pages settings](https://docs.github.com/en/pages/getting-started-with-github-pages/unpublishing-a-github-pages-site); a later successful deployment can publish it again.

A failed build or failed destination check never reaches the deployment action. Correct the source or revert a faulty change through a normal commit on `main`; while the workflow is enabled, that push automatically builds and deploys the correction. If publication was paused, re-enable the workflow and run the corrected `main` revision with `deploy=true`. Verify the resulting run and public URLs, and preserve the failed run as provenance.

## Verified action revisions and primary references

These full commit pins were resolved from the official action repositories' tag references on **12 December 2026**. Tags may move; updating a pin requires checking the new revision and its action definition.

| Action | Tag checked | Pinned official revision |
| --- | --- | --- |
| `actions/checkout` | `v7` | [`3d3c42e5aac5ba805825da76410c181273ba90b1`](https://github.com/actions/checkout/commit/3d3c42e5aac5ba805825da76410c181273ba90b1) |
| `actions/setup-node` | `v7` | [`8fccf151e3ba8038c300f83b40c8fd1e94f9c5ce`](https://github.com/actions/setup-node/commit/8fccf151e3ba8038c300f83b40c8fd1e94f9c5ce) |
| `actions/setup-python` | `v6` | [`ece7cb06caefa5fff74198d8649806c4678c61a1`](https://github.com/actions/setup-python/commit/ece7cb06caefa5fff74198d8649806c4678c61a1) |
| `actions/upload-pages-artifact` | `v4` | [`7b1f4a764d45c48632c6b24a0339c27f5614fb0b`](https://github.com/actions/upload-pages-artifact/commit/7b1f4a764d45c48632c6b24a0339c27f5614fb0b) |
| `actions/configure-pages` | `v5` | [`983d7736d9b0ae728b81ab479565c72886d7745b`](https://github.com/actions/configure-pages/commit/983d7736d9b0ae728b81ab479565c72886d7745b) |
| `actions/deploy-pages` | `v4` | [`d6db90164ac5ed86f2b6aed7e0febac5b3c0c03e`](https://github.com/actions/deploy-pages/commit/d6db90164ac5ed86f2b6aed7e0febac5b3c0c03e) |

Primary integration documentation: [GitHub custom Pages workflows](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages), [publishing-source configuration](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site), [workflow syntax and dispatch inputs](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax), and [Astro on GitHub Pages](https://docs.astro.build/en/guides/deploy/github/).
