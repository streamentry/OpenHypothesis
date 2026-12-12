# OpenHypothesis Design System (`DESIGN.md`)

> **Aesthetic Direction:** *Botanical Lab Notebook & Archival Monograph* — calm, paper-first scientific clarity where falsifiers, stopped analyses, and raw evidence provenance are immediately scannable without visual noise.

---

## 1. Visual Identity & Surfaces

OpenHypothesis is an independent biology and aging research notebook. Its UI must feel like a high-trust archival journal—never a SaaS marketing site, dashboard, or AI-hype portal.

| Token | Value | Role |
| :--- | :--- | :--- |
| `--paper` | `#faf9f5` | Primary page canvas (warm archival rag paper) |
| `--surface-card` | `#fffefa` | Record cards and structured evidence containers |
| `--tint` | `#edf1e9` | Metric bands, neutral badges, and tag pills |
| `--footer-bg` | `#f0f2eb` | Grounded footer surface |
| `--ink` | `#17312e` | Primary headings, body copy, and primary CTA fill |
| `--muted` | `#52625d` | Secondary metadata, labels, and captions |
| `--green` | `#255b45` | Accent links, eyebrows, active borders, and icon strokes |
| `--line` | `#d5ddd5` | Hairline rules and card borders (`1px solid`) |
| `--warning` | `#855013` | Feasibility stops, caveats, and draft warnings |
| `--warning-bg` | `#fcf2df` | Soft amber callout background for stopped/infeasible analyses |

**Strict visual rules:**
- Light mode archival palette only; zero neon gradients, glassmorphism, or decorative drop shadows.
- Zero client-side JavaScript required to read any page.
- Draft records and feasibility stops must remain **visually prominent** (amber warning badge + icon), never hidden in footnotes.

---

## 2. Typography

- **Display & Section Headings (`h1`, `h2`):** `Georgia, "Times New Roman", serif`, regular weight (`400`), tight tracking (`-0.025em` to `-0.045em`), `text-wrap: balance`.
- **Body & UI Chrome:** `ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif`, `1rem / 1.7`.
- **Identifiers & Audit Markers:** `ui-monospace, monospace` for hypothesis IDs (`OH-0001`, `OH-0002`), commit hashes, accession numbers (`GSE132040`), and section markers.

---

## 3. Icon-First Scannability & Copy Budget

Scientific rigor lives inside canonical Markdown reports; **UI chrome must stay crisp, visual, and scannable**.

### Icon Grammar (`website/src/components/Icon.astro`)
- Inline 16–18px stroke SVGs (`fill="none"`, `stroke="currentColor"`, `stroke-width="1.75"`, `stroke-linecap="round"`, `stroke-linejoin="round"`, `aria-hidden="true"`).
- Always pair icons with a 1–3 word label (never icon-only navigation).

| Icon | Semantic Meaning |
| :--- | :--- |
| `flask` | Working hypothesis / empirical question |
| `book` | Literature / primary-source evidence map |
| `compass` | Methodology & frozen protocols |
| `info` | About & project governance |
| `alert` | Analysis infeasible / feasibility stop / caveat |
| `check` | Verified check / audit trail |
| `scale` | Uncertainty & competing explanations |
| `clock` | Last updated timestamp |
| `rss` | Atom/RSS feed |
| `arrow-right` | Primary navigation action |

### Copy Budget
- **Navigation links:** 1 word + 16px icon.
- **Hero lede:** ≤ 18 words.
- **Metric labels:** 2–3 words + icon + large numeral.
- **Card caveats:** 1 short sentence (≤ 12 words) with `alert` icon.
- **Principle items:** 2–3 word title + icon + 1 sentence (≤ 14 words).

---

## 4. Accessibility & Verification

- WCAG 2.2 AA contrast on all paper/tint/amber surfaces; visible `3px solid #9a5a15` focus ring with `5px` offset.
- Skip link at page top; semantic landmarks (`header`, `nav`, `main`, `aside`, `footer`).
- All decorative icons use `aria-hidden="true"`.
- Verify after any UI change:
  - Repo checks: `npm run check`
  - Website checks (when `website/node_modules` is installed): `npm run check --prefix website && npm test --prefix website`
