# Roadmap

## Milestone 0 — research foundation
- [x] Repository research workflow, templates and editorial rubric proposed.
- [x] One explicitly draft replication/refinement proposal with a public dataset.
- [x] Small decomposition calculation and synthetic checks.
- [ ] Maintainer review; formal adoption of license and editorial policy.

## Milestone 1 — first auditable result
- [x] Execute a metadata-only audit; record source/checksum/license information, sample identities, assay coverage and cell annotations without looking at Cd38 values.
- [x] Preserve the original protocol and publish the infeasibility decision: only two old liver mouse identifiers per assay and additional cell-count/identity limitations.
- [x] Implement and test point decomposition and conservative mouse-level uncertainty tools with explicit design gates.
- [x] Verify primary-source overlap and corrections; label OH-0001 as a refinement/audit candidate.
- [ ] Identify an eligible independent cohort, or write a separately dated question with a justified estimand. Do not lower OH-0001's criteria to obtain a result.
  - Rounds 1–2 screen (2026-12-12): TMS has no in-atlas rescue; 6 external studies ineligible (including direct NCBI GEO SOFT audit of GSE280513: 2 vs 2 male mice), 1 unresolved without public GEO link (Lin 2024). Owner Decision Packet ready in [cohort screen](../research/analyses/OH-0001/cohort-screen.md).
- [ ] Freeze a feasible protocol, implement raw-count extraction, execute and publish all outcomes and limitations, and solicit domain feedback.
- [ ] Compare with an independent dataset where compatible.

OH-0001 remains **draft / analysis infeasible**. A successful metadata audit and synthetic software tests do not make the biological prediction supported, contradicted or validated.

## Milestone 2 — public site
- [x] Build a minimal Astro website using canonical repository Markdown as the source of truth.
- [x] Add hypothesis/literature indexes and detail pages, methodology, about, RSS, sitemap, canonical links, structured metadata and a JSON index.
- [x] Keep draft pages visibly labeled and excluded from search indexing; display the separate analysis outcome prominently.
- [x] Add locked dependencies, automated builds and generated-page/link/configuration checks.
- [ ] Choose and configure the production hostname and hosting; verify the deployed site. The built site is not a claim of deployment.

## Milestone 3 — scale only after feedback
- [ ] Identify three neglected, testable questions with verified overlap searches.
- [ ] Reuse the pipeline and publish a monthly research log, including rejected ideas.
- [ ] Ask independent researchers whether findings change an actual research decision.

Success is reproducible, appropriately scoped work that others can critique or use, not document count. Stop scaling if provenance or review quality deteriorates.
