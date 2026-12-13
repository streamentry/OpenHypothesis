# OpenHypothesis v0.3.0 — an independently collected cohort, with design limits preserved

This experimental research draft adds a complete descriptive analysis of 51 male liver animals in GSE314817, a preserved failed input assumption, exact fractional-count handling, source-provenance audits and a separate reproducible report page. Scientific records remain editorial drafts. The release does not claim human scientific review, biological confirmation or outside adoption.

## Main finding

All **14 fixed age coefficients are positive** in the separately amended GSE314817 analysis: two full-cohort models and twelve whole-age-cohort deletion fits. The full-cohort coefficient is **0.494486** before marker adjustment and **0.143190** after Adgre1/Csf1r adjustment, per 12 months on the transformed scale. The six deletion coefficients range from **0.287511 to 0.752579** and **0.078619 to 0.222122**, respectively.

**Age and collection cohort cannot be separated.** These are descriptive coefficients and observed sensitivity ranges, with no confidence intervals, p-values, causal-age claims or confirmatory status. Their positive direction differs from the earlier GSE291420 negative marker-adjusted result, which retains unresolved normalization provenance. Both results, and the earlier inconclusive and infeasible analyses, remain intact. No pooled result is presented.

Read the [complete amended report](https://github.com/streamentry/OpenHypothesis/blob/main/research/analyses/OH-0002/gse314817-fractional-descriptive/report.md), [fixed protocol](https://github.com/streamentry/OpenHypothesis/blob/main/research/analyses/OH-0002/gse314817-fractional-descriptive/protocol.json), and [full numerical records](https://github.com/streamentry/OpenHypothesis/blob/main/research/analyses/OH-0002/gse314817-fractional-descriptive/results.json).

## Preserved failure and public amendment

The original GSE314817 v1 execution stopped on the non-target token `6530.978` under its frozen exact-integer rule. It fitted zero models. That [report and execution](https://github.com/streamentry/OpenHypothesis/blob/main/research/analyses/OH-0002/gse314817-descriptive/report.md) are unchanged.

Primary vendor documentation and author methods/code justified accepting supplied fractional count estimates under a **separate pre-target amendment**, publicly frozen at `05374881d05ae0d975b42ea3a2dc2743aaaee014`. The prior five source rows and failed non-target token were disclosed. The amendment changed the numeric representation while preserving the animals, targets, normalization, models, deletion family, thresholds and classifier. It is not another cohort relative to v1.

Exact arithmetic accounts for **25,113 source rows × 51 selected libraries**, producing **24,480 symbols** with exact conservation of all library totals. All source, aggregate and total conversions remain within the fixed relative-error tolerance. Exact upstream read-assignment settings and unique feature-export identities are still unverified.

## Reusable outputs

- A separate fractional-count engine with exact aggregation, exact availability comparisons and checked binary64 conversion, preserving the original engine and every original output.
- A separate rational-arithmetic and QR review implementation, synthetic boundary checks, recorded numerical review and read-only replay commands.
- All 14 fixed fits, seven normalization records, source multiplicities and exact totals, per-animal derived values, a descriptive figure and its provenance.
- Five canonical draft report pages, each retaining its own evidence role. The original input-stop page remains visible beside the amended report.
- A dedicated main-only fresh-input reproduction workflow that verifies both GSE314817 executions from the single checksum-pinned public source and records artifact integrity.
- A complete metadata-level map of the 45 GSE291420 samples to public sequencing runs, file-size and source checks, a bounded representation clarification and a prepared producer question. No raw-read reconstruction or outside author contact is represented as completed.

## Reproduction

Use a full Git clone, Python **3.12.16** and the versions in `requirements-analysis.txt`:

```sh
python3 -m pip install -r requirements-analysis.txt
npm run reproduce:descriptive
npm run verify:fractional
```

The first command pair downloads a missing GSE314817 cache, verifies its pinned size and SHA-256 before promotion or parsing, then reproduces the preserved v1 stop. The fractional verifier reuses that cache. `npm run reproduce:fractional` can acquire a missing cache directly; offline variants never request a download. Verification preserves recorded outputs and rejects changed provenance. The [dedicated reproduction guide](https://github.com/streamentry/OpenHypothesis/blob/main/docs/reproduction-gse314817.md) explains the hosted integrity record.

Validation evidence and the exact hosted reproduction/deployment records will be linked in the release-ready revision. Workflow availability or synthetic test success alone is not a claim of fresh-source reproduction.

## Remaining scientific and project gates

The GSE291420 producer/export recipe, GSE314817 collection-cohort confounding, exact upstream assignment settings, human domain review, outside reproduction and documented researcher use remain unresolved. Multiple AI roles and project automation are computational checks. They do not establish independent biological evidence, clinical utility or completion of the project's long-term mission.

Existing v0.1.0 and v0.2.0 releases, protocol freezes and scientific outputs remain unchanged. Normal merge history retains the newly published freezes as auditable ancestors of this package.
