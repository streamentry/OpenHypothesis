# OpenHypothesis

> An independent research project using AI as a core collaborator to generate, stress-test, and openly publish high-quality mechanistic hypotheses in biology and aging.

## Current work — 18 December 2026

The [GSE291420 count-scale test](research/analyses/OH-0002/count-scale/report.md) found a concrete unlogged representation of the liver file. Odd-row calibration predicted all 1,165,725 withheld entries. The standard median-of-ratios calculation from the candidate integers reproduced all **2,331,450 values and 45 factors** within the declared tolerance. An [exact-arithmetic check](research/analyses/OH-0002/count-scale/exact-check.json) and [conditional uniqueness proof](research/analyses/OH-0002/count-scale/uniqueness.md) narrow the measurement question. The original production history is still unconfirmed. The biological conclusions remain provisional.

From a full clone, run `python3 tools/gse291420_count_scale.py --verify --download` and then `python3 tools/certify_gse291420_scale.py`. Both commands use the Python standard library. The public source is approximately 6.34 MB.

### Earlier work — 13 December 2026

The separately frozen [GSE314817 count-estimate analysis](research/analyses/OH-0002/gse314817-fractional-descriptive/report.md) completed **all 14 fixed descriptive fits with positive age coefficients**. In 51 mapped male liver animals, the full-cohort coefficients are **0.494486** before marker adjustment and **0.143190** after Adgre1/Csf1r adjustment, per 12 months on the transformed scale. Every whole-age-cohort deletion preserves the positive direction. **Age and collection cohort cannot be separated**, so these are descriptive results without intervals, p-values or causal claims. The direction differs from the earlier measurement-provisional negative cohort; both remain visible.

The original [GSE314817 v1 report](research/analyses/OH-0002/gse314817-descriptive/report.md) preserves its executed integer-input failure and zero fitted models. Primary source documentation justified a separate **pre-target fractional-count amendment**, published before further expression-row access. It uses exact decimal aggregation and exact count-depth comparisons without rounding values to integers. The original stop, failed strict cohort screen, fixed models and upstream-assignment uncertainties remain intact.

New [GSE291420 source records](research/notes/2026-12-13-gse291420-raw-source-feasibility.md) map all 45 existing animals to public sequencing runs and quantify the resources for a future reconstruction. They do not resolve the producer/export recipe. A [conditional logarithmic-range clarification](research/notes/2026-12-13-gse291420-log-range-clarification.md) rules out one ordinary unscaled log representation using the already archived audit, while retaining the unresolved measurement label. The [producer question](research/notes/2026-12-13-gse291420-provenance-request.md) is approved. GitHub declined the initial posting attempt. The linked request tracks delivery.

The project has executed public-data analyses, preserved failure decisions, reproducible numerical outputs and a versioned-release workflow. The research records remain **editorial drafts**. The [original OH-0002 report](research/analyses/OH-0002/report.md) preserves three distinct analyses. Separately frozen follow-ups test a fixed relative-expression contrast, the full deposited matrix's relationship to the author's supplement, and a descriptive age/collection-cohort contrast in GSE314817. None establishes the proposed positive conditional association as a confirmed biological finding.

| Analysis | Executed outcome | Interpretation |
| --- | --- | --- |
| [OH-0001 liver CD38 decomposition](research/analyses/OH-0001/feasibility.md) | **Infeasible** at the metadata gate | Only two old mouse identifiers per assay, below the original minimum of four. No OH-0001 expression analysis was performed. |
| [OH-0002 original bulk cohort, 35 samples](research/analyses/OH-0002/results.json) | **Infeasible** at normalization | Only 10 reference genes were positive in every library; the frozen minimum was 1,000. No primary regression was fitted. |
| [OH-0002 post-QC follow-up, 33 samples](research/analyses/OH-0002/qc-followup/results.json) | **Inconclusive** | Separately frozen, explicitly exploratory after the original QC failure. Both primary age intervals cross zero; it does not replace the original result. |
| [Separate GSE291420 repeat, 45 samples](research/analyses/OH-0002/replication/results.json) | **Contradiction of the narrow positive prediction on supplied values** | Only the marker-adjusted primary interval excludes zero, in the negative direction. The unadjusted interval crosses zero. Exact normalization provenance remains unresolved. |
| [Fixed relative-expression diagnostic, same 45 samples](research/analyses/OH-0002/normalization-robustness/report.md) | **Negative relative association; exploratory after prior outcomes** | Primary age coefficient −0.385238, HC3 95% interval [−0.705998, −0.064478]. All 48 sensitivity slopes are negative, but the Csf1r-only and age-3–20 intervals include zero. This is a different estimand, not another cohort. |
| [Complete GEO / Table S1 representation audit](research/analyses/OH-0002/measurement-audit/report.md) | **Direct equivalence with unresolved caption conflict** | All 2,331,450 cells pass direct identity at the fixed tolerance; 879,141 fail the proposed `log2(1 + GEO)` mapping. This connects the files but does not verify upstream processing or raw counts. |
| [Count-scale test, same 45 liver samples](research/analyses/OH-0002/count-scale/report.md) | **Full compatibility with the specified unlogged ratio model** | Exact arithmetic verifies existence and uniqueness under the stated assumptions. The authors' pipeline and the biological interpretation remain open. |
| [GSE314817 v1 count-validation check, 51 mapped animals](research/analyses/OH-0002/gse314817-descriptive/report.md) | **Infeasible under the frozen integer-input rule** | A positive fractional value fails the source-cell gate before complete aggregation, target extraction or any model. This is a format-assumption failure, with no age-association result. |
| [Separately amended GSE314817 description, same 51 animals](research/analyses/OH-0002/gse314817-fractional-descriptive/report.md) | **All 14 fixed descriptive age coefficients positive** | Two full-cohort and 12 deletion fits complete after a public pre-target format amendment. Age/collection confounding remains; no inferential or confirmatory claim. This is the same cohort as the preserved v1 input stop. |

OH-0002 asks whether an age association in bulk liver Cd38 RNA persists after adjustment for Adgre1 and Csf1r. These transcripts are imperfect markers, not cell counts; the models do not identify macrophage abundance, cell-intrinsic induction or causality. GSE291420 supplies a **measurement-provisional directional repeat**. GSE314817 adds a **descriptive count-estimate result with age/collection confounding**. Neither establishes independent raw-count confirmation of an unconfounded age effect. See the [report](research/analyses/OH-0002/report.md), [original plan](research/analyses/OH-0002/plan.md), [exploratory follow-up plan](research/analyses/OH-0002/qc-followup/plan.md) and [separate repeat plan](research/analyses/OH-0002/replication/plan.md) for the different evidence roles and stopping rules.

The later [ratio diagnostic](research/analyses/OH-0002/normalization-robustness/report.md) cancels a common multiplier of the three supplied values within an animal; unknown nonlinear processing need not cancel. The [source audit](research/analyses/OH-0002/measurement-audit/report.md) preserves the conflict between direct file equivalence and the supplement's log-transformation description. The original reports and numerical records remain unchanged.

| Record | What it provides |
| --- | --- |
| [OH-0001 hypothesis](research/hypotheses/2026-12-12-cd38-macrophage-composition.md) | Draft prediction, rival explanations and explicit falsifiers |
| [Executed feasibility audit](research/analyses/OH-0001/feasibility.md) | Actual sample counts, pooled-identity and cell-recovery limitations |
| [Source audit](research/notes/OH-0001-source-audit.md) | Verified prior overlap, correction notice and access limitations |
| [Evidence map](research/literature/2026-12-12-cd38-evidence-map.md) | Primary-source claims with boundaries and competing observations |
| [Analysis plan](research/analyses/OH-0001/plan.md) | Original stop rules, version history and prospective inference constraints |
| [Executed bulk-analysis report](research/analyses/OH-0002/report.md) | Original failure, exploratory follow-up, provisional repeat and their separate provenance |
| [Relative-expression report](research/analyses/OH-0002/normalization-robustness/report.md) | One fixed post-outcome diagnostic, all 49 fits, and a separate arithmetic review |
| [Representation-audit report](research/analyses/OH-0002/measurement-audit/report.md) | A complete two-mapping source comparison, preserved failure and traceable caption conflict |
| [Tools](tools/README.md) | Metadata audit, numerical analysis, verification and prospective decomposition commands |
| [Roadmap](docs/roadmap.md) | Completed work and remaining scientific milestones |

### Run the checks

Use Node.js 20+ and **Python 3.12.16 for the recorded bulk/ratio verifiers**. Their archived provenance includes the Python patch. Metadata/decomposition tools use standard libraries; the bulk analyses also require the versions pinned in `requirements-analysis.txt`.

```sh
python3 -m pip install -r requirements-analysis.txt
npm run check
npm run test:numerical
npm run reproduce:bulk
```

`npm run reproduce:bulk` downloads missing checksum-pinned public inputs and then verifies **all three OH-0002 analyses without overwriting their recorded execution provenance**. With cached inputs, `npm run verify:bulk` runs offline. Use a full Git clone containing all three public freeze commits; a source ZIP or incomplete shallow checkout cannot satisfy the historical freeze checks. The [tool guide](tools/README.md) lists the commits and acquisition details.

`npm run verify:ratio` verifies the fourth, explicitly post-outcome diagnostic using its archived Git-backed inputs. The [fresh-input reproduction workflow](docs/reproduction.md) passed in [run 48980446026](https://github.com/streamentry/OpenHypothesis/actions/runs/48980446026) at commit `c421ee8`: all four source files began absent, their downloaded bytes matched the frozen hashes, all four verifiers passed, and all 195 tracked files and 16 recorded analysis artifacts remained unchanged. The [downloaded verification record and artifact provenance](docs/verification/2026-12-12-fresh-inputs-success/artifact-provenance.json) are preserved. The annotation used its original URL on the first attempt; this run did not exercise the official mirror. This is reproduction by project automation, not by an outside researcher. The larger supplementary-workbook audit has its own [acquisition and verification instructions](research/analyses/OH-0002/measurement-audit/report.md) and is not part of that hosted run.

For the two GSE314817 records, `npm run reproduce:descriptive` acquires a missing pinned source and verifies the preserved integer stop; `npm run verify:fractional` checks the amended result offline from that cache. The dedicated [fresh-input run 49058255906](https://github.com/streamentry/OpenHypothesis/actions/runs/49058255906/attempts/1) passed at `2a806da3deca147c477cf410e097473592150f74`: the input began absent, both verifiers passed, and all 12 scientific records, all 255 tracked files and Git index state remained unchanged. The [downloaded verification and artifact provenance](docs/verification/2026-12-13-gse314817-fresh-inputs/artifact-provenance.json) preserve the actual evidence; see the [dedicated guide](docs/reproduction-gse314817.md).

The test commands check software and research-record structure. They do not establish a biological conclusion, and CI's synthetic numerical tests do not replace real-data reproduction.

### Versioned research releases

**Published:** [v0.3.0](https://github.com/streamentry/OpenHypothesis/releases/tag/v0.3.0), an experimental research prerelease at commit [`907978a`](https://github.com/streamentry/OpenHypothesis/commit/907978a14ea2057943c5645cc127711d1e490ba8), published **13 December 2026 at 09:58:34 Asia/Ho_Chi_Minh (02:58:34 UTC)**. Its exact [main CI](https://github.com/streamentry/OpenHypothesis/actions/runs/49059026977), [publisher run](https://github.com/streamentry/OpenHypothesis/actions/runs/49059071625), tag target and published prerelease object were observed. The [durable release record](docs/verification/2026-12-13-v0.3.0-release.json) preserves the evidence. The [release notes](release-notes-v0.3.0.md) retain the GSE314817 input stop, separate 14-fit descriptive result, source limitations and earlier contrary/inconclusive outcomes. All seven public scientific freezes remain in release ancestry; scientific records remain drafts.

The additional [fresh-input run 49059026959](https://github.com/streamentry/OpenHypothesis/actions/runs/49059026959/attempts/1) verified both GSE314817 records at that exact released commit. Its initially absent source matched the frozen size/hash; all 12 scientific records, 260 tracked files and Git index state remained unchanged. The [downloaded artifact and Git-object comparison](docs/verification/2026-12-13-v0.3.0-gse314817-fresh-inputs/artifact-provenance.json) preserve this separate observation. The earlier fresh-input and live-site snapshots keep their original commits and timestamps.

**Earlier release:** [v0.2.0](https://github.com/streamentry/OpenHypothesis/releases/tag/v0.2.0), an experimental research prerelease at commit [`6f89305`](https://github.com/streamentry/OpenHypothesis/commit/6f89305418bbad8c2cd9677d22d2237cf71bdf08). Its exact [main CI](https://github.com/streamentry/OpenHypothesis/actions/runs/48981199404), [publisher run](https://github.com/streamentry/OpenHypothesis/actions/runs/48981239502), tag target and published prerelease object were verified on 12 December 2026. The [durable release record](docs/verification/2026-12-12-v0.2.0-release.json) preserves that evidence.

The release adds the two bounded follow-ups, full canonical report pages, preserved fresh-runner verification and verified live hosting. Its [notes](release-notes-v0.2.0.md) retain the original negative/inconclusive results and unresolved source semantics. All five original protocol commits remain reachable through the release's history. [v0.1.0](https://github.com/streamentry/OpenHypothesis/releases/tag/v0.1.0) remains unchanged, and scientific records remain drafts.

The [release workflow](.github/workflows/release.yml) can publish an experimental GitHub prerelease after **Research checks** succeeds on the exact current `main` commit and a reviewed [release manifest](release-manifest.json) explicitly sets `ready: true`. It preserves existing tags/releases and appends source-SHA and CI provenance. Follow the [release guide](docs/releasing.md); workflow availability alone is not evidence that a release has been published.

### Research website

The static Astro site reads the canonical research and methodology Markdown directly. It includes hypothesis, literature and full analysis-report pages, the original analysis figures, explicit evidence roles and statuses, primary-source links, feeds, structured metadata, and machine-readable hypothesis and analysis indexes. The original report, two later diagnostic/audit reports, GSE314817 input-stop report and separately amended count-estimate report are five distinct draft pages. The input-stop page retains zero fits; the amended page shows all 14 fixed estimates and the descriptive figure with explicit collection-cohort limitations.

```sh
npm ci --prefix website
npm run dev --prefix website
```

**Live:** [streamentry.github.io/OpenHypothesis](https://streamentry.github.io/OpenHypothesis/). On **13 December 2026**, [Pages run 49058255884](https://github.com/streamentry/OpenHypothesis/actions/runs/49058255884) deployed `2a806da3deca147c477cf410e097473592150f74`. Direct HTTPS checks verified **15 HTML pages, 27 resources and four byte-identical figures**. All five analysis reports remain draft/noindex and outside the sitemap. The [new verification record](docs/verification/2026-12-13-live-pages.json) preserves exact run/job and response evidence; the [12 December snapshot](docs/verification/2026-12-12-live-pages.json) remains unchanged.

The website requires Node.js 22.23.4 or newer; CI uses Node.js 24. Preview builds default to `noindex`. The [Pages workflow](.github/workflows/pages.yml) publishes successful main-branch builds automatically. See [website setup](website/README.md) and [deployment instructions](docs/deployment.md). Public availability is distinct from human scientific review and biological validation.

The original project brief below remains the long-term direction. Its proposed architecture and unchecked items are not claims of completed implementation.

---

## 1. Project Brief

### Vision
Accelerate the rate of useful biological discovery by treating AI as a rigorous research partner rather than a search engine. Focus on the highest-leverage stage of science: clear mechanistic understanding and well-formed hypotheses that others can test.

### Mission
Produce and publicly release:
- Mechanistic literature syntheses
- Novel or refined hypotheses with explicit assumptions and falsification criteria
- Computational analyses of public datasets
- Open tools that help other researchers work faster

All work remains independent, transparent, and designed to be useful to labs that *can* run wet-lab, animal, and human studies.

### Core Principles
1. **Falsifiability first** — Every major claim must include clear ways it can be proven wrong.
2. **Mechanistic over correlational** — Prefer explanations of *how* something works over associations.
3. **Public by default** — Preprints, detailed notes, and code are released early.
4. **AI as collaborator, not oracle** — Models are used for critique, alternative generation, literature mapping, and structured reasoning. Human judgment remains final.
5. **No overclaiming** — Computational and literature work is clearly labeled as such. Biological validation is required for medical claims.

### Primary Focus Areas
- Cellular and molecular mechanisms of aging
- Pathways linked to major age-related diseases (neurodegeneration, metabolic dysfunction, cellular senescence, mitochondrial decline, etc.)
- Re-analysis of existing high-value public datasets
- Identification of neglected or contradictory findings in the literature

### What This Project Is Not
- A clinical or therapeutic development program
- A wet lab
- A source of medical advice
- A claim that AI alone can replace experimental biology

### Success Metrics (12–24 months)
- High-quality public hypotheses or literature maps that are cited or tested by others
- Open tools or analysis pipelines adopted by researchers
- Clear documentation of reasoning chains that others can audit and improve
- Growing body of work that demonstrates independent + AI research can move the needle on prioritization in biology

---

## 2. Repository Structure

Recommended monorepo layout (can be adjusted as the project grows):

```text
openhypothesis/
├── README.md
├── LICENSE                    # MIT software; CC BY 4.0 research/documentation prose
├── CITATION.cff
├── CONTRIBUTING.md
│
├── research/                  # Core intellectual work
│   ├── hypotheses/            # Individual hypothesis documents
│   │   ├── YYYY-MM-DD-short-title.md
│   │   └── ...
│   ├── literature/            # Structured literature syntheses & maps
│   ├── analyses/              # Dataset re-analyses, computational results
│   ├── notes/                 # Working notes, critiques, dead ends
│   └── templates/
│       ├── hypothesis-template.md
│       └── literature-map-template.md
│
├── tools/                     # Code and scripts
│   ├── literature-agents/
│   ├── data-pipelines/
│   ├── analysis-notebooks/
│   └── shared/
│
├── data/                      # Public or derived datasets (with clear provenance)
│   ├── raw/
│   ├── processed/
│   └── README.md              # Data sources and licenses
│
├── website/                   # Astro public site (see section 3)
│   └── ...
│
├── docs/                      # Project-level documentation
│   ├── methodology.md
│   ├── ai-collaboration-protocol.md
│   └── roadmap.md
│
└── archive/                   # Completed or superseded work
```

### Key Conventions
- Every hypothesis file starts with YAML frontmatter (status, date, confidence, related pathways, falsification criteria).
- Dead ends and negative results are kept and marked clearly — they have value.
- All AI-assisted reasoning is documented (prompts, model versions, key critique rounds) in an appendix or linked note when the claim is important.
- Prefer plain Markdown + simple diagrams (Mermaid) over heavy tooling.

---

## 3. Public-Facing Site (Astro + SEO + GEO)

### Purpose of the Site
Serve as the clean, citable, public face of the project. Optimized for:
- Traditional search engines (Google, etc.)
- Generative engines and AI assistants (Perplexity, ChatGPT, Claude, Gemini, etc.) — **GEO**
- Researchers who want to quickly understand and cite the work

### Recommended Astro Stack
- **Framework**: Astro (content-focused, excellent performance and SEO defaults)
- **Content**: Markdown / MDX with Content Collections
- **Styling**: Minimal, fast (Tailwind or pure CSS)
- **Deployment**: Cloudflare Pages, Vercel, or Netlify
- **Domain**: Prefer a clean project domain (e.g. `openhypothesis.org` or similar)

### Suggested Astro Project Structure

```text
website/
├── public/
│   ├── favicon.svg
│   ├── og-default.png
│   └── robots.txt
├── src/
│   ├── content/
│   │   ├── config.ts
│   │   ├── hypotheses/
│   │   ├── literature/
│   │   └── pages/              # Static pages as content if desired
│   ├── components/
│   │   ├── BaseHead.astro
│   │   ├── Header.astro
│   │   ├── Footer.astro
│   │   ├── HypothesisCard.astro
│   │   └── Prose.astro
│   ├── layouts/
│   │   ├── BaseLayout.astro
│   │   ├── HypothesisLayout.astro
│   │   └── ArticleLayout.astro
│   ├── pages/
│   │   ├── index.astro
│   │   ├── hypotheses/
│   │   │   ├── index.astro
│   │   │   └── [...slug].astro
│   │   ├── literature/
│   │   ├── about.astro
│   │   ├── methodology.astro
│   │   └── rss.xml.js
│   ├── styles/
│   └── consts.ts
├── astro.config.mjs
└── package.json
```

### Core Pages
- **Home** — Clear one-sentence description + latest work + principles
- **Hypotheses** — Index + individual hypothesis pages
- **Literature Maps** — Structured syntheses
- **Methodology** — How AI is used, standards of evidence, limitations
- **About** — Project purpose, independence statement, contact
- **RSS / Atom** — For researchers who follow feeds

### SEO Requirements
- Unique, descriptive `<title>` and meta description on every page
- Canonical URLs
- Open Graph + Twitter cards with proper images
- Semantic HTML (`article`, `header`, `time`, etc.)
- Fast Core Web Vitals (Astro helps significantly)
- XML sitemap + `robots.txt`
- Structured data (JSON-LD) for Articles / ScholarlyArticle where appropriate
- Clear publication and update dates

### GEO (Generative Engine Optimization) Practices
Generative engines reward clarity, structure, and authority signals. Apply these:

1. **Answer-first writing**  
   Start key pages and hypotheses with a plain-language summary of the claim or finding.

2. **Explicit structure**  
   Use clear headings, bullet points, tables, and definition lists. AI systems extract these well.

3. **State assumptions and limitations openly**  
   Models and retrieval systems favor sources that acknowledge uncertainty.

4. **Consistent entity language**  
   Use the same names for pathways, genes, and concepts across pages.

5. **Machine-readable summaries**  
   Consider a short JSON or YAML block (or HTML data attributes) that restates the core claim, confidence, and falsification criteria.

6. **Cite primary sources heavily**  
   Link to original papers. Generative systems treat well-cited pages as higher quality.

7. **Avoid fluff and marketing language**  
   Neutral, precise scientific tone performs better for both SEO and GEO.

8. **Version and date everything**  
   Show last-updated dates prominently. Stale content is down-weighted.

### Content Guidelines for Public Pages
- Hypothesis pages should contain:
  - One-paragraph plain summary
  - Core claim
  - Key supporting evidence
  - Explicit assumptions
  - Falsification / critical experiments
  - Related work
  - Status (active / under review / superseded)
- Keep the writing tight. Prefer clarity over length.
- Every public claim should be traceable back to notes or analysis in the repository.

### Technical SEO/GEO Checklist (Astro)
- [x] `BaseHead.astro` handles title, description, OG, Twitter, canonical, JSON-LD
- [x] Content Collections with strict schemas (the canonical records use `date` and `updated`)
- [x] Automatic sitemap generation with draft-aware inclusion
- [x] RSS feed with publication/update metadata and explicit draft status
- [x] System fonts and minimal JavaScript
- [x] Proper `lang` and heading hierarchy
- [x] Semantic markup, keyboard navigation and responsive layouts; manual accessibility review remains valuable

---

## 4. Next Evidence-Producing Steps

1. Invite independent reproduction through the published [run instructions](docs/reproduction.md) and [reproduction-report form](https://github.com/streamentry/OpenHypothesis/issues/new?template=reproduction-report.yml). The project's own fresh-runner verification is complete; outside reproduction remains unobserved.
2. Obtain human domain review of the estimands, source handling and interpretation before promoting any scientific record from draft.
3. Resolve the documented [GEO / Table S1 processing conflict](research/analyses/OH-0002/measurement-audit/report.md) using producer code or a documented count representation, or obtain a compatible independent raw-count cohort under a new frozen plan. The full-matrix identity and additional same-cohort fits do not close that gate.
4. Keep the [verified public site](https://streamentry.github.io/OpenHypothesis/) and immutable releases aligned with the canonical research records; preserve draft labels and inspect actual deployment outcomes.
5. Record outside reproduction, corrections and demonstrated research use in the [monthly log](research/notes/2026-12-research-log.md). Those outcomes, rather than more documents or passing tests, determine longer-term usefulness.

---

## License and citation

Original software is licensed under [MIT](LICENSES/MIT.txt). Original research and documentation prose is licensed under [CC BY 4.0](LICENSES/CC-BY-4.0.txt). These scopes are complementary; third-party papers, datasets and media retain their own terms. See [licensing and attribution](docs/licensing.md) and [CITATION.cff](CITATION.cff).

The [operational release checklist](docs/release-checklist.md) distinguishes an auditable computational release from the project's longer-term goals of outside use, citation and experimental testing.

## Critique, reproduce, or govern
- **Challenge a hypothesis or estimand:** Open a [Scientific Critique](https://github.com/streamentry/OpenHypothesis/issues/new?template=scientific-critique.yml).
- **Report an independent run:** Open a [Reproduction Report](https://github.com/streamentry/OpenHypothesis/issues/new?template=reproduction-report.yml).
- **Design & safety boundaries:** [DESIGN.md](DESIGN.md) · [SECURITY.md](SECURITY.md) · [CONTRIBUTING.md](CONTRIBUTING.md) · [AGENTS.md](AGENTS.md).

---

*This document is the living project brief for OpenHypothesis. Update it as the scope and methods evolve.*
