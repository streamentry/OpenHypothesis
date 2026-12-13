# Pre-target amendment scope review

Date: 2026-12-13 | Status: **pass for plan/protocol consistency** | Actual execution: pending

This is an AI computational/method specification review. It is not human editorial approval, biological replication, or an actual-data numerical result. No new source rows or target values were accessed for this review.

## Reviewed identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| Amendment `plan.md` | 10,910 | `c62f18e9759e53b16a80344fa41a5de97b0c9ca7e09d2cffb6c8a479971be42e` |
| Amendment `protocol.json` | 7,311 | `9d7792f5fbd96e491347176df10051373010dd6139b43991f3207c33205347ee` |
| Prior-prefix name check | 661 | `f6650e9bd7a9513324de8b20bcb1f5dc1d0f04a4218b0f2c65a934da554831f3` |
| Inherited sample map | 3,665 | `1561a3aa875e832042ef94e84f91c0f3dd4727c0b4e66a325b01e496edc8ebfe` |

The original freeze is `9a854fd62ae933a5846ab63b960d0c0c3d4b9ce2`; the public parent stop commit is `80e67b37c98980dc21baa283159faf229eb22cd3`. Git ancestry was checked. The parent plan, protocol and sample map match their original freeze and declared byte hashes. The original engine and all six recorded stop artifacts match their declared hashes and public stop commit. The original failure remains preserved.

## Scope comparison

An exact JSON comparison found only four differences among inherited keys: the analysis ID, protocol version, measurement label, and replacement of `max_exact_integer` by the equal-valued `max_count_estimate`. All other inherited values are unchanged. New fields document the decimal domain, exact accounting, conversion safeguards, units, prior access, full source checksum and parent provenance.

The plan and protocol retain the same 51 animals, six ages, sample identities, three target symbols, normalization rule, two models, six whole-cohort deletions, fit gates, ordered labels and numerical-zero band. The design remains descriptive because age and collection cohort cannot be separated. Neither intervals nor p-values are authorized.

Exact source values, symbol sums and library totals retain the original magnitude cap. Exact aggregated values determine the unchanged `>=10` availability threshold and positive reference membership. Conversion must preserve positivity and have exact relative error at most `1e-12`; maxima are reported separately for source cells, aggregates and totals. These rules prevent rounded values from changing eligibility and prevent ordinary finite-precision decimal addition from masquerading as exact conservation.

The initial adapter added a blanket exception on intermediate NumPy underflow, beyond the declared conversion checks. The reviewer flagged this scope difference; the blanket exception was removed before this review record. The inherited finite/positive normalization checks remain in force. Final implementation and actual-output review are separate pending steps.

## Prior exposure and synthetic evidence

Under explicit bounded authorization, the reviewer inspected only gene-name fields of the five source rows already validated during v1: `Xkr4`, `Rp1`, `Sox17`, `Mrpl15`, and `Lypla1`. None is a fixed target. The already-known first rejected token is `Tcea1`/`1405838`/`6530.978` on source line 7. No later row or new numeric value was inspected. [Prefix evidence](pre_target_prefix_check.json) records the source hash and possible uninspected gzip read-ahead.

The separate review implementation uses exact rational representations of decimal literals, independent of Decimal arithmetic context. Eight synthetic arithmetic tests pass, including exact cap overflow hidden by binary64 rounding, a tiny addend lost by the default Decimal context, `9.99999999999999999` rounding to `10.0`, positive underflow, inaccurate subnormals, exact conversion-error boundaries, and conservation with duplicate fractional rows.

**No blocking inconsistency was found in the reviewed plan/protocol.** The new public freeze must precede further source parsing. Actual source validation, seven normalizations and 14 point-fit slots have not been reviewed or executed by this reviewer under the amendment at the time of this record.
