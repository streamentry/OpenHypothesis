# GSE314817 publication review

Date: 2026-12-13 | Editorial status: draft | Review type: AI publication and reproducibility review

**Local review passed after the corrections below. Fresh hosted reproduction remains an unobserved release gate at this review snapshot.** The release manifest remains `ready: false`; this note does not record human approval, outside reproduction or biological validation.

## Scope and access

Reviewer: ChatGPT, GPT-6 Astra Pro, in a separate review role within the same session model family as other contributors. This is not external peer review. The task was to check the amended report and release notes for unsupported claims, inspect the reproduction runner/workflow, verify concrete corrections, and record the remaining publication gates.

The reviewer compared the [canonical report](../analyses/OH-0002/gse314817-fractional-descriptive/report.md) and [release notes](../../release-notes-v0.3.0.md) with saved JSON/CSV outputs, execution identities, the frozen plans and the source-documentation limits already established in the amendment. The figures were inspected visually and their read-only byte replay had passed in the preceding figure task. No expression matrix was parsed, downloaded or passed to an analysis engine during this publication review. The only new executable reproduction was a synthetic Git-integrity case using temporary files and mocked verifier processes.

## Findings and resolutions

| Finding | Resolution checked |
| --- | --- |
| The report's phrase “Exact fractions” could imply that every source-cell rational value was stored. | It now identifies **exact conversion-error fractions**, alongside symbol multiplicities and library totals. |
| Release wording implied that missing source bytes could be checksum-matched before download. | It now says the missing cache is downloaded, then its pinned size/SHA-256 are verified before promotion or parsing. |
| The original v1 web-page scope note described point estimates although input validation fitted zero models. | The note now states that validation stopped before normalization or fitting and that no age coefficients were estimated. |
| Working-file hashes plus `git diff HEAD` miss an index-only change when staged bytes differ but working bytes have been restored to HEAD. | The new runner checks `git diff --cached --exit-code HEAD --` before child processes and includes cached differences in final integrity checks. Staged-only changes now prevent or revoke verified status. The historical runner/helper was not changed. |
| The initial-process description inferred that the unavailable process had not produced records. | The final wording reports only that no output record was available before the identical retry. The reviewer checked this narrower statement and updated the report identity below; the coordinator supplied the observation of record availability. |

The index defect was first reproduced in an isolated Git repository: `git diff HEAD` returned success while the cached diff returned a difference. After the fix, the reviewer ran the single targeted test below. It passed both post-run detection with identical working-file snapshots and rejection of the next invocation before either verifier runs:

```sh
PYTHONPATH=tools python3 -B -m unittest \
  reproduce_gse314817_test.ReproductionTests.test_staged_only_mutation_is_rejected_with_unchanged_working_bytes -v
```

This was **one observed targeted test**, not a real-data reproduction or a rerun of the complete test suite.

## Scientific and workflow checks

The report's 14 coefficients, sample and reference-symbol counts, source/aggregate counts, target availability, conversion-error maxima, condition number and leverage agree with the saved results. Local report links resolve. The report and release notes retain the original failure, same-cohort amendment relationship, pre-target access disclosure, unresolved assignment settings, age/collection-cohort confounding, descriptive classification and absence of inferential intervals or confirmatory status. No numerical correction or additional model was required.

The saved [separate numerical review](../analyses/OH-0002/gse314817-fractional-descriptive/review/numerical-review.json) records `status: pass`, all 14 fits and seven normalization sets, matching exact accounting and the pinned source identity. Its maximum absolute differences are `5.995204332975845e-15` for the 14 age coefficients and `1.3322676295501878e-14` for all 42 fitted coefficients. This reviewer inspected that record; the separate reviewer performed the actual-source reconstruction. Its explanatory note and replay evidence were still being finalized at this snapshot.

The [new workflow](../../.github/workflows/reproduce-gse314817.yml) is restricted to the main branch of the named repository, requests `contents: read`, checks out the exact event revision with full history and without persisted credentials, and uses the same pinned action revisions as the existing reproduction workflow. The [runner](../../tools/reproduce_gse314817.py) requires an initially absent canonical source for hosted reproduction, invokes v1 with `--verify --download`, then v1.1 offline with `--verify`. It checks the shared source identity, all 12 scientific artifacts, tracked files, HEAD and staged content. Child or integrity failures remain failures. Only the compact verification JSON/Markdown are uploaded; the output directory must be new and outside the checkout.

## Reviewed identities

These are the reviewed snapshots, including the report's updated actual numerical-review paragraph and final clarification of observed record availability. They do not attest to later revisions.

| File | SHA-256 |
| --- | --- |
| Amended `report.md` | `48b3ad0c42141449bbf0b66fda350587f10d35a114a875246e54f7011fbdc81b` |
| `release-notes-v0.3.0.md` | `e783c2a29ba127417c1a82985d1aa6a2931ebeeb70a4e7e08c023f99d7c5a020` |
| `website/lib/analysis-reports.mjs` | `3e45d3039cbcc4676e30bb2b452344798fec85dc8637e913f8383886972af76b` |
| `docs/reproduction-gse314817.md` | `ff8528b6c0c2336cd6299d68fc3f1c302d5419a7849b8b7881af050db7958ec2` |
| `.github/workflows/reproduce-gse314817.yml` | `1cfee0c4c5d6726018a9dda2ed2a3050673db54734aa9683da22f7f452a4c5dd` |
| `tools/reproduce_gse314817.py` | `c65c3dc86ddb98c4e33b27a1b2467c128c9c15d3013fd92982cd5e99e6227c84` |
| `tools/reproduce_gse314817_test.py` | `2fa5a0b7a67952f6b9740cfa3bf643bc75c1969ed34e221106ba76c7c6e019ea` |
| Separate `review/numerical-review.json` | `f08445404b41997e6da12ac51c72e6c21d57df829dd86ee9e269dd94256b6415` |

## Remaining gate

Inspect an actual successful fresh hosted run at the intended commit and its downloaded compact integrity record before claiming hosted reproduction or enabling the release. Synthetic CI, local figure replay, a separate numerical implementation and workflow availability do not establish that outcome. Human editorial approval, outside researcher use and biological validation remain separate, unobserved milestones. Scientific records retain **draft** status regardless of computational success.
