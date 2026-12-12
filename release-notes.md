# OpenHypothesis v0.1.0 — experimental research draft

This first operational package demonstrates an auditable public-data research cycle: primary-source review, falsifiable hypotheses, public protocol freezes, actual computational analysis, preserved failures, explicitly exploratory follow-up, independent AI implementation review and reproducible outputs. Scientific records remain **drafts**. This release does not establish a validated biological mechanism, human peer review, outside adoption or experimental confirmation.

## Research delivered

| Work | Observed result |
| --- | --- |
| OH-0001, liver CD38 composition proposal | The planned 3- versus 24-month single-cell analysis is infeasible: only two old mouse identifiers per assay, below the original four-per-arm floor. The stop and source overlap remain documented. |
| OH-0002, original GSE132040 cohort | The 35-animal analysis stops at normalization: 10 all-positive reference genes versus the frozen 1,000-gene minimum. No original age coefficient is estimated. |
| OH-0002, separate post-QC follow-up | Explicitly exploratory analysis of 33 higher-depth libraries is inconclusive. The adjusted age estimate is −0.0591 per 12 months, 97.5% interval [−0.2353, 0.1170]. All 78 sensitivity fits are estimable; their intervals include zero. |
| OH-0002, independent GSE291420 supplied-value repeat | The adjusted estimate is −0.4057, 97.5% interval [−0.7643, −0.0471], contradicting the narrow positive prediction on supplied values. The unadjusted interval crosses zero. All 94 sensitivity estimates are negative, but the export's normalization provenance remains unresolved. |

The [complete OH-0002 report](https://github.com/streamentry/OpenHypothesis/blob/v0.1.0/research/analyses/OH-0002/report.md) includes results, figures, source checksums, uncertainty, protocol history and reproduction instructions. Coefficients describe the stated `log2(1 + value)` scale, not exact fold changes. The two cohorts are not pooled. Marker adjustment does not measure macrophage abundance or establish a causal pathway.

The original failed analysis is preserved unchanged. The identifier-only amendment and the later exploratory follow-up have separate public freezes and disclosure of the information already seen. The independent supplied-value result is always labeled **measurement provisional**; it is not presented as verified raw-count replication.

## Reusable components

- Research templates, an evidence hierarchy, explicit review gates, an AI collaboration protocol and correction/contribution instructions.
- Source and metadata audits that distinguish animals, pooled identifiers, biological samples and cells.
- Conservative decomposition/inference tools, strict count and identifier validation, median-ratio normalization, HC3 uncertainty, fixed sensitivity families and fail-closed classifications.
- Separate analysis runners and machine-readable results, per-sample derived values, full coefficient/covariance exports, execution provenance and deterministic figures.
- A static Astro research site with draft-aware indexing, supporting-source links, RSS and JSON discovery, explicit computational outcomes and no client-side application JavaScript requirement.
- Pinned CI actions, numerical tests, website verification, an opt-in GitHub Pages workflow and an experimental-prerelease workflow that releases only the successful current main commit and never moves an existing version tag.
- MIT software licensing, CC BY 4.0 original prose/figures, complete license texts and citation metadata. Third-party papers and datasets retain their own terms.

## Verification and reproduction

An independent AI reviewer reconstructed all **176 estimable fits** across the two executed analyses with a separate numerical implementation and checked the original quality stop. The [review record](https://github.com/streamentry/OpenHypothesis/blob/v0.1.0/research/notes/OH-0002-code-review.md) gives exact discrepancies, fixes and limits. This is implementation review rather than human scientific peer review.

The numerical dependencies are pinned. A full Git clone is required because the verifier checks the original public protocol commits; a source archive alone lacks that history. Use Python 3.12 and Node.js 24, then:

```sh
git clone https://github.com/streamentry/OpenHypothesis.git
cd OpenHypothesis
git checkout v0.1.0
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements-analysis.txt
npm run reproduce:bulk
npm run check
npm run test:numerical
```

The input helper downloads four checksum-pinned files into ignored caches without rewriting the recorded execution history. `npm run verify:bulk` performs the same three verifications offline when inputs are cached. The website has its own locked dependency install, type/content checks, tests and preview/public-subpath build verification. Synthetic tests check software behavior; they do not validate biology. The publisher appends the actual successful CI run and exact source commit to these notes.

## Remaining boundaries

GSE132040 has age-related housing/diet differences and incomplete technical/cage information. GSE291420 has unresolved export normalization and incomplete cluster/batch metadata. Both cohorts are observational male-mouse samples. These limitations constrain interpretation even when the arithmetic is reproducible.

GitHub Pages is **deployment-ready**, with [activation instructions](https://github.com/streamentry/OpenHypothesis/blob/v0.1.0/docs/deployment.md). A successful research release does not enable Pages or prove a public website is live. No DOI is claimed.

The next useful scientific evidence is verified measurement provenance or raw counts for the independent export, followed by a new frozen analysis; or an independent cohort with direct cell-composition measurements and sufficient animal-level metadata. External reproduction, corrections, research use and experiments are the next mission milestones. They cannot be supplied by more favorable AI scores or passing builds.
