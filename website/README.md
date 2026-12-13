# OpenHypothesis website

Static Astro site for the canonical research repository. Run commands from this directory with Node.js 22.23.4 or later (Node 24 recommended):

```sh
npm ci
npm run check
npm test
npm run build
npm run verify
npm run dev
```

The default development URL is `http://localhost:4321`. Without `SITE_URL`, every HTML page is `noindex`, `robots.txt` disallows crawling, and the sitemap contains no indexable URLs. The public site is [https://streamentry.github.io/OpenHypothesis/](https://streamentry.github.io/OpenHypothesis/); its deployed pages were verified over HTTPS as recorded below.

## Build for a chosen destination

Set `SITE_URL` to the actual HTTPS origin and `BASE_PATH` to the deployment prefix. `SITE_URL` must not contain a subdirectory, query or credentials. Supply these as build environment variables; `.env.example` documents their names. This setup reads the process environment directly, not a `.env` file.

The following uses a reserved test domain for verification only:

```sh
SITE_URL=https://openhypothesis.test BASE_PATH=/research/ npm run build
SITE_URL=https://openhypothesis.test BASE_PATH=/research/ npm run verify
```

Use the same variables for `build`, `verify` and `preview`. Do not override only Astro's `--site`/`--base` CLI flags: site links and metadata share the environment configuration. `npm run verify:matrix` builds and validates both local-preview and public-subpath scenarios in ignored `verification-builds/` directories.

## Deploy to GitHub Pages

[The Pages workflow](../.github/workflows/pages.yml) automatically builds, verifies and publishes pushes to `main`, using `SITE_URL=https://streamentry.github.io` and `BASE_PATH=/OpenHypothesis/`. The build job is read-only; only its separate deployment job receives Pages/OIDC write permissions. There is no repository-variable deployment gate. A manual run on `main` publishes only with `deploy=true`; the default `false` performs the build and checks without publishing.

**Verified snapshot — 13 December 2026:** [Pages run 49058255884](https://github.com/streamentry/OpenHypothesis/actions/runs/49058255884) and [main Research checks](https://github.com/streamentry/OpenHypothesis/actions/runs/49058255859) succeeded at `2a806da3deca147c477cf410e097473592150f74`. Direct public HTTPS checks at 02:50:37–02:51:12 UTC verified **15 HTML pages and 27 resources**, all four figure hashes, canonical/base URLs, discovery files and all five reports' draft/noindex/sitemap treatment. The [durable live record](../docs/verification/2026-12-13-live-pages.json) preserves the actual source, jobs and observations. This is a point-in-time HTTP verification, not browser visual QA or biological validation. The [12 December record](../docs/verification/2026-12-12-live-pages.json) remains available.

**First-time fork setup:** select **GitHub Actions** as the Pages source, enable Actions, and adapt both repository guards and the origin/base variables to the fork before publishing. The copied workflow skips other repositories until those guards are changed. The project repository already has this setup. See the [deployment guide](../docs/deployment.md) for the separate setup steps, trigger behavior, pinned action revisions and recovery guidance. Pausing publication requires disabling or changing the workflow; a repository variable does not stop it.

## Content and scientific status

- Hypotheses are loaded with `glob()` from `../research/hypotheses/*.md` and literature maps from `../research/literature/*.md`. Required metadata are validated against strict schemas in `src/content.config.ts`.
- The methodology body is loaded from `../docs/methodology.md`. Content is not copied into the website.
- `/analyses/` lists five canonical reports: `/analyses/oh-0002/` (the preserved v0.1 association assessment), `/analyses/oh-0002/normalization-robustness/` (a post-outcome same-cohort diagnostic), `/analyses/oh-0002/measurement-audit/` (a representation audit), `/analyses/oh-0002/gse314817-descriptive/` (an executed integer-input stop with zero model estimates), and `/analyses/oh-0002/gse314817-fractional-descriptive/` (the separately frozen amendment with 14 positive descriptive coefficients). The reports have no frontmatter; an explicit registry in `lib/analysis-reports.mjs` supplies presentation metadata through the standard Markdown loader without changing or copying the bodies. Saved outputs supply decisions, counts, coefficients or unavailable estimates, comparison summaries and execution dates. The loader includes external metadata in its content cache digest.
- The first H1 in a source document is rendered as the article layout's title; later section headings remain intact.
- A Markdown transform maps relative hypothesis/literature/report links to site pages, the methodology link to its route, and supporting source files to GitHub `main`. Missing files fail the build. Do not deploy a site revision before its source records are on `main`.
- Only the three original PNGs and the separately registered amended descriptive figure are emitted under `/figures/oh-0002/`. Static endpoints read their canonical bytes, verify the committed figure-provenance hashes and dimensions, and preserve full-resolution links, alt text and intrinsic dimensions. The figure sources are not duplicated in `public/`; source matrices and full result exports are not copied into the deployed site. The build fixes the repository root before server bundling so file acquisition does not depend on a runtime working directory.
- Drafts remain labeled and `noindex` even with a public site origin. Only `reviewed` and `tested` article records enter the public sitemap. Editorial review is distinct from biological validation.
- RSS includes new/updated draft records and executed reports with explicit editorial labels and evidence limits. `hypotheses.json` exposes status, confidence, analysis status, assumptions, falsification criteria and sources; registered completed reports use their absolute local URL. `analyses.json` exposes compact report metadata, separate case outcomes and evidence roles, related-report URLs, figure URLs and canonical source links. The audit counts matrix cells, not independent biological samples. These discovery files do not imply biological validation.
- OH-0001's infeasible analysis is prominent on its article and card. OH-0002 links to the full original report, with its three outcomes kept separate. Route wrappers connect all registered reports without amending older canonical bodies. The ratio diagnostic reuses an existing cohort; the representation audit does not establish processing. The original GSE314817 page retains its strict collection-cohort failure, actual input stop, zero fitted estimates and every unavailable model slot. The separate amended page preserves those boundaries while displaying its own 14 completed descriptive fits, exact decimal accounting and both models’ deletion ranges; no inferential interval is added. All reports remain draft/noindex and outside the sitemap; the analysis index is indexable only in a configured public build.

## Design and verification

The site uses semantic HTML, keyboard focus states, a skip link, labeled scrollable evidence tables, responsive CSS, system fonts and no client JavaScript. Open Graph/Twitter metadata use the included 1200×630 PNG with the editable SVG design alongside it. No analytics, contact service or external font requests are included.

To regenerate the typographic PNG, run `python3 scripts/create-social-card.py` in an editing environment with Pillow and DejaVu fonts. The committed PNG means normal npm builds do not need Python or image-rendering dependencies.

`verify-build.mjs` inspects the generated HTML and discovery files: internal paths/fragments, unique titles/descriptions/canonicals, language, headings, landmarks, structured data, social-image dimensions, draft/infeasible labels, RSS links, JSON records, sitemap exclusion and indexing behavior. It verifies every canonical report section, each saved outcome and evidence role, diagnostic estimates and intervals crossing zero, audit cell counts and mapping verdicts, connected local report links, and each registered accessible figure with byte-for-byte source equality against its own provenance. Compact JSON and absence of full matrix/result exports are checked. The verification matrix runs preview and configured subpath builds; unit tests exercise configuration rejection and source-link routing between all registered reports. These are build checks, not a claim of a complete accessibility audit or measured Core Web Vitals.

## Primary implementation references

- [Astro content collections](https://docs.astro.build/en/guides/content-collections/) and [glob loader](https://docs.astro.build/en/reference/content-loader-reference/)
- [Site/base configuration](https://docs.astro.build/en/reference/configuration-reference/)
- [Markdown processors and plugins](https://docs.astro.build/en/guides/markdown-content/)
- [Static endpoints](https://docs.astro.build/en/guides/endpoints/) and [build CLI](https://docs.astro.build/en/reference/cli-reference/)

Dependencies are pinned in `package.json` and `package-lock.json`; deployment actions are pinned to verified full commit revisions. For each deployment record, distinguish a successful build from a successful publication and a live HTTP check, as the linked verification snapshot does.
