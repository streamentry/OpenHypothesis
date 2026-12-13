# Reproduce the preserved GSE314817 checks from one fresh input

The [GSE314817 reproduction workflow](../.github/workflows/reproduce-gse314817.yml) verifies two separate records using the same checksum-pinned source: the original v1 integer-input stop and the separately frozen fractional-count v1.1 description. The [wrapper](../tools/reproduce_gse314817.py) preserves both sets of scientific artifacts and records their integrity before and after verification.

**Verified fresh hosted reproduction:** [run 49058255906, attempt 1](https://github.com/streamentry/OpenHypothesis/actions/runs/49058255906/attempts/1) passed on **13 December 2026** at commit `2a806da3deca147c477cf410e097473592150f74`. The downloaded [verification record](verification/2026-12-13-gse314817-fresh-inputs/verification.json) confirms an initially absent source cache, its exact acquired size/SHA-256, both successful read-only verifiers, and unchanged contents for all 12 scientific records and all 255 tracked files, with a clean Git index before and after. The [artifact provenance](verification/2026-12-13-gse314817-fresh-inputs/artifact-provenance.json) independently matches those records to the exact Git tree and preserves the archive identity. This is observed project-automation reproduction, not outside researcher or biological replication. The [earlier four-analysis workflow](reproduction.md) is a separate path.

**Verified release revision:** [run 49059026959, attempt 1](https://github.com/streamentry/OpenHypothesis/actions/runs/49059026959/attempts/1) repeated the fresh-input checks at the exact published [v0.3.0](https://github.com/streamentry/OpenHypothesis/releases/tag/v0.3.0) commit, `907978a14ea2057943c5645cc127711d1e490ba8`. Both preserved outcomes reproduced; all 12 scientific records, all 260 tracked files and Git index state remained unchanged. Its [downloaded verification](verification/2026-12-13-v0.3.0-gse314817-fresh-inputs/verification.json) and [artifact provenance](verification/2026-12-13-v0.3.0-gse314817-fresh-inputs/artifact-provenance.json) are archived separately. The earlier evidence above remains unchanged.

## What successful verification means

| Record | Outcome that must remain preserved | Evidence boundary |
| --- | --- | --- |
| [Original v1 integer-input check](../research/analyses/OH-0002/gse314817-descriptive/report.md) | `descriptive_check_infeasible`: five complete source rows validated, then the positive fractional token `6530.978` failed the integer gate; zero models fitted and all 14 planned estimates unavailable | An executed input-assumption failure, with no positive or negative age-association result |
| [Fractional-count v1.1 description](../research/analyses/OH-0002/gse314817-fractional-descriptive/results.json) | `uniformly_positive_descriptive_direction`: all 14 fixed point fits estimable and positive outside the fixed numerical-zero band | The same 51 mapped animals under a separately frozen numeric-format amendment; age and collection cohort remain inseparable |

The [v1.1 plan](../research/analyses/OH-0002/gse314817-fractional-descriptive/plan.md) was frozen after the v1 stop and before further target access. It accepts finite nonnegative decimal count estimates, preserves exact aggregation and checks conversion to binary64 before the inherited normalization and models. The original v1 engine, stop and outputs remain unchanged. v1.1 does not create another cohort or replace the failed original analysis.

Both records remain editorial drafts. Neither supplies confidence intervals, p-values, causal-age identification, confirmatory evidence, a cell-abundance measurement or evidence of cell-intrinsic Cd38 induction. Whole-age-cohort deletion ranges describe sensitivity; they are not confidence intervals. Successful verification establishes computational agreement with these bounded records, not human editorial approval or independent biological validation.

## Pinned source and required history

Both engines use one ignored cache file:

```text
data/raw/GSE314817/GSE314817_mouse_raw_counts_wo_muscle.txt.gz
```

The [source record](../research/analyses/OH-0002/gse314817-descriptive/counts-source.json) pins the [official GEO object](https://ftp.ncbi.nlm.nih.gov/geo/series/GSE314nnn/GSE314817/suppl/GSE314817_mouse_raw_counts_wo_muscle.txt.gz) to **80,287,289 compressed bytes** and SHA-256 **`8ce8d807e0bf76afc740a5459e2f473c33ca49bc5e7ea5c2bae6cf3658e0c338`**. The engines reject a changed or mismatched cache. Exact source identity does not establish the upstream feature assignments or export recipe.

Use a full Git clone containing all three public objects:

| Commit | Role |
| --- | --- |
| [`9a854fd62ae933a5846ab63b960d0c0c3d4b9ce2`](https://github.com/streamentry/OpenHypothesis/commit/9a854fd62ae933a5846ab63b960d0c0c3d4b9ce2) | Original v1 plan, protocol and sample-map freeze |
| [`80e67b37c98980dc21baa283159faf229eb22cd3`](https://github.com/streamentry/OpenHypothesis/commit/80e67b37c98980dc21baa283159faf229eb22cd3) | Published v1 stop and the six parent artifacts pinned by v1.1 |
| [`05374881d05ae0d975b42ea3a2dc2743aaaee014`](https://github.com/streamentry/OpenHypothesis/commit/05374881d05ae0d975b42ea3a2dc2743aaaee014) | Separate fractional-count v1.1 plan and protocol freeze |

A source ZIP cannot satisfy the Git-history checks. If an existing clone is shallow, obtain full history with `git fetch --unshallow origin`; fetch any missing exact public commit before verification. Do not remove historical checks or rewrite a freeze to accommodate a different result.

## Hosted execution

The workflow runs for relevant pushes to `main` and can be started through **Actions → GSE314817 reproduction → Run workflow** on `main`. It has no pull-request trigger; requests on another branch or fork repository are skipped. The job checks out the requested commit with full history and no persisted credentials, uses **Python 3.12.16**, installs [the pinned numerical requirements](../requirements-analysis.txt), and runs the ordinary research checks with Node.js 24. Python's patch version is part of the saved engine provenance and must match.

The job restores no source or dependency cache. It ensures the two freeze objects and v1 stop commit exist, fetching an exact public SHA if necessary. It then runs:

```sh
python3 tools/reproduce_gse314817.py \
  --require-empty-cache \
  --output-dir "$RUNNER_TEMP/gse314817-reproduction"
```

The wrapper requires the one expected source file to be absent initially. It first invokes the unchanged v1 engine with `--verify --download` and its original freeze. That invocation acquires and validates the source, then verifies the preserved integer stop. Next, it invokes the v1.1 engine with `--verify` and the separate fractional freeze, using the same cache offline. There is no second source download or writing-mode analysis.

The workflow requests only `contents: read`. Its checkout, Python, Node and upload action revisions match the existing [published-data workflow](../.github/workflows/reproduce.yml). It does not commit files, change a release or publish raw data. Verification failures remain job failures; the summary and artifact-upload steps use `always()` so that an available failure record is retained too.

## The compact verification record

The wrapper writes only `verification.json` and `verification.md` to a **new directory outside the checkout**. The record includes the actual checked-out commit and tree, available workflow/run identity, runtime versions, source URL and expected/observed size and SHA-256, initial cache state, all three required history objects, verification commands and exit codes, and the preserved classifications and evidence limitations.

It records individual before/after hashes for **12 scientific artifacts**: these six files in each of the two analysis directories:

| Artifact | Role |
| --- | --- |
| `results.json` | Complete scientific result and provenance |
| `execution.json` | Original execution command, environment and output identities |
| `counts-source.json` | Pinned compressed source identity and measurement limitations |
| `sample-derived.csv` | Derived sample records; header-only in the v1 stop |
| `cohort-summaries.csv` | Age-cohort summaries; header-only in the v1 stop |
| `model-results.csv` | All fixed model slots, including unavailable v1 estimates |

The wrapper also checks the integrity of every tracked file and Git/index state. A source mismatch, unavailable history, verifier failure, changed scientific artifact or tracked-file mutation fails the wrapper. The record distinguishes a missing initial cache from an existing valid cache; source checksum equality alone does not establish when or by whom a pre-existing cache was acquired.

Only the two compact record files are uploaded. Their artifact name includes the run ID and attempt number, with 90-day retention subject to repository policy. The source matrix, derived working directories and other cache files are excluded. The JSON and Markdown are audit records produced by project automation; inspect their actual run URL, commit, command outcomes and integrity checks before retaining a successful hosted claim in a later reviewed update.

## Local commands

Use Python **3.12.16**, a clean full clone containing the required commits, and the pinned dependencies. The wrapper requires its code, both engines and all 12 scientific artifacts to be tracked in the checked-out commit:

```sh
python3 -m pip install -r requirements-analysis.txt
```

For an existing valid cache, the individual commands are offline and preserve every recorded output:

```sh
npm run verify:descriptive
npm run verify:fractional
```

To acquire the same pinned source if missing and verify one record, use the corresponding acquisition-enabled command:

```sh
npm run reproduce:descriptive
npm run reproduce:fractional
```

Each acquisition-enabled command rejects an existing invalid cache. The v1 command is expected to reproduce its original stop, with a successful verifier exit. The fractional command verifies the separate v1.1 execution; it does not rerun or overwrite the original v1 execution.

To verify both records and produce the compact integrity record, choose a new external directory:

```sh
python3 tools/reproduce_gse314817.py \
  --output-dir /tmp/gse314817-reproduction-record
```

This local mode permits an existing valid source cache and reports that it was already present. Add `--require-empty-cache` only in a fresh checkout where the expected cache file is absent; the wrapper fails instead of silently reusing it. It refuses an existing output directory or an output path inside the checkout. If input acquisition or strict provenance fails, preserve that failure and investigate it without changing the historical analysis to make verification pass.

## Synthetic numerical review in CI

The [numerical CI job](../.github/workflows/ci.yml) runs the ordinary engine tests and discovers each separate review suite in its own Python process:

```sh
python3 -m unittest discover -s tools/tests -p 'test_*.py'
python3 -m unittest discover -s research/analyses/OH-0002/gse314817-descriptive/review -p 'test_*.py'
python3 -m unittest discover -s research/analyses/OH-0002/gse314817-fractional-descriptive/review -p 'test_*.py'
```

These review tests use synthetic values and exercise independent arithmetic, input gates and the fixed model family. They do not access or download the actual expression matrix. Passing them checks the review implementation; it is not fresh-input reproduction or a new scientific finding.
