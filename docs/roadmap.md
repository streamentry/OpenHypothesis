# Roadmap

## Milestone 0 — research foundation

- [x] Repository research workflow, templates and editorial rubric proposed.
- [x] One explicitly draft replication/refinement proposal with a public dataset.
- [x] Small decomposition calculation and synthetic checks.
- [x] Implement explicit [software/prose licensing scopes](licensing.md), attribution guidance and citation metadata.
- [ ] Record human scientific editorial review before promoting research drafts to reviewed status.

## Milestone 1 — executed, auditable research cycle

- [x] Execute a metadata-only audit; record source/checksum/license information, sample identities, assay coverage and cell annotations without looking at Cd38 values.
- [x] Preserve the original protocol and publish the infeasibility decision: only two old liver mouse identifiers per assay and additional cell-count/identity limitations.
- [x] Implement and test point decomposition and conservative mouse-level uncertainty tools with explicit design gates.
- [x] Verify primary-source overlap and corrections; label OH-0001 as a refinement/audit candidate.
- [x] Execute the separately scoped OH-0002 bulk-RNA path under the project owner's instruction to continue; retain OH-0001's criteria and stop decision.
- [x] Preserve the **35-sample original normalization failure**, the separately frozen **33-sample post-QC exploratory inconclusive result**, and the **45-sample measurement-provisional contrary result** as distinct records in the [OH-0002 report](../research/analyses/OH-0002/report.md).
- [x] Record public freezes, source checksums, complete outputs, a separate AI numerical audit and offline verification; provide `npm run reproduce:bulk` to acquire inputs and verify all three without overwriting parent execution records.
- [x] Execute a separately frozen [relative-expression diagnostic](../research/analyses/OH-0002/normalization-robustness/report.md) on the same 45 animals. Retain its post-outcome role, negative primary contrast, 48 negative sensitivity slopes, and two sensitivity intervals that include zero. Separately verify all 49 fits without importing the project fitting engine.
- [x] Execute a complete [Table S1 / GEO representation audit](../research/analyses/OH-0002/measurement-audit/report.md): direct identity passes all 2,331,450 cells; the proposed log mapping fails. Preserve the caption conflict and original provisional measurement labels.
- [x] Establish whether an unlogged median-ratio count model reproduces the complete deposit. The [frozen calculation](../research/analyses/OH-0002/count-scale/report.md) passes all 2,331,450 cells. The separate exact check proves uniqueness only under the declared model and bounds. This narrows the measurement issue without identifying the original pipeline.
- [ ] Resolve GSE291420's exact export/normalization provenance or obtain a compatible independent count cohort with adequate design metadata. GSE314817's supplied count estimates do not separate age from collection cohort; directional agreement or disagreement does not close this gate.
- [x] Link all 45 GSE291420 samples to public sequencing runs and record representation-specific file sizes, provider checksums and a bounded acquisition candidate in the [raw-source audit](../research/notes/2026-12-13-gse291420-raw-source-feasibility.md). No raw-read reconstruction has been executed.
- [x] Identify 51 distinct male liver animals and a documented count input in GSE314817. Retain its age/collection-day confounding and prepare a [separately scoped descriptive plan](../research/analyses/OH-0002/gse314817-descriptive/plan.md). This does not pass the stricter independent-cohort screen.
- [x] Execute and independently check the [GSE314817 v1 input stop](../research/analyses/OH-0002/gse314817-descriptive/report.md): the first fractional selected value violates the frozen integer gate, before normalization or any fit. Retain all 14 unavailable model records and the failed strict cohort screen; this is not general scientific unusability.
- [x] Publish a separate [pre-target count-estimate amendment](../research/analyses/OH-0002/gse314817-fractional-descriptive/plan.md) and execute its unchanged 14-fit family: all coefficients are descriptively positive. Exact source/aggregate accounting passes; retain age/collection confounding, unknown upstream assignment settings, the original v1 stop and the earlier cohort's opposite direction.
- [ ] Obtain human domain feedback and document whether it changes the estimand, interpretation or next experiment.

The two open items above need the project owner. The [17 December Owner Decision Packet](decisions/2026-12-17-owner-decision-packet.md) lists the three choices that unblock them.

The [PR #5 cohort screen and Owner Decision Packet](../research/analyses/OH-0001/cohort-screen.md) remain a historical record of the earlier decision point: no eligible OH-0001 cohort was verified in those rounds. The later bulk work answers a different question; it neither rescues that cell-decomposition design nor leaves the OH-0002 execution decision pending.

OH-0001 remains **draft / analysis infeasible**. OH-0002 also remains editorially **draft**. Its GSE291420 result contradicts only the narrow positive conditional prediction on supplied values; the unadjusted age interval crosses zero and the normalization conflict remains unresolved. The later GSE314817 description has positive directions across all 14 fixed fits, while age and collection cohort remain inseparable. The opposite directions are preserved without pooling. No result establishes a macrophage mechanism, causal aging effect or human-health claim.

## Milestone 2 — versioned distribution and site readiness

- [x] Build a minimal Astro website using canonical repository Markdown as the source of truth.
- [x] Add hypothesis/literature indexes and detail pages, methodology, about, RSS, sitemap, canonical links, structured metadata and a JSON index.
- [x] Render five canonical analysis reports directly, with distinct evidence roles and checksum-verified figures, preserving the original report and input stops without redistributing source matrices.
- [x] Keep draft pages visibly labeled and excluded from search indexing; display the separate analysis outcome prominently.
- [x] Add locked dependencies, automated builds and generated-page/link/configuration checks.
- [x] Add a [GitHub prerelease workflow](releasing.md) gated on an explicit ready manifest, successful main CI and the exact current tested SHA, with no existing-tag or release overwrite.
- [x] Add a [Pages deployment workflow](deployment.md) with separate build, permission and configuration gates.
- [x] Publish and verify [v0.1.0](https://github.com/streamentry/OpenHypothesis/releases/tag/v0.1.0) at `eb0f91b`, after [successful main CI](https://github.com/streamentry/OpenHypothesis/actions/runs/48965287649) and [publisher completion](https://github.com/streamentry/OpenHypothesis/actions/runs/48965322672).
- [x] Add a [main-only fresh-input reproduction workflow](reproduction.md), with checksum-pinned acquisition, all four analysis/diagnostic verifications, and compact integrity records.
- [x] Inspect [successful hosted fresh-input run 48980446026](https://github.com/streamentry/OpenHypothesis/actions/runs/48980446026) at `c421ee8` and preserve its [source/commit/artifact evidence](verification/2026-12-12-fresh-inputs-success/artifact-provenance.json) beyond the temporary Actions artifact lifetime. All four downloaded sources matched their pins, all four verifiers passed, and 195 tracked files/16 analysis artifacts were unchanged. The supplementary-workbook audit remains a separate verification path.
- [x] Publish and verify [v0.2.0](https://github.com/streamentry/OpenHypothesis/releases/tag/v0.2.0) at `6f89305` after [exact main CI](https://github.com/streamentry/OpenHypothesis/actions/runs/48981199404) and [publisher success](https://github.com/streamentry/OpenHypothesis/actions/runs/48981239502); retain the [release proof](verification/2026-12-12-v0.2.0-release.json), all five original freeze commits in release ancestry, and the unchanged v0.1.0 tag and notes.
- [x] Verify the actual [public Pages site](https://streamentry.github.io/OpenHypothesis/): [deployment run 48979324721](https://github.com/streamentry/OpenHypothesis/actions/runs/48979324721) succeeded for `2927aa1`; all 13 live pages, discovery files and three original figures passed direct HTTPS checks. Preserve the [point-in-time verification record](verification/2026-12-12-live-pages.json), including draft/noindex and feedback-link checks.

- [x] Observe and archive [GSE314817 fresh-input run 49058255906](verification/2026-12-13-gse314817-fresh-inputs/artifact-provenance.json): both preserved records reproduce from an initially absent checksum-pinned source; all 12 scientific records, 255 tracked files and Git index remain unchanged at `2a806da3deca147c477cf410e097473592150f74`.
- [x] Verify the expanded [15-page live site](verification/2026-12-13-live-pages.json) at the same revision: 27 resources, all four canonical figure hashes, and five separate draft/noindex report pages.
- [x] Publish and verify [v0.3.0](https://github.com/streamentry/OpenHypothesis/releases/tag/v0.3.0) at `907978a14ea2057943c5645cc127711d1e490ba8`, after [exact main CI](https://github.com/streamentry/OpenHypothesis/actions/runs/49059026977) and [publisher success](https://github.com/streamentry/OpenHypothesis/actions/runs/49059071625). Preserve the [release proof](verification/2026-12-13-v0.3.0-release.json), seven freeze ancestors, unchanged earlier tags and the [additional exact-tag fresh-input verification](verification/2026-12-13-v0.3.0-gse314817-fresh-inputs/artifact-provenance.json), which retained all 12 scientific artifacts, 260 tracked files and Git index state.

## Milestone 3 — scale only after feedback

- [ ] Obtain an external reproduction or concrete methodological correction and link the evidence.
- [ ] Document whether an independent researcher uses a tool, changes a research decision or tests a prediction.
- [ ] Choose the next narrow question from that feedback and a verified overlap search; avoid expanding the hypothesis list before resolving consequential data/provenance gaps.
- [ ] Continue the [monthly research log](../research/notes/2026-12-research-log.md), including failed gates, contrary results and stopped ideas.

Success is reproducible, appropriately scoped work that others can critique or use, not document count. Stop scaling if provenance or review quality deteriorates.
