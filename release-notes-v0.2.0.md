# OpenHypothesis v0.2.0 — experimental research draft

This release adds two bounded follow-ups, complete public report pages, a verified live website and an actual fresh-input reproduction run. It preserves the original infeasibility, inconclusive and measurement-provisional contrary results. All scientific records remain **editorial drafts**; no human scientific review, outside researcher reproduction, biological validation or DOI is claimed.

## New research and its limits

| Work | Observed result | Evidence role |
| --- | --- | --- |
| Fixed relative-expression diagnostic | In the same 45 GSE291420 animals, the age coefficient for `log2(Cd38) − 0.5 log2(Adgre1) − 0.5 log2(Csf1r)` is **−0.385238 per 12 months**, with HC3 95% interval **[−0.705998, −0.064478]**. All 48 prespecified sensitivity slopes are negative; the Csf1r-only and age-3–20 intervals include zero. | Publicly frozen after the parent outcome was known; exploratory, with a different estimand and no new cohort. A separate high-precision implementation checked all 49 fits. |
| Complete GEO liver matrix / Table S1 liver-sheet audit | All **2,331,450 cells** (51,810 genes × 45 liver samples) pass the fixed direct-identity tolerance. **879,141 cells** fail the sole additional proposed mapping, `Table S1 = log2(1 + GEO)`. | A separately frozen two-mapping comparison, not a new age-association analysis or a search over alternative transforms. A separate code path reproduced all cells and 90 per-column summaries. Other organ sheets were not compared. |

The [ratio report](https://github.com/streamentry/OpenHypothesis/blob/v0.2.0/research/analyses/OH-0002/normalization-robustness/report.md) and [representation-audit report](https://github.com/streamentry/OpenHypothesis/blob/v0.2.0/research/analyses/OH-0002/measurement-audit/report.md) include exact source pins, freeze commits, execution provenance, full outputs and computational review notes.

**The source semantics remain unresolved.** The supplied matrix and supplementary table agree numerically, while the source descriptions disagree about processing. Both files could already share an upstream log transform. Rejecting an additional `log2(1 + GEO)` mapping does not prove that the table caption is wrong or that either file contains raw counts. Common multiplicative scaling of the supplied values cancels in the ratio; unknown nonlinear processing need not. If those values were already logged, that ratio would describe logged values rather than underlying transcript abundance.

The new diagnostic does not establish macrophage abundance, cell-intrinsic induction, protein activity, NAD biology or causality. It does not replace the original learned-marker regression or establish an unconditional Cd38 decline.

## Original outcomes retained

- **OH-0001:** metadata gate fails with only two old mouse identifiers per assay, below the four-per-arm minimum. No expression analysis was performed.
- **OH-0002 original cohort:** 35 samples stop at normalization because only 10 reference genes are positive in every library, below the frozen minimum of 1,000. No primary regression was fitted.
- **Separate post-QC follow-up:** 33 samples, explicitly exploratory after the original failure, remain **inconclusive**. Both primary age intervals include zero.
- **GSE291420 supplied-value repeat:** 45 animals, **contradiction of the narrow positive adjusted prediction on supplied values**, with the unadjusted interval including zero. The result remains measurement provisional and is not verified raw-count replication.

The [original report](https://github.com/streamentry/OpenHypothesis/blob/v0.2.0/research/analyses/OH-0002/report.md), frozen engines, numerical outputs and original execution records are unchanged. The [v0.1.0 release](https://github.com/streamentry/OpenHypothesis/releases/tag/v0.1.0), tag and original release notes remain available.

## Actual fresh-input reproduction

[Published-data reproduction run 48980446026](https://github.com/streamentry/OpenHypothesis/actions/runs/48980446026), attempt 1, succeeded at commit `c421ee8a9cd37527e41c92ce9954f3fdb1325697` on 12 December 2026. All four required public source files began absent; all downloaded sizes and SHA-256 hashes matched the frozen definitions. The original analysis, supplied-value repeat, exploratory follow-up and ratio diagnostic verifiers all passed. All **195 tracked files** and **16 result/execution/CSV artifacts** remained unchanged.

The exact downloaded [verification JSON](https://github.com/streamentry/OpenHypothesis/blob/v0.2.0/docs/verification/2026-12-12-fresh-inputs-success/verification.json), [summary](https://github.com/streamentry/OpenHypothesis/blob/v0.2.0/docs/verification/2026-12-12-fresh-inputs-success/verification.md) and [artifact provenance](https://github.com/streamentry/OpenHypothesis/blob/v0.2.0/docs/verification/2026-12-12-fresh-inputs-success/artifact-provenance.json) are preserved beyond Actions' temporary artifact lifetime. The original 4,418-byte archive has SHA-256 `9066c28b6eea7dfe1912bfe9016f3b38b7424dd9dfb75208f816e3aa1ef00612`.

Two previous hosted attempts failed before analysis when a connection was refused during annotation acquisition; their records remain preserved. A scoped transport fallback permits the original URL twice and then EMBL-EBI's official Globus URL only after specified transient errors, without changing source pins. **The successful hosted run used the original annotation URL on its first attempt.** The mirror's byte identity was checked locally; this run does not establish hosted use of that mirror or the cause of the earlier failures.

This is computational reproduction by project automation. The ratio verifier reads archived derived values; it is not another raw-data extraction. The larger supplementary-workbook audit has a separate locally executed verification and independent code-path comparison; it is **not included** in this four-verifier hosted run.

## Reproduce the published package

Use Node.js 24 and **Python 3.12.16**, including that patch version. A full Git clone is necessary because verification checks public historical freeze commits.

The release history retains the five original protocol commits as ancestors of the reviewed candidate tree. Their identities and dates are unchanged; this repairs the archival dependency created by earlier squash merges without changing the scientific files. Reproduction no longer depends on retaining temporary research branches. The additional history does not make post-outcome diagnostics confirmatory.

```sh
git clone https://github.com/streamentry/OpenHypothesis.git
cd OpenHypothesis
git checkout v0.2.0
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements-analysis.txt
npm run check
npm run test:numerical
python3 tools/reproduce_release.py --require-empty-cache --output-dir /tmp/openhypothesis-v0.2.0-verification
```

Choose a new output directory and a fresh checkout without the four cached inputs for `--require-empty-cache`. With an existing valid cache, omit that flag; its presence will be recorded. The wrapper never overwrites the published scientific provenance. The [reproduction guide](https://github.com/streamentry/OpenHypothesis/blob/v0.2.0/docs/reproduction.md) documents the expected outcomes, error gates and supplementary-audit boundary. The publisher appends this release candidate's exact successful main CI and source SHA separately; the observed fresh-input run above is tied to its own recorded source commit.

## Public access and reuse

The site is live at **https://streamentry.github.io/OpenHypothesis/**. [Pages run 48979324721](https://github.com/streamentry/OpenHypothesis/actions/runs/48979324721) deployed `2927aa1`; direct HTTPS checks verified 24 same-origin URLs in total, including 13 HTML pages, discovery files and three byte-identical report figures. The [point-in-time proof](https://github.com/streamentry/OpenHypothesis/blob/v0.2.0/docs/verification/2026-12-12-live-pages.json) records the deployed revision and checks. The site follows successful `main` builds, while this release remains an immutable source snapshot.

Three full canonical reports are now available as separate pages with their own evidence roles. Draft pages retain visible labels and `noindex`, and remain outside the sitemap. JSON and RSS discovery preserve their draft status. Scientific critique and reproduction forms provide public feedback paths. HTTP/content verification does not imply browser visual or assistive-technology review.

The package retains MIT licensing for original software and CC BY 4.0 for original research/documentation prose, with third-party inputs under their own terms. No raw matrix or supplementary workbook is redistributed in the release.

## What remains open

The next consequential scientific gate is producer-level normalization/export provenance or a compatible independently documented raw-count cohort under a new frozen plan. More fits to the same unresolved values cannot close that gate. Human domain review, independent researcher reproduction, demonstrated adoption, citations and experiments that distinguish competing mechanisms remain unobserved. These external outcomes define the project's longer-term mission.
