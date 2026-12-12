# OH-0001: analysis plan and feasibility decision

Version 0.2 | 2026-12-12 | **Primary expression analysis not executed: infeasible under v0.1.** Not externally preregistered.

## Decision after metadata inspection

The [executed metadata audit](feasibility.md) found only two 24-month liver mouse identifiers in each assay. Both assays therefore fail the original minimum of four independent mice per age group; some samples also fail the cell-count floor. Droplet metadata include a pooled/ambiguous young animal identifier. The original criteria have not been relaxed, low-cell mice have not been silently removed, and the two assays have not been pooled. No Cd38 expression values were accessed.

This is an infeasible test of the proposed contrast, not evidence for or against the biological claim. The hypothesis remains draft. The original proposed protocol is preserved as [plan-v0.1.md](plan-v0.1.md). The specification below retains its target and stop rules. A future dataset or a different target requires a separately dated plan before outcome inspection.

The original Figshare DOI below identifies an older snapshot. The audit resolves official per-assay GEO metadata, records file checksums, and distinguishes that snapshot from later official objects; it does not silently mix releases.

## Data and eligibility

Candidate dataset: Tabula Muris Senis, GSE132042, https://doi.org/10.6084/m9.figshare.8273102.v2. Primary tissue liver, one assay (droplet if eligible), age groups 3 months vs 24 months; verify actual sample availability. Include all eligible independent mice within these ages with known sex, batch and source labels. Freeze the precise macrophage ontology mapping independent of Cd38. Report counts by mouse and sex and assay, including zero-macrophage mice. Minimum four mice per age arm and 20 annotated macrophages per mouse are pragmatic feasibility floors, not power guarantees. If any otherwise eligible mouse fails the 20-cell floor, stop primary inference rather than exclude it selectively; revise with a dated amendment before outcome inspection. If age is inseparable from batch or sex, report infeasibility. Do not pool assays. Use a matched/stratified sex analysis where metadata allow; if sample imbalance cannot be addressed, report descriptive results only. Avoid quietly changing ages or tissues.

## Estimand

For each mouse, p = annotated macrophages / all eligible recovered cells, m = mean of macrophage-cell Cd38 counts normalized to a fixed library-size scale (e.g. counts per 10,000, without log transform). Define macrophage-attributable signal q = p*m. This is the contribution to the average normalized expression across recovered cells, not total tissue expression. Use equal mouse weights; raw counts and per-cell normalization rules must be documented, not inferred from transformed data.

For group g, mean(q) = mean(p)*mean(m) + population covariance(p,m). Let Y and O denote young and old group means. The exact difference is:

- abundance A = (p_O - p_Y)*(m_O + m_Y)/2
- expression E = (m_O - m_Y)*(p_O + p_Y)/2
- covariance C = cov_O - cov_Y
- total D = A + E + C
- dominance margin M = A - abs(E) - abs(C)

This symmetric decomposition avoids arbitrary reference-group choice; it is descriptive, not causal. Conditional expression can reflect internal macrophage subtype shifts, not just induction within stable cells.

## Inference and stopping

Report mouse-level data, component estimates and joint uncertainty. Prespecify 10,000 resamples of mice within age/sex strata where feasible, fixed seed 20261212; report percentile intervals and leave-one-mouse-out sensitivity, acknowledging that small samples make bootstrap intervals unreliable. Use the same resample for all terms. For the two prespecified endpoints D and M use 97.5% marginal two-sided intervals (Bonferroni familywise 5%); treat other contrasts as exploratory. Support requires both lower bounds >0, no material sign reversal in prespecified sensitivity checks, adequate design and explicit caveats. Contradiction requires D upper bound <=0 or M upper bound <0. Otherwise inconclusive. If inference is infeasible, do not label point estimates supportive or contradictory.

Sensitivity checks: age/sex/assay balance, cell recovery and depth distributions, alternate preregistered cell-label mapping, within-macrophage pseudobulk RNA comparison, alternate count normalization, and leave-one-mouse-out. If other assay and an independent cohort are eligible, repeat separately. No claims of independent replication when reusing previously analyzed samples. Distinguish relative cell capture from biological abundance.

## Prospective implementation constraints

The reusable inference implementation adds conservative operational gates for a future eligible dataset. These are new documented implementation decisions, not a claim that v0.1 specified every detail:

- Preserve the equal-mouse estimand. Resampling within age/sex strata preserves observed sex composition and does not adjust unequal age-group sex proportions; imbalance blocks inferential interpretation.
- Require verified independent animal identities, all eligible animals represented, linear normalization, and a cell-label definition independent of Cd38. Unknown evidence fails the gate.
- Require one assay, known sex and technical batch, age overlap and equal batch proportions within sex, and at least two mice per age/sex stratum, in addition to the original overall sample and cell floors.
- Resample complete mouse records together so abundance, expression and covariance remain linked. Resampling cells does not increase biological replication.
- Preserve all leave-one-mouse-out influence results. They are sensitivity checks, not newly eligible datasets. Degenerate bootstrap endpoints and missing or failed prespecified sensitivity checks cannot yield support.
- Treat design flags and artifact references as caller attestations. The code cannot verify biological independence, laboratory metadata or the quality of normalization from a boolean flag.

The 97.5% marginal intervals target nominal 95% joint coverage through the Bonferroni construction only if the marginal intervals are valid. Small animal cohorts, sparse strata and the absolute-value dominance margin can make percentile-bootstrap coverage inaccurate. No calibrated coverage claim follows from the chosen percentages or the software tests.

## Implementation status

The dependency-free tools implement validated point decomposition, seeded paired mouse bootstrap intervals, influence checks and conservative result classification. They have been tested on synthetic data. No real expression estimate, interval, p-value, support or contradiction has been generated for this cohort. The metadata-only audit is a separate executed result. Raw-count extraction and gene-expression analysis remain unexecuted because the eligibility gate failed. See [tools documentation](../../../tools/README.md) for the CLI and input contract.
