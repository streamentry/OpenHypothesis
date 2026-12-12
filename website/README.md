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

The default URL is `http://localhost:4321`. Without `SITE_URL`, every HTML page is `noindex`, `robots.txt` disallows crawling, and the sitemap contains no indexable URLs. No production domain or deployment is configured.

## Build for a chosen destination

Set `SITE_URL` to the actual HTTPS origin and `BASE_PATH` to the deployment prefix. `SITE_URL` must not contain a subdirectory, query or credentials. Supply these as build environment variables; `.env.example` documents their names. This setup reads the process environment directly, not a `.env` file.

The following uses a reserved test domain for verification only:

```sh
SITE_URL=https://openhypothesis.test BASE_PATH=/research/ npm run build
SITE_URL=https://openhypothesis.test BASE_PATH=/research/ npm run verify
```

Use the same variables for `build`, `verify` and `preview`. Do not override only Astro's `--site`/`--base` CLI flags: site links and metadata share the environment configuration. `npm run verify:matrix` builds and validates both local-preview and public-subpath scenarios in ignored `verification-builds/` directories.

## Content and scientific status

- Hypotheses are loaded with `glob()` from `../research/hypotheses/*.md` and literature maps from `../research/literature/*.md`. Required metadata are validated against strict schemas in `src/content.config.ts`.
- The methodology body is loaded from `../docs/methodology.md`. Content is not copied into the website.
- The first H1 in a source document is rendered as the article layout's title; later section headings remain intact.
- A Markdown transform maps relative hypothesis/literature links to site pages, the methodology link to its route, and supporting source files to GitHub `main`. Missing files fail the build. Do not deploy a site revision before its source records are on `main`.
- Drafts remain labeled and `noindex` even with a public site origin. Only `reviewed` and `tested` article records enter the public sitemap. Editorial review is distinct from biological validation.
- RSS includes new/updated draft records with explicit status labels. `hypotheses.json` exposes status, confidence, analysis status, assumptions, falsification criteria and sources. These discovery files do not imply a successful scientific test.
- OH-0001's infeasible analysis is prominent on its article and card. The current corpus has no real expression analysis result.

## Design and verification

The site uses semantic HTML, keyboard focus states, a skip link, labeled scrollable evidence tables, responsive CSS, system fonts and no client JavaScript. Open Graph/Twitter metadata use the included 1200×630 PNG with the editable SVG design alongside it. No analytics, contact service or external font requests are included.

To regenerate the typographic PNG, run `python3 scripts/create-social-card.py` in an editing environment with Pillow and DejaVu fonts. The committed PNG means normal npm builds do not need Python or image-rendering dependencies.

`verify-build.mjs` inspects the generated HTML and discovery files: internal paths/fragments, unique titles/descriptions/canonicals, language, headings, landmarks, structured data, social-image dimensions, draft/infeasible labels, RSS links, JSON records, sitemap exclusion and indexing behavior. Unit tests exercise configuration rejection and source-link routing. These are build checks, not a claim of a complete accessibility audit or measured Core Web Vitals.

## Primary implementation references

- [Astro content collections](https://docs.astro.build/en/guides/content-collections/) and [glob loader](https://docs.astro.build/en/reference/content-loader-reference/)
- [Site/base configuration](https://docs.astro.build/en/reference/configuration-reference/)
- [Markdown processors and plugins](https://docs.astro.build/en/guides/markdown-content/)
- [Static endpoints](https://docs.astro.build/en/guides/endpoints/) and [build CLI](https://docs.astro.build/en/reference/cli-reference/)

Dependencies are pinned in `package.json` and `package-lock.json`. No deployment action or live-site claim is included in this milestone.
