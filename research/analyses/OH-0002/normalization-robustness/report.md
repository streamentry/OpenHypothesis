# OH-0002 — a fixed relative-expression diagnostic

**Date:** 12 December 2026. **Editorial status:** draft. **Evidence role:** post-outcome exploratory diagnostic of the same 45 GSE291420 animals used in the earlier supplied-value repeat. **Recorded decision:** `negative_relative_association`. This is neither a new cohort nor confirmatory evidence for a biological mechanism.

## Result

The fixed contrast of Cd38 relative to the geometric mean of Adgre1 and Csf1r has a negative age coefficient: **−0.385238 log2 units per 12 months**, with an HC3 95% Student-t interval of **[−0.705998, −0.064478]**. All 48 declared sensitivity slopes are negative and estimable. The **Csf1r-only and age-3–20 sensitivity intervals include zero**; negative slopes throughout the family do not mean every interval excludes zero. These statements come from the complete [recorded results](results.json) and [model table](model-results.csv).

| Fixed model | Animals | Age coefficient per 12 months | HC3 95% interval |
| --- | ---: | ---: | --- |
| Cd38 relative to the geometric mean of both markers | 45 | −0.385238 | [−0.705998, −0.064478] |
| Cd38 relative to Adgre1 | 45 | −0.588358 | [−1.027123, −0.149593] |
| Cd38 relative to Csf1r | 45 | −0.182118 | [−0.657011, 0.292775] |
| Both-marker contrast, ages 3–20 months | 40 | −0.367857 | [−0.827016, 0.091302] |

The 45 leave-one-animal-out coefficients range from **−0.444375 to −0.315933**; all of their 95% intervals exclude zero. They reuse nearly all the same animals and are sensitivity checks, not 45 replications. The primary model has residual degrees of freedom 43, maximum leverage 0.101127, and scaled design condition number 2.97244. No model was selected from its result, and no additional contrasts were fitted after the fixed family.

## Question and scale-cancellation argument

The question is whether the earlier contrary association also appears in one deliberately fixed relative transcript contrast. For each animal, the response is:

```text
y = log2(Cd38) − 0.5 × log2(Adgre1) − 0.5 × log2(Csf1r)
age = (age_months − 3) / 12
y = intercept + age_coefficient × age + residual
```

The response uses the positive values already archived in the [parent sample-derived table](../replication/sample-derived.csv). It uses no pseudocount, new normalization, sample exclusion, raw-matrix re-extraction, or inferred technical-batch labels. All 135 target values passed the finite, strictly positive gate.

Multiplying all three **supplied values** in an animal by the same positive factor adds the same logarithmic term to each gene. Its weights sum to zero, so that term cancels exactly. Fixed positive gene-specific multipliers shift the intercept without changing the age coefficient or its interval. This algebra covers a specific multiplicative nuisance in the supplied representation. It does not cover arbitrary nonlinear transformations or factors that vary jointly by gene and animal.

The [separate Table S1 audit](../measurement-audit/report.md) found direct numerical agreement between GEO and the paper's supplement, while the caption describes a logarithmic transformation. That conflict remains unresolved; identity alone does not prove the values are already logged. If they are, the earlier `log2(1 + supplied)` analyses apply another nonlinear transform, and this diagnostic is a ratio of logged values rather than underlying abundances. A common multiplicative factor on abundances becomes an additive shift after a log and need not cancel here. The diagnostic's `measurement_provisional` flag is therefore retained, and the existing numerical findings remain scoped to their declared supplied-value estimands.

## Population, protocol and decision rule

The fixed [45-row sample map](../replication/samples.csv) contains male wild-type C57BL/6J liver samples at 3, 5, 8, 14, 20 and 26 months, with respectively **7, 9, 8, 9, 7 and 5 animals**. The five terminal `b` aliases remain literal identifiers from the parent mapping. They are not additional animals. Ages and identities were checked against both the archived table and the published parent release.

The [plan](plan.md) and [machine-readable protocol](protocol.json) were published at commit [`b9ccd7e`](https://github.com/streamentry/OpenHypothesis/commit/b9ccd7e403fb959ef98b46ecda00e93aa4750de0) before this diagnostic was executed. The prior supplied-value age-association outcome was already known when the diagnostic was designed; that fact is recorded in the plan and every output. A public freeze prevents changes to this declared family after its execution. It does not make an analysis chosen after seeing related outcomes confirmatory.

The one primary fit uses ordinary least squares, HC3 variance, and a residual-degree-of-freedom Student-t 95% interval. The fixed sensitivities are the two single-marker contrasts, the both-marker contrast through 20 months, and 45 leave-one-animal-out versions of the primary fit. Their intervals are descriptive. The previous two-primary-model analyses used 97.5% marginal intervals; the interval conventions belong to their respective frozen plans and must not be mixed.

The frozen negative classification requires the primary upper interval endpoint below zero and all 48 sensitivity slopes estimable and negative. It does **not** require every sensitivity interval to exclude zero. The observed result meets that rule. The fit gates, complete model inventory and classifier are recorded in [results.json](results.json); the scientific output contains all 49 planned fits.

## What changes, and what does not

This result narrows one computational concern: the sign of this particular relative contrast cannot be explained by a common multiplicative factor applied to all three supplied values within each animal. That is an algebraic property of the contrast, supported by the executed fixed-family diagnostic.

It does not validate the earlier regression's learned marker-adjusted coefficient. That model estimated the two marker coefficients from the data; this contrast fixes them at one half each. They answer different questions. The [original report](../report.md), its failed normalization gate, the inconclusive GSE132040 follow-up, and the provisional GSE291420 repeat are preserved unchanged.

The strongest alternative explanation is an age trend in the denominator markers. A negative relative contrast can arise from increased Adgre1 or Csf1r, decreased Cd38, both, or changes in the contributing cell populations. These are whole-tissue transcript measurements, not macrophage counts. Marker regulation can also change independently of cell abundance. The analysis cannot separate those possibilities, establish cell-intrinsic CD38 regulation, measure protein activity or NAD, or identify a causal aging effect.

Other unresolved constraints include unknown cage clustering, incomplete sample-level batch mapping, survivor selection at older ages, male-only sampling, a linear age specification, and the post-outcome choice of contrast. HC3 addresses heteroskedasticity under the model; it does not remove confounding, make cage-correlated animals independent, or establish calibrated coverage after exploratory selection. The Csf1r-only and younger-cohort intervals crossing zero limit how broadly the negative result should be generalized.

## Reproduction and review

The [execution record](execution.json) preserves the public freeze, command, runtime, code hashes, all five parent input hashes, and hashes of the three numerical outputs. The [runner](../../../../tools/bulk_ratio_diagnostic.py) requires the parent release objects and unchanged shared analysis code. A full clone with the pinned numerical environment can verify the existing result without downloads or overwriting provenance:

```sh
python3 tools/bulk_ratio_diagnostic.py \
  --freeze-commit b9ccd7e403fb959ef98b46ecda00e93aa4750de0 \
  --verify
```

A [separate computational review](../../../notes/2026-12-12-OH-0002-ratio-diagnostic-review.md) reconstructed all 49 real fits with 80-digit arithmetic, explicit HC3 influence sums and independently inverted Student-t quantiles, without importing the project fit engine. Maximum discrepancies were 6.38 × 10⁻¹⁶ for coefficients, 6.33 × 10⁻¹⁷ for covariance entries and 1.06 × 10⁻¹⁵ for interval endpoints. Fourteen focused synthetic tests passed. These are checks on computation, not independent biological evidence or human domain review.

AI assistance: ChatGPT, identified in this environment as GPT-6 Astra Pro, drafted the plan and interpretation, implemented the diagnostic, and performed a separate implementation and arithmetic review. Those roles used the same model family and are not independent scientific reviewers. No human editorial approval is recorded; the report remains draft.

## Stopping point

This diagnostic is complete. Further weights, cutoffs or alternative transforms are outside its frozen scope. The next consequential evidence would be an accountable source-processing explanation or a compatible independent count dataset under a new plan, followed by domain feedback on whether a cell-composition experiment would distinguish the remaining mechanisms. Repeating models on these same three transcript vectors cannot supply that evidence.
