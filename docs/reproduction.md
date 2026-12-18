# Reproduce the published analyses from fresh public inputs

The [Published-data reproduction workflow](../.github/workflows/reproduce.yml) tests a stronger operational claim than the synthetic CI suite: can a clean GitHub-hosted runner acquire the four pinned public files and reproduce the three recorded OH-0002 analyses plus their separate post-outcome ratio diagnostic without changing the published artifacts?

This is **computational reproduction by project automation on a separate execution environment**. It is not reproduction by an independent researcher, an independent biological experiment, human editorial review, or evidence that a hypothesis is true. The original failure, exploratory status and provisional measurement remain part of a successful reproduction.

## Observed hosted reproduction

On 12 December 2026, [run 48980446026, attempt 1](https://github.com/streamentry/OpenHypothesis/actions/runs/48980446026/attempts/1) passed at commit `c421ee8a9cd37527e41c92ce9954f3fdb1325697`. The preserved [JSON record](verification/2026-12-12-fresh-inputs-success/verification.json) and [summary](verification/2026-12-12-fresh-inputs-success/verification.md) show that all **four source files were absent initially**, all four acquired files matched their pinned sizes and SHA-256 hashes, and all **four analysis/diagnostic verification commands exited successfully**. All **sixteen published artifacts** retained identical before/after hashes, and all **195 tracked files** remained unchanged. The [verification history](verification/README.md) retains this success alongside both earlier acquisition failures and the artifact provenance.

The annotation transfer succeeded at the **original EBI HTTPS endpoint on its first attempt**, with HTTP 200 and the frozen hash. The official mirror was not used, so this run does not demonstrate that the fallback path works on a hosted runner or establish why the earlier connections were refused.

The ratio verifier used the Git-backed three-gene derived values from the same 45-animal cohort; it did not perform a new raw-source re-extraction. The separate Table S1 workbook [measurement audit](../research/analyses/OH-0002/measurement-audit/report.md) was not rerun by this workflow. This observed success establishes the stated computational reproduction for the recorded commit and environment, with the scientific classifications and limitations below preserved. It is not outside human reproduction or biological validation.

## Additional count-scale checks

After the original four-command wrapper, the workflow now verifies the [GSE291420 count-scale result](../research/analyses/OH-0002/count-scale/report.md) and runs the [exact-arithmetic checker](../tools/certify_gse291420_scale.py) against the same freshly downloaded liver object. A final comparison checks tracked content. The two added step conclusions appear separately in the job log. The historical wrapper's compact artifact continues to describe its own four verifiers only. The original runs above predate these additions.

## What runs

The workflow runs on pushes to `main` that change its own definition, the numerical/acquisition tools, their pinned requirements, the relevant source manifest or OH-0002 analysis records. It can also be started from **Actions → Published-data reproduction → Run workflow** on `main`. There is no pull-request trigger. Manual requests on another branch and fork repositories are skipped.

The job uses a clean Ubuntu runner, full Git history, **Python 3.12.16** and Node.js 24. The Python patch is pinned because the archived repeat and ratio verifiers include it in their strict provenance identity. The official [Actions Python distribution](https://github.com/actions/python-versions/releases/tag/3.12.16-40260402378) lists Linux x64 builds for Ubuntu 22.04, 24.04 and 26.04, verified before this pin was added. The job installs [the pinned numerical requirements](../requirements-analysis.txt), runs the standard research checks, and ensures the four public protocol freeze commits are available. The fourth is the ratio-diagnostic freeze [`b9ccd7e`](https://github.com/streamentry/OpenHypothesis/commit/b9ccd7e403fb959ef98b46ecda00e93aa4750de0). If a freeze is missing from fetched branch history, it fetches that exact public commit rather than skipping the historical check.

The job restores no source or dependency cache. The [verification runner](../tools/reproduce_release.py) additionally requires that all four expected input files are absent before acquisition. It then executes the existing input downloader and four `--verify` commands, preserving their original freeze/amendment arguments. The fourth verification reads the pinned archived three-gene derivative already checked by the supplied-value repeat; it does not acquire a new dataset or re-extract another raw matrix. Neither the workflow nor its wrapper modifies numerical methods, frozen plans or recorded results.

| Verification | Successful reproduction preserves |
| --- | --- |
| Original 35-sample GSE132040 analysis | `analysis_infeasible`: normalization stopped at the original reference-row floor |
| Separate 45-sample GSE291420 repeat | `contradiction` on supplied values, with `measurement_provisional: true` and unresolved raw-count-replication provenance |
| Separate 33-sample GSE132040 follow-up | `inconclusive`, explicitly post-QC exploratory with `confirmatory_evidence: false` |
| Post-outcome ratio diagnostic on the same 45 GSE291420 animals | `negative_relative_association` for its fixed relative transcript contrast, with prior outcomes known, `confirmatory_evidence: false`, `new_independent_dataset: false`, and unresolved normalization provenance |

The first three outcomes remain as described in the [original report](../research/analyses/OH-0002/report.md). The additional [ratio diagnostic](../research/analyses/OH-0002/normalization-robustness/plan.md) answers a different, explicitly post-outcome question using the same archived cohort. It is not a fourth independent study or a change to the original prediction's classification. A successful job confirms computational reproducibility under the recorded procedures; it does not change these evidence roles or establish normalization provenance.

## Annotation transport and observed acquisition failures

The first two hosted attempts of [run 48978460946](https://github.com/streamentry/OpenHypothesis/actions/runs/48978460946), at commit `808bbe988e56d637470b036f07857d39d96f0a85`, failed when the connection was refused during the original GENCODE HTTPS request before annotation bytes were delivered. Both preceding GSE132040 downloads passed their pinned hashes. The [failed attempts remain in the durable verification history](verification/README.md); a working local endpoint did not establish that the hosted runner could reach it.

The [acquisition helper](../tools/acquire_bulk_inputs.py) now permits exactly three annotation transfer attempts: the original frozen HTTPS URL twice, then one attempt through [EMBL-EBI's public Globus HTTPS service](https://g-a8b222.dd271.03c0.data.globus.org/pub/databases/gencode/Gencode_mouse/release_M19/gencode.vM19.annotation.gtf.gz). Each request uses a 30-second network timeout; transient failures are separated by two seconds. Fallback is limited to connection refusal/reset/timeout/unreachability and HTTP 408/500/502/503/504. Certificate failures, authorization errors, other HTTP statuses, unexpected redirects, invalid source definitions, and byte-count or checksum failures stop immediately. No credentials, custom DNS/IP mapping or TLS bypass are introduced.

This endpoint is documented through two primary sources. [EMBL-EBI's Public Data services documentation](https://embl.service-now.com/kb?id=kb_article_view&sysparm_article=KB0011060) states that its listed transfer services provide identical public data in the same directory hierarchy. The official InterProScan project's [pinned source](https://github.com/ebi-pf-team/interproscan6/blob/3dc108640d0bd21a1d661cd9c4ceec9d9dae7e02/lib/uk/ac/ebi/interpro/InterProScan.groovy) names `https://g-a8b222.dd271.03c0.data.globus.org` as its Globus alternative to `https://ftp.ebi.ac.uk`; its [maintainer guidance](https://github.com/ebi-pf-team/interproscan6/issues/354) recommends that option for download failures. A full local probe on 12 December 2026 returned HTTP 200 without a redirect and verified **26,367,716 bytes**, SHA-256 **`020b4ea45ab1d1e68c91012ac01a16e12ed9ebfa77a23b8ccbcb7863ad4d46a1`**, exactly matching the frozen annotation pins. This local transport check is not a successful hosted reproduction run.

The frozen protocol's URL continues to identify its declared source. The helper records the actual requested and final URLs separately, including failed primary attempts before any mirror transfer. It verifies size and SHA-256 before installing the cache file, then asks the unchanged original annotation function to verify the cached bytes again. Partial downloads are removed. An existing valid cache is recorded as `cached`, with its earlier download source unknown; checksum equality alone cannot establish that earlier route. No frozen engine, source hash, analysis output or execution record changes to accommodate the transport alternative.

## The verification artifact

Each run uploads only `verification.json` and `verification.md` from a temporary directory outside the repository. The artifact name includes the workflow run ID and attempt number, so reruns preserve their distinct records. Raw matrices, annotation files, working directories and credentials are excluded.

The JSON records the actual checked-out commit and Git tree, workflow/run identity where available, UTC execution timestamps, Python/NumPy/SciPy/platform versions, the four declared source URLs and expected/observed sizes and SHA-256 values, every executed command and exit code, and the preserved outcomes and evidence roles. It embeds the helper's separate annotation-acquisition record, including actual transfer URLs, attempts, failures and cache status. The wrapper requires that record to agree with the frozen pins, starting cache state and bounded attempt order before running any analysis verifier; the Markdown summary names the actual annotation endpoint after validation. The intermediate acquisition file is outside the checkout and is not separately uploaded.

The verifier compares hashes of all tracked files before and after execution, checks Git/index differences, and records individual before/after hashes for sixteen published artifacts: each analysis or diagnostic's result JSON, execution JSON and two CSV exports. A failure to acquire a source, validate its acquisition record, reproduce any of the four records or preserve a tracked artifact fails the execution; the compact failure record is still uploaded if it could be created.

The record is an audit artifact produced by the checked-in workflow, not a cryptographic signature or an independent authority's attestation. The run URL, checked-out SHA and workflow logs remain necessary context. Downloaded artifacts require appropriate GitHub access; GitHub retains them for the configured 90 days, subject to repository policy. Durable publication evidence should link the actual run and preserve the compact record in a later reviewed repository update after inspecting it. The workflow itself does not commit or publish files.

## Reproduce locally

Use **Python 3.12.16**, a full clone containing the four public freezes, and install `requirements-analysis.txt`. The recorded repeat and ratio reject a different Python patch; this is a runtime-identity failure, not by itself a changed scientific result. Preserve the old engines and outputs instead of editing their provenance to make a different runtime pass. For the existing ordinary bulk verification path, run:

```sh
npm run reproduce:bulk
```

To verify all four records and create the same compact verification record, choose a **new directory outside the checkout**:

```sh
python3 tools/reproduce_release.py --output-dir /tmp/openhypothesis-reproduction-record
```

The wrapper permits an existing, checksum-valid input cache for this local command and records which inputs were already present. Add `--require-empty-cache` only when using a fresh checkout without those four cached files. It fails instead of silently reusing them. It also refuses to overwrite an existing record directory or write artifacts into the repository. If public inputs become unavailable or their bytes change, the failed run is evidence of a reproducibility problem; do not weaken pins or rewrite historical outcomes to turn it green.

The dependency-free `npm run check` suite includes synthetic failure-gate tests for this record wrapper: child failure, changed source bytes, changed tracked results, reused source caches, missing or tampered acquisition records and unsafe output locations. The separate `npm run test:numerical` suite requires the pinned analysis dependencies and includes the acquisition tests, because the downloader imports the frozen numerical engine's annotation verifier. Those tests cover the bounded official fallback, errors that must never trigger fallback, partial-file cleanup and honest cache provenance. These tests check the integrity of the verification procedure rather than the biological hypothesis.

## Retaining the original freeze history

Squash merges preserved the frozen files but initially left their original commit objects outside `main` ancestry. The published v0.2.0 release retains the existing public freeze commits through candidate `91c0b92c9654c610eddf922806bd2b1f6ea74443`, with its reviewed file tree preserved. That candidate's first parent is `c421ee8a9cd37527e41c92ce9954f3fdb1325697`; additional parents are `d2a07ec2faa20723569a8ae203528f542f7f07ee`, `88a4963790d38248f6a6a28fcc98f2a1833873ce`, `f84049c17ef6e4d6b3365cc8f8346544575e7924` and `3fea35cf7cb3ea3f6ef819b8af4ce4264e6bdbb4`. The ratio freeze `b9ccd7e403fb959ef98b46ecda00e93aa4750de0` is already the parent of the last commit.

[PR #16](https://github.com/streamentry/OpenHypothesis/pull/16) used a normal merge to preserve those parents. This archival connection occurred after the recorded analyses and hosted reproduction run. It keeps the five original objects reachable through release/main history even if research branches are later removed; it does not recreate a protocol freeze, change any original commit identity or date, or make the post-outcome analyses prospective. A fresh single-branch candidate clone verified all five objects without separate branch or SHA fetching; ancestry was checked again against the actual released commit. The [release proof](verification/2026-12-12-v0.2.0-release.json) records the checks. Source ZIP archives still do not contain Git history.

## Permissions and action pins

The workflow requests only `contents: read`, does not persist checkout credentials, does not run on pull requests and has no `workflow_run` privilege escalation. It uses the repository's ordinary Actions runtime to upload its two generated record files. It cannot change repository settings, source files, tags, releases or deployment state. External data are treated as inputs to the existing parsers, not executable instructions.

Checkout, Python and Node action pins match the repository's reviewed [CI workflow](../.github/workflows/ci.yml). The additional official `actions/upload-artifact` revision was resolved from [v7.0.2](https://github.com/actions/upload-artifact/releases/tag/v7.0.2) on 12 December 2026 and verified against its [exact action definition](https://github.com/actions/upload-artifact/blob/cf430e030ddbb5b0abf93d22962f4752f3646cd9/action.yml): `cf430e030ddbb5b0abf93d22962f4752f3646cd9`, using Node 24. The action documents artifact access, retention, default no-overwrite behavior and explicit path selection. General workflow behavior follows GitHub's [workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax) and [artifact documentation](https://docs.github.com/en/actions/using-workflows/storing-workflow-data-as-artifacts).

The observed success above is tied to its exact commit and retained artifact. A later revision needs its own inspected run before claiming the same fresh-input reproduction result; implementation and synthetic checks alone do not establish it.
