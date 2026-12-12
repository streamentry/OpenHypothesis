# GitHub Pages deployment

The repository includes an opt-in [GitHub Pages workflow](../.github/workflows/pages.yml) for the project URL **https://streamentry.github.io/OpenHypothesis/**. Adding the workflow does not enable Pages or establish that the site is live. A successful deployment and an HTTP check are required before making that claim.

## First deployment

1. Merge the verified site, its canonical research sources and `pages.yml` into `main`. The workflow is restricted to this repository and branch.
2. In repository **Settings → Pages → Build and deployment → Source**, select **GitHub Actions**. This is the required initial Pages setting; the workflow deliberately does not create a site or change publishing settings.
3. Open **Actions → GitHub Pages → Run workflow**, select `main`, and set **Publish this main-branch build** (`deploy`) to `true`.
4. Review the build and deployment jobs. Open the resulting environment URL and verify the live checks below. Keep the workflow-run URL and deployed commit with the release record.
5. For automatic updates after later merges, add the repository Actions variable **`PAGES_ENABLED` = `true`** under **Settings → Secrets and variables → Actions → Variables**. Do this after the initial site configuration. Leave it absent or set it to `false` for manual publishing only.

GitHub requires suitable repository permissions to configure the Pages source. The official [`configure-pages` action definition](https://github.com/actions/configure-pages/blob/983d7736d9b0ae728b81ab479565c72886d7745b/action.yml) states that automatic `enablement` needs a token other than `GITHUB_TOKEN`; this workflow uses `enablement: false` and needs no additional token or secret. If an automation connector cannot change Pages settings, step 2 is the exact remaining repository setting to change through GitHub.

## Trigger behavior

| Event | Build/check/upload | Publish |
| --- | --- | --- |
| Push to `main`, `PAGES_ENABLED` absent or not `true` | Yes | No; no Pages API call is attempted |
| Push to `main`, `PAGES_ENABLED=true` | Yes | After a successful build |
| Manual run on `main`, `deploy=false` | Yes | No, even if the repository variable is `true` |
| Manual run on `main`, `deploy=true` | Yes | After a successful build |
| Manual run on another branch | Skipped | Skipped |
| Pull request | Existing [research CI](../.github/workflows/ci.yml) checks it | No Pages trigger |

The workflow's build job uses a read-only repository token. It installs the pinned numerical analysis requirements, runs the root standard-library research checks and separate numerical-engine tests, installs the locked website dependencies, checks content/types, runs site tests, builds the production destination and verifies the generated HTML/discovery files. Only `website/dist` is uploaded. A separate deployment job depends on that successful build and receives `pages: write` and `id-token: write`, using the `github-pages` environment. The `pages` concurrency group prevents simultaneous runs without cancelling a deployment already in progress.

The deployment job reads the existing Pages configuration and checks that its URL matches the built origin/base path before publishing. A custom domain or renamed repository therefore requires an explicit configuration update and rebuild. The workflow does not change environment protection rules; any existing `github-pages` rules continue to apply.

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

Confirm the root page and one hypothesis page return successful HTTPS responses; verify the stylesheet, favicon and social image load under `/OpenHypothesis/`. Check `/OpenHypothesis/rss.xml`, `/OpenHypothesis/hypotheses.json`, `/OpenHypothesis/sitemap.xml` and `/OpenHypothesis/robots.txt`. Canonical and feed URLs must use the Pages origin and repository prefix. Draft records must retain `noindex` and remain absent from the sitemap, while their explicit draft labels remain visible in the feed and JSON index.

Keep the deployment/run URL, deployed commit and public URL as evidence. Local build verification covers generated output; it does not prove that GitHub served that output correctly.

## Stop automatic publishing or recover from a failed change

Set `PAGES_ENABLED=false` to stop future push deployments. This leaves the current site available and still permits an explicit manual deployment. A failed build or failed destination check never reaches the deployment action. Correct the source or revert the faulty change through a normal commit on `main`, then rerun the workflow on that revision. Preserve the failed run as provenance.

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
