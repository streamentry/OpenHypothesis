# OpenHypothesis

> An independent research project using AI as a core collaborator to generate, stress-test, and openly publish high-quality mechanistic hypotheses in biology and aging.

## Current work — 12 December 2026

The research foundation is implemented. The first real-data task was a metadata feasibility audit of **OH-0001**, the proposed liver CD38 decomposition. **The planned 3-month versus 24-month analysis is infeasible under its original eligibility criteria:** each assay has only two old mouse identifiers, below the minimum of four. No gene-expression result has been produced. This is a documented stop decision, not a falsification of the biological hypothesis.

**OH-0002 is a separate, prospectively specified bulk RNA analysis:** 35 adult male liver source records across ages 3–27 months in GSE132040. Its [frozen plan](research/analyses/OH-0002/plan.md) tests an age association before and after two macrophage-marker covariates, with explicit uncertainty and sensitivity rules. [Metadata provenance](research/analyses/OH-0002/feasibility.md) exposes housing/diet confounding and incomplete technical-batch information. No cell-composition or causal interpretation is claimed. The [independent-cohort screen](research/notes/2026-12-12-independent-cohort-screen.md) records why three candidates do not currently provide usable independent replication.

| Record | What it provides |
| --- | --- |
| [OH-0001 hypothesis](research/hypotheses/2026-12-12-cd38-macrophage-composition.md) | Draft prediction, rival explanations and explicit falsifiers |
| [Executed feasibility audit](research/analyses/OH-0001/feasibility.md) | Actual sample counts, pooled-identity and cell-recovery limitations |
| [Source audit](research/notes/OH-0001-source-audit.md) | Verified prior overlap, correction notice and access limitations |
| [Evidence map](research/literature/2026-12-12-cd38-evidence-map.md) | Primary-source claims with boundaries and competing observations |
| [Analysis plan](research/analyses/OH-0001/plan.md) | Original stop rules, version history and prospective inference constraints |
| [Tools](tools/README.md) | Reproducible metadata audit and tested decomposition/inference commands |
| [Roadmap](docs/roadmap.md) | Completed work and remaining scientific milestones |

### Run the checks

Requires Node.js 20+ and Python 3.12+. The research tools use only their standard libraries.

```sh
npm run check
```

This runs Node tests, validates hypothesis metadata, and tests the metadata audit. CI runs the same checks. Synthetic tests validate software behavior; they do not validate a biological hypothesis. Follow the [tool documentation](tools/README.md) to reproduce the real metadata audit.

### Research website

The static Astro site reads the canonical research and methodology Markdown directly. It includes hypothesis and literature pages, explicit research/analysis statuses, primary-source links, feeds, structured metadata and a machine-readable hypothesis index.

```sh
npm ci --prefix website
npm run dev --prefix website
```

The website requires Node.js 22.23.4 or newer; CI uses Node.js 24. Preview builds default to `noindex`. Configure the real deployment origin and optional base path when building for a host; see [website setup](website/README.md). No custom domain or production deployment is claimed by the repository build.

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
├── LICENSE                    # Prefer MIT or CC-BY-4.0 for research outputs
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

## 4. Immediate Next Steps

1. Finalize project name and domain.
2. Initialize the repository with the structure above.
3. Write the first methodology document (`docs/methodology.md` + `docs/ai-collaboration-protocol.md`).
4. Create the hypothesis template and publish the first 1–2 working hypotheses.
5. Stand up a minimal Astro site that can already host hypotheses and the project brief.
6. Establish a simple public update cadence (e.g., monthly research log).

---

## License and citation

Original software is licensed under [MIT](LICENSES/MIT.txt). Original research and documentation prose is licensed under [CC BY 4.0](LICENSES/CC-BY-4.0.txt). These scopes are complementary; third-party papers, datasets and media retain their own terms. See [licensing and attribution](docs/licensing.md) and [CITATION.cff](CITATION.cff).

The [operational release checklist](docs/release-checklist.md) distinguishes an auditable computational release from the project's longer-term goals of outside use, citation and experimental testing.

---

*This document is the living project brief for OpenHypothesis. Update it as the scope and methods evolve.*
