# Owner Decision Packet — 17 December 2026

**Status:** draft for the project owner. **Prepared by:** an unattended scheduled AI run. **Scope:** Milestone 1's two open items in [roadmap.md](../roadmap.md). No message was sent, no data was downloaded, and no analysis or protocol changed.

## Update on 18 December 2026

The owner approved the exact producer question. The first posting attempt received HTTP 403 from the GitHub integration. See the [request and delivery status](../../research/notes/2026-12-13-gse291420-provenance-request.md) before acting. The new [count-scale construction](../../research/analyses/OH-0002/count-scale/report.md) narrows the interpretation using the existing public deposit. It does not verify the producer or require the proposed raw-read pilot. The choices below record the earlier decision point.

## Why this exists

Every remaining Milestone 1 item now needs a person to act. The research log's 13 December decision says no new analysis or process document is needed to extend the completed v0.3.0 cycle. More agent work on the same cohorts would add review load without new evidence. Each decision below takes under five minutes and moves real work forward.

## Decision 1 — send the prepared producer question?

- **Decision needed:** post the already drafted, unchanged question to the author-linked code repository's issue tracker: yes or no.
- **Evidence:** [provenance request](../../research/notes/2026-12-13-gse291420-provenance-request.md) (exact title, body, destination and stopping rule); [log-range clarification](../../research/notes/2026-12-13-gse291420-log-range-clarification.md); [raw-source audit](../../research/notes/2026-12-13-gse291420-raw-source-feasibility.md). The raw-source audit names the producer/export code as "the smallest decisive next evidence". The request asks about data interpretation and does not claim the paper is wrong.
- **Original recommendation:** the owner could post it personally. The owner has since authorized the exact text. The earlier attribution of a blanket contact ban to this repository’s AGENTS.md was incorrect.
- **If deferred:** the GSE291420 normalization gate stays open, and the 45-sample result stays `measurement_provisional`.
- **Action:** open the request file, copy the "Exact proposed issue title" and "Exact proposed issue body" sections, and post them as an issue on the destination named there. Then record the URL and date in the request file.

## Decision 2 — who gives human domain feedback?

- **Decision needed:** name one person with mouse aging, liver or macrophage biology experience to read the OH-0002 report and say whether the estimand, interpretation or next experiment should change.
- **Evidence:** [OH-0002 report](../../research/analyses/OH-0002/report.md); the roadmap's open M1 item "Obtain human domain feedback". The research log (13 December) records the latest reasoned editorial assessment as 16/20 with no human approval, so nothing can move from `draft` to `reviewed` without this.
- **Recommended default:** ask one reviewer for three answers: (1) is the estimand sensible, (2) which of the opposite-direction cohort results do you trust more and why, (3) which measurement would separate cell composition from cell-intrinsic change? Record the reply verbatim (with permission) in a dated note under `research/notes/`.
- **If deferred:** the project stays at software and computational evidence only. The roadmap's later items (choosing the next narrow question) also wait.

## Decision 3 — authorize the one-run raw-read technical pilot?

- **Decision needed:** allow an agent to freeze and run a bounded technical check on one archived run, yes or no.
- **What it is:** the "bounded technical option" in the [raw-source manifest](../../data/manifests/2026-12-13-gse291420-raw-source-feasibility.json) (`candidate_next_step`): publicly freeze a plan, acquire run `SRR32614114` (the first sample in the frozen map, chosen before any read metadata), verify size, provider checksum and local SHA-256, and run global format and read QC only. No target gene or age result decides anything.
- **What it would not do:** it would not reconstruct the authors' normalization, would not count as a new cohort and would not close the provenance gate. Any later quantification must be called a newly declared quantification.
- **Recommended default:** defer until Decision 1 has a reply or about four weeks pass without one. If the authors supply the export code, this pilot may not be needed at all.
- **If approved:** an agent prepares the freeze as a separate PR for review before any download. Storage on the owner's Mac was about 82 GiB free on 17 December 2026; reference, index and intermediate footprints are still unmeasured.

## Not decisions here

- No milestone is declared, and no record changes from `draft`.
- No licence, privacy, charter or outcome definition changes.
