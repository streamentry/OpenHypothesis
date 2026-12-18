# Computational tools

## Reproduce the three executed bulk analyses

Use a full Git clone, **Python 3.12.16** and the numerical dependencies pinned in [requirements-analysis.txt](../requirements-analysis.txt). The archived repeat and later ratio verifiers include the Python patch in their strict provenance identity; a different patch fails that check even if the science agrees. Node.js 20+ runs the repository command aliases and standard-library JavaScript tools.

```sh
python3 -m pip install -r requirements-analysis.txt
npm run test:numerical
npm run reproduce:bulk
```

`reproduce:bulk` first runs `tools/acquire_bulk_inputs.py --download`, which fills the ignored raw-data caches and validates the four pinned source files (about 73 MB total). It then runs `npm run verify:bulk`, reproducing all three numerical records and checking their recorded provenance and artifacts. **Acquisition does not overwrite published outputs or parent execution records.** With all inputs already cached, run:

```sh
npm run verify:bulk
```

The verification stage is offline and does not rewrite results. Re-running the original analysis in writing mode would change its execution record, which the exploratory follow-up deliberately pins. Use the acquisition-plus-verification command for reproduction instead.

| Runner / record | Preserved outcome | Evidence role |
| --- | --- | --- |
| [bulk_analysis.py](bulk_analysis.py), [original outputs](../research/analyses/OH-0002/results.json) | **Analysis infeasible**, n=35 | The median-ratio reference-gene gate failed. No primary regression or sensitivity coefficients were fitted. |
| [bulk_qc_followup.py](bulk_qc_followup.py), [follow-up outputs](../research/analyses/OH-0002/qc-followup/results.json) | **Inconclusive**, n=33 | Explicitly post-QC exploratory; separately frozen before fitting its coefficients, after parent QC and external outcome information were known. |
| [bulk_replication.py](bulk_replication.py), [repeat outputs](../research/analyses/OH-0002/replication/results.json) | **Contradiction on supplied values**, n=45 | Measurement-provisional directional repeat. The adjusted primary interval is negative; the unadjusted interval crosses zero. Raw-count confirmation remains unresolved. |

The [combined report](../research/analyses/OH-0002/report.md) explains interpretation and limitations. The original [format amendment](../research/analyses/OH-0002/format-amendment-v1.1.md) preserves the initial schema stop and documents the supplied gene-symbol format, external annotation and exclusions. The [follow-up](../research/analyses/OH-0002/qc-followup/plan.md) and [repeat](../research/analyses/OH-0002/replication/plan.md) each have separate plans, configurations and execution records. A successful verification means the recorded result is reproducible, including an infeasible or contrary result; it does not mean the hypothesis is supported.

### Required Git history

The runners compare checked-in plans/configurations/sample maps against public freeze commits. A source ZIP has no Git object history and cannot perform these checks. A fresh clone must contain these commits:

| Public commit | Role |
| --- | --- |
| [d2a07ec2faa20723569a8ae203528f542f7f07ee](https://github.com/streamentry/OpenHypothesis/commit/d2a07ec2faa20723569a8ae203528f542f7f07ee) | Original OH-0002 freeze |
| [88a4963790d38248f6a6a28fcc98f2a1833873ce](https://github.com/streamentry/OpenHypothesis/commit/88a4963790d38248f6a6a28fcc98f2a1833873ce) | Format amendment and separate GSE291420 protocol freeze |
| [f84049c17ef6e4d6b3365cc8f8346544575e7924](https://github.com/streamentry/OpenHypothesis/commit/f84049c17ef6e4d6b3365cc8f8346544575e7924) | Post-QC exploratory follow-up freeze |

Clone without `--depth`. If an existing checkout is shallow, obtain its full history with `git fetch --unshallow origin`. Fetch any missing pinned public commit from `origin` before verification; do not disable the freeze checks. The exact three verification invocations, including the original format-amendment argument, are maintained in [package.json](../package.json).

The Python tests use synthetic values and independent numerical calculations to exercise normalization, HC3 intervals, sample/identifier gates, complete sensitivity families, decision priority, source integrity and read-only verification. Real-data reproduction uses the separately recorded source inputs and outputs. CI's numerical tests do not download or validate a biological result by themselves.

## Fixed relative-expression diagnostic

The [ratio diagnostic](../research/analyses/OH-0002/normalization-robustness/report.md) uses the same 45 archived GSE291420 animals. It is explicitly exploratory after prior outcomes and answers a different question from the earlier learned-marker regression. Its main contrast is `log2(Cd38) - 0.5*log2(Adgre1) - 0.5*log2(Csf1r)`, with no pseudocount. The public freeze is [`b9ccd7e403fb959ef98b46ecda00e93aa4750de0`](https://github.com/streamentry/OpenHypothesis/commit/b9ccd7e403fb959ef98b46ecda00e93aa4750de0).

```sh
npm run verify:ratio
```

This offline command checks the freeze, the five archived parent inputs against release `eb0f91bf9b45605fee83a203913a65fc9c9589b5`, the unchanged shared code, all 49 fixed fits and the original execution sidecar. It does not download a new dataset or overwrite records. The [separate numerical review](../research/notes/2026-12-12-OH-0002-ratio-diagnostic-review.md) independently reconstructs every real coefficient, covariance and interval. The negative primary interval and negative sensitivity slopes do not mean every sensitivity interval excludes zero; read the report's Csf1r-only and younger-cohort results.

The [fresh-input reproduction workflow and wrapper](../docs/reproduction.md) verify the three original analyses and this diagnostic together, record source/commit/tracked-file integrity, and publish only a compact verification artifact. A real workflow outcome must be inspected before declaring hosted reproduction; synthetic checks alone do not establish it.

## Complete supplementary-representation audit

The [Table S1 / GEO report](../research/analyses/OH-0002/measurement-audit/report.md) compares all 2,331,450 cells under exactly two publicly frozen mappings. Its source-acquisition and replay commands are documented there. Public freeze [`3fea35cf7cb3ea3f6ef819b8af4ce4264e6bdbb4`](https://github.com/streamentry/OpenHypothesis/commit/3fea35cf7cb3ea3f6ef819b8af4ce4264e6bdbb4) must be present in the full clone.

The original [standard-library engine](gse291420_measurement_audit.py) checks exact hashes and identifiers, rejects missing/text/formula/date/error cells, streams the complete liver worksheet, and preserves both passing and failed mapping summaries. It refuses to overwrite saved outputs. A strict replay includes the original runtime identity. The separate [portable verifier](verify_gse291420_measurement_audit.py) ignores only Python-version equality while requiring exact scientific output and pinned source/code/freeze identity:

```sh
python3 tools/verify_gse291420_measurement_audit.py \
  --freeze-commit 3fea35cf7cb3ea3f6ef819b8af4ce4264e6bdbb4
```

Only aggregate results and per-sample error counts are published, with the 143 MB workbook remaining in the ignored source cache. Direct identity passes at the fixed tolerance; the proposed logarithmic mapping fails. This establishes representation equivalence with an unresolved caption conflict, not the original processing pipeline or a new biological replication. The ordinary four-analysis reproduction wrapper does not include this larger source audit.

## GSE314817: preserved integer stop and separate fractional description

The [original v1 plan](../research/analyses/OH-0002/gse314817-descriptive/plan.md) was frozen at [`9a854fd62ae933a5846ab63b960d0c0c3d4b9ce2`](https://github.com/streamentry/OpenHypothesis/commit/9a854fd62ae933a5846ab63b960d0c0c3d4b9ce2) before expression-row access. Its [recorded result](../research/analyses/OH-0002/gse314817-descriptive/report.md) is an integer-input stop: after five complete rows, the positive fractional token `6530.978` failed the frozen rule. **Zero models were fitted.** Successful v1 verification must reproduce this stop and all 14 unavailable model slots; it is not an age-association result.

The [separate fractional-count v1.1 plan](../research/analyses/OH-0002/gse314817-fractional-descriptive/plan.md), frozen at [`05374881d05ae0d975b42ea3a2dc2743aaaee014`](https://github.com/streamentry/OpenHypothesis/commit/05374881d05ae0d975b42ea3a2dc2743aaaee014), accepts finite nonnegative decimal count estimates with exact aggregation and checked binary64 conversion. It retains the same 51 mapped animals, normalization, two models and six whole-age-cohort deletions. Its [saved result](../research/analyses/OH-0002/gse314817-fractional-descriptive/results.json) is `uniformly_positive_descriptive_direction`, with all 14 fixed fits estimable. The amendment was frozen after the input stop and before further target access; it preserves the original v1 engine and six stop artifacts at [`80e67b37c98980dc21baa283159faf229eb22cd3`](https://github.com/streamentry/OpenHypothesis/commit/80e67b37c98980dc21baa283159faf229eb22cd3).

Use **Python 3.12.16**, the pinned numerical dependencies, and a full clone containing all three commits above. Both checks use the same ignored source cache, `data/raw/GSE314817/GSE314817_mouse_raw_counts_wo_muscle.txt.gz`: **80,287,289 bytes**, SHA-256 **`8ce8d807e0bf76afc740a5459e2f473c33ca49bc5e7ea5c2bae6cf3658e0c338`**. An existing mismatched cache is rejected.

| Command | Source access | Record verified |
| --- | --- | --- |
| `npm run verify:descriptive` | Existing cache, offline | Preserved v1 integer stop |
| `npm run reproduce:descriptive` | May acquire the pinned source if absent | Preserved v1 integer stop |
| `npm run verify:fractional` | Existing cache, offline | Separate fractional v1.1 record |
| `npm run reproduce:fractional` | May acquire the pinned source if absent | Separate fractional v1.1 record |

All four commands preserve scientific outputs and original execution provenance. The stricter cohort screen remains failed; age and collection day are inseparable. Neither record supplies confidence intervals, p-values, causal-age identification, a macrophage-abundance measurement or confirmatory evidence. Deletion ranges are sensitivity summaries, not confidence intervals, and v1.1 is not another cohort.

For both verifications plus a compact source/commit/integrity record, use a clean checkout with the wrapper, engines and all scientific artifacts committed, and choose a **new directory outside the checkout**:

```sh
python3 tools/reproduce_gse314817.py \
  --output-dir /tmp/gse314817-reproduction-record
```

The wrapper invokes v1 with `--verify --download`, then v1.1 with offline `--verify` using the same cache. It records the two exit codes, exact source and history identities, before/after hashes of all 12 scientific artifacts, and whole tracked-file integrity. It writes only `verification.json` and `verification.md` to the external record directory. Add `--require-empty-cache` in a fresh checkout to reject reuse of the expected source file.

The [separate hosted workflow and reproduction guide](../docs/reproduction-gse314817.md) use the same wrapper from a fresh runner and upload only those two compact record files. A hosted success must be observed and its record inspected before claiming fresh hosted reproduction; the earlier four-analysis workflow and historical success do not include GSE314817. CI separately discovers both numerical-review test directories with `-p 'test_*.py'`; those suites use synthetic inputs only.

## Reproduce the executed metadata audit

The OH-0001 metadata feasibility audit remains a separate standard-library-only task. Python 3.10+ is sufficient for its script; CI uses Python 3.12. It does not read expression matrices, and the later OH-0002 analyses do not change its original stop decision.

```sh
python3 tools/tms_metadata.py --download
python3 -m unittest discover -s tools -p '*_test.py' -v
```

This fetches the two official GEO metadata files listed in [the source manifest](../data/manifests/oh-0001.json), verifies their exact byte counts and SHA-256 hashes, and reproduces [metadata-audit.json](../research/analyses/OH-0001/metadata-audit.json). The cache is under ignored `data/raw/OH-0001/`. Omit `--download` to require already cached inputs. The output is deterministic. A changed source file is rejected and requires a documented provenance update.

The audit retains every deposited liver mouse-ID record, including zero annotated macrophages and pooled/ambiguous identities. It counts the exact `Kupffer cell` annotation without substituting a broader myeloid label. Read the [feasibility report](../research/analyses/OH-0001/feasibility.md) for what these observations do and do not establish.

The CLI exits successfully when an audit executes, even if the cohort is infeasible. Check the result's `status`; a successful program execution is not an eligible study. Run `npm run check` for the complete offline Node, metadata and record checks.

## Node analysis tools

Requires Node.js 20+; no third-party dependencies. All tests use **synthetic data**. Passing tests does not establish validity of the biological hypothesis.

```sh
npm test
node tools/decompose.mjs path/to/mice.json
node tools/inference.mjs path/to/analysis-input.json
```

## Point decomposition

`decompose.mjs` takes a JSON array with exactly one object per independent mouse:

| Field | Meaning |
| --- | --- |
| `mouseId` | Unique nonempty identifier, without surrounding whitespace |
| `group` | `young` or `old` |
| `totalCells` | Positive safe integer count of all eligible recovered cells |
| `macrophageCells` | Nonnegative safe integer count, no greater than `totalCells` |
| `meanExpression` | Finite nonnegative mean of linear normalized Cd38 RNA expression within the macrophages |

All eligible mice must be included under the upstream plan. A zero-macrophage mouse has `meanExpression: null`; a conditional mean cannot be invented for it. The point-estimate CLI rejects any mouse below 20 macrophages or either group below four mice. These thresholds are feasibility floors, not power guarantees.

Let each mouse have fraction `p`, conditional expression mean `m`, and contribution `q = p*m`. The tool gives equal weight to each mouse and separates the difference in mean `q` into abundance, expression, and between-mouse covariance components. The returned `margin` is `abundance - abs(expression) - abs(covariance)`; `residual` diagnoses numerical agreement with the exact sum identity. The `expression` component can include changes in macrophage subtypes and should not be called within-cell induction without further evidence.

The implementation validates finite inputs and outputs, rejects duplicate IDs, and avoids overflow from simply averaging large finite values. The exported `componentsFromGroups` function is a numerical primitive for validated resamples and deletion diagnostics. It deliberately permits repeated objects in bootstrap samples and does not enforce biological eligibility; it is not the study entry point.

## Prospective, design-gated uncertainty

`inference.mjs` implements the proposed mouse-level bootstrap for an eligible future cohort. **It is not evidence that OH-0001's candidate dataset is eligible.** The current dataset decision is recorded in [the feasibility report](../research/analyses/OH-0001/feasibility.md); the prospective specification is in [the analysis plan](../research/analyses/OH-0001/plan.md).

The input object contains four sections:

```json
{
  "rows": [],
  "options": { "resamples": 10000, "seed": 20261212 },
  "design": {
    "planRef": "path/to/a-frozen-pre-outcome-plan",
    "allEligibleMiceIncluded": false,
    "linearNormalizationVerified": false,
    "labelsIndependentOfCd38": false,
    "metadataVerified": false,
    "biologicalReplicatesVerified": false
  },
  "sensitivities": {}
}
```

This is a schema illustration, **not an executable study**. The flags intentionally start false. They are assertions supplied by the analyst, not facts that this program can independently establish. Verify and document each before setting it true. The `planRef` must identify the prospectively fixed plan. Unique sample names alone do not prove independent mice, especially for pooled samples.

Each row additionally requires:

| Field | Accepted value / interpretation |
| --- | --- |
| `ageMonths` | `3` for young, `24` for old |
| `tissue` | `liver` |
| `assay` | `droplet` or `facs`; one assay per execution |
| `sex` | `female` or `male` from verified metadata |
| `batch` | Verified, nonempty batch label; an unknown placeholder is insufficient |

### Necessary eligibility conditions

The program keeps every record. It blocks inference for fewer than four independent mice per group, any mouse below 20 macrophages, missing or incompatible metadata, mixed assays, missing design attestations, or fewer than two mice per age/sex stratum. It also requires the same sex proportions in both age groups, batch overlap across age within each sex, and equal batch proportions within sex across age. A balanced single-sex study can pass, with conclusions restricted to that sex. These are conservative implementation restrictions for a future frozen design; they do not relax or retrospectively rescue the original cohort.

This implementation preserves the original **equal-mouse** estimand. Stratified resampling does not adjust age-group sex imbalance. If that estimand is unsuitable, freeze an explicit alternative in a new plan and implement it separately; do not quietly change weights until a desired result appears. The batch checks are necessary checks on a declared design, not a full confounding analysis.

When ineligible, output has `status: "descriptive-only"`, `classification: "inconclusive"`, reasons in `gate.issues`, and no bootstrap intervals. A descriptive point estimate is returned only when both groups exist, conditional means are defined, and assays are not pooled. No macrophage-negative mouse is silently dropped to create an estimate. The inference CLI returns exit code **2** for an ineligible design, **1** for malformed input or a numerical error, and **0** when intervals are computed; exit 0 does not mean support.

### Bootstrap and deletion diagnostics

The defaults are 10,000 resamples and unsigned 32-bit seed 20261212. A deterministic Mulberry32 generator selects **mice with replacement within each age/sex stratum**. Each selected mouse contributes its entire fraction/expression pair, and the same resample supplies every component. This is not cell-level pseudoreplication or matching a young mouse to an old mouse. Stable mouse-ID ordering makes results invariant to input row order. Sample counts and observed stratum proportions are preserved in each draw.

The primary total and margin each receive a two-sided **97.5% percentile interval**, using linear interpolation between order statistics (type 7). The nominal Bonferroni joint coverage target is 95%. Abundance, expression, and covariance receive separately labeled exploratory 95% intervals. Returned diagnostics include completed resample count, constant endpoints, and the maximum absolute decomposition residual. All components use the same draws; separate component intervals should not be added as if independent.

The resample override must be an integer from 1,000 to 100,000, and the seed must be an unsigned 32-bit integer. Any departure from the frozen primary defaults requires a documented amendment or an exploratory label.

Leave-one-mouse-out estimates show which observation is influential. They retain equal weights among the remaining mice and may change sex proportions; they are an **influence diagnostic**, not a new eligible study, a sex-adjusted reanalysis, or another hypothesis test. The tool does not rerun confidence intervals for every deletion. Any deletion that makes total or margin nonpositive blocks support.

### Interpretation and sensitivity evidence

The four external sensitivity records are `cellRecoveryAndDepth`, `alternateLabelMapping`, `withinMacrophagePseudobulk`, and `alternateNormalization`. Each has this shape:

```json
{
  "status": "not-run",
  "artifact": null
}
```

A completed record uses `passed` or `failed` and a nonempty `artifact` reference. The program does not verify the content or existence of that artifact; the analyst must provide auditable evidence. The inference engine does not perform these analyses itself.

- **Support:** both primary lower bounds are positive, every deletion retains the positive predictions, every external sensitivity is recorded as passed with an artifact, and the design gate passes.
- **Contradiction:** the total upper bound is nonpositive or the margin upper bound is negative, conditional on the supplied design evidence. Pending external sensitivities remain visible; a failed sensitivity blocks classification.
- **Inconclusive:** otherwise, including any blocked gate, a failed sensitivity, a degenerate primary bootstrap distribution, or incomplete support requirements.

The two-sided percentile bootstrap is approximate. Small cohorts, few mice in strata, and the nonsmooth absolute-value margin may make the intervals poorly calibrated. Four mice per arm and two per stratum do not establish adequate power or coverage. A constant primary bootstrap endpoint is conservatively labeled inconclusive instead of treating a zero-width interval as certainty. A reported support/contradiction concerns captured-cell RNA contributions only; it does not establish causation, enzyme activity, NAD concentration, human biology, or therapeutic value.

### Programmatic API

```js
import { decompose } from "./tools/decompose.mjs";
import { assessEligibility, infer } from "./tools/inference.mjs";

const gate = assessEligibility(mouseRows, designEvidence);
const point = decompose(mouseRows); // Throws if the primary sample/cell floors fail.
const report = infer(mouseRows, {
  resamples: 10000,
  seed: 20261212,
  design: designEvidence,
  sensitivities: sensitivityEvidence,
});
```

The tests cover exact identities, covariance, finite arithmetic, biological unit weighting, invalid inputs, deterministic and paired resampling, the 4-young/2-old failure case, confounding/imbalance gates, pending sensitivity evidence, influence diagnostics, and actual CLI exit behavior. Every passing/contradicting example is explicitly synthetic.

## GSE291420 count-scale reconstruction

A [post-outcome measurement diagnostic](../research/analyses/OH-0002/count-scale/report.md) checks the complete archived liver file against one specific normalization model. Use a full Git checkout containing [the public freeze](https://github.com/streamentry/OpenHypothesis/commit/e62601d5bdb6ce289aa16a90e2141f16371ebd71) and Python 3.12.16. No packages are required.

```sh
python3 tools/gse291420_count_scale.py --verify --download
python3 tools/certify_gse291420_scale.py
```

The first command acquires the pinned compressed GEO file only when missing. Omit `--download` for offline replay. The second independently checks the decimal source, candidate hash, all normalization inequalities, run metadata and the premises of the [conditional uniqueness proof](../research/analyses/OH-0002/count-scale/uniqueness.md) with exact arithmetic. Both preserve the recorded outputs. Use `--cache DIRECTORY` for the first and `--source FILE.gz` for the second to use an existing download. A pass says nothing about the producer's actual choice of inputs. Report any discrepancy with the revision, operating system and Python version.
