# GSE314817 computational reproduction

**Execution status:** verified

Checked-out commit: `2a806da3deca147c477cf410e097473592150f74`.

This checks two preserved records on the same animals. It is not independent biological replication, human review, an age-causal result or a stronger scientific classification.

| Preserved record | Classification | Animals | Completed model fits |
| --- | --- | ---: | ---: |
| v1-integer-input-stop | descriptive_check_infeasible | 51 | 0 / 14 |
| v1.1-fractional-count-amendment | uniformly_positive_descriptive_direction | 51 | 14 / 14 |

## Verifier processes

| Process | Execution status | Exit code |
| --- | --- | ---: |
| verify-preserved-integer-stop | passed | 0 |
| verify-fractional-amendment | passed | 0 |

## Pinned source and history

Source object: `GSE314817_mouse_raw_counts_wo_muscle.txt.gz`.
Compressed bytes: `80287289`; SHA-256: `8ce8d807e0bf76afc740a5459e2f473c33ca49bc5e7ea5c2bae6cf3658e0c338`.

- integer_protocol: `9a854fd62ae933a5846ab63b960d0c0c3d4b9ce2`
- preserved_integer_stop: `80e67b37c98980dc21baa283159faf229eb22cd3`
- fractional_protocol: `05374881d05ae0d975b42ea3a2dc2743aaaee014`

Fresh cache required: `True`; canonical cache absent at start: `True`.
Final source identity verified: `True`.
All 12 scientific records unchanged: `True`.
Tracked repository files unchanged: `True`.
Staged content matches HEAD before/after: `True` / `True`.

[Workflow run](https://github.com/streamentry/OpenHypothesis/actions/runs/49058255906)

A successful replay includes preserving the original infeasible integer-gate result. Both analyses retain the failed age/collection-cohort screen and have no confidence intervals or p-values.

verification.json contains exact before/after hashes for all 12 scientific files, tracked-tree snapshot hashes, runtime versions and command logs. No upstream matrix is uploaded.
