# OH-0001 source audit and adversarial review

Date: 2026-12-12 | Status: draft audit | Reviewer: ChatGPT, separate agent review

Task: verify primary-source identity, access depth, prior overlap, corrections and inferential limits. The [evidence map](../literature/2026-12-12-cd38-evidence-map.md) contains source links and scoped findings. No dataset expression values were inspected in this review.

## Findings requiring changes in the original record

1. **Narrow the contribution claim.** S1 already analyzes Cd38 and Kupffer-cell aging in the same atlas. S2 already considers accumulation and expression together. Describe OH-0001 as a reproducible quantitative audit/refinement; avoid suggesting that distinguishing those explanations is itself new.
2. **Record the correction.** Link the Covarrubias author correction and its scope. The original note's instruction to check it can now be replaced with the completed limited check; a full raw-figure audit remains outstanding.
3. **Retain the challenging evidence.** S5 makes cell-subtype definition consequential. Its resident-cell result should not be flattened into a generic claim of macrophage accumulation.
4. **Downgrade the proposed independent-cohort lead.** S6's accessible abstract is insufficient to establish reusable data, compatible assay or independent samples. Verify those properties before listing it as a replication cohort.
5. **Correct model provenance.** The earlier note names `GPT-6.2` without supporting run metadata in the available record. Remove that unsupported version claim and state that the prior model version was not verified. A current source audit does not retroactively establish earlier access or model identity.

The cited DOIs and PMCID resolve to the expected papers. Exact titles differ slightly between a publisher record and some accepted manuscripts; use the version-of-record title in a formal bibliography.

## Scientific review of the proposed plan

The following are analytical criticisms of the plan, rather than new biological findings.

### Metadata can settle feasibility before expression analysis

The necessary first test is whether sufficient independent mice satisfy the frozen age, assay, cell-count, sex and batch criteria. Cell numbers cannot substitute for animal replication. If a floor fails, report an ineligible primary analysis; do not silently combine assays, widen age groups, drop low-count animals or lower thresholds. Any new cohort or contrast is a separately versioned question.

### A fraction is a relative quantity

The abundance term concerns the fraction of recovered cells, not macrophages per tissue mass. A decline in other recovered cell classes increases that fraction even when absolute macrophage abundance is constant. Replacing the denominator with immune cells would change the estimand, so any such sensitivity must be explicitly labeled. FACS enrichment/gating and droplet recovery also require separate interpretation.

### Algebraic terms are not mechanistic effects

The symmetric decomposition is an accounting identity. Its expression term can change because stable cells alter transcription or because macrophage substates change in prevalence. The covariance term includes between-mouse coupling and measurement variation. Neither algebra nor a narrow interval identifies recruitment, proliferation, cellular induction or causal NAD depletion.

### Stratification and standardization are different

Resampling within age-by-sex strata preserves the observed sex mix. It does not remove a difference in sex mix between age groups. Either require comparable sex composition for the original equal-mouse estimand, report sex-specific estimates, or preregister common sex weights and acknowledge the changed target. The same logic applies to an age-confounded batch; bootstrap resampling cannot create missing design overlap.

### Uncertainty needs qualified interpretation

Four mice per age arm is an operational floor, not evidence of adequate power or bootstrap coverage. With small strata, percentile endpoints can be unstable or degenerate. The margin contains absolute values and is nonsmooth near zero component effects. Nominal 97.5% intervals and a Bonferroni rule do not prove 95% joint coverage if marginal coverage is poor. Numerical resampling precision is not biological information.

Leave-one-mouse-out analysis is a sensitivity assessment, not another independent experiment. If removing a mouse moves the design below its inferential floor, report the diagnostic without promoting its uncertainty to a new valid primary analysis. A point estimate alone cannot trigger support or contradiction when inference is ineligible.

## Outcome and remaining checks

The source audit supports the narrow framing and identifies prior overlap plus competing subtype evidence. It does not justify increasing confidence in the exact dominance prediction. Keep the hypothesis's scientific status distinct from completion of software, source verification or a feasibility audit.

Remaining scientific checks include source figure/data reproduction where necessary; a complete overlap search if novelty is later claimed; externally valid sample selection; and any independent experimental or cohort validation. Human editorial review has not been performed by this agent.
