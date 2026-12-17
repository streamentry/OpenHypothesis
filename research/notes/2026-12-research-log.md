# Research log — December 2026

## 12 December: foundation merged; first feasibility gate failed

[PR #1](https://github.com/streamentry/OpenHypothesis/pull/1) established the methodology, critique protocol, templates and a first draft hypothesis. Its Node test suite was subsequently run locally and passed.

The first real-data action was to audit the official Tabula Muris Senis per-assay metadata before viewing Cd38 expression. Both liver assays have only two 24-month mouse identifiers; the planned analysis requires at least four per age group. Cell-count, pooled-identity, sex and cell-selection limitations add further reasons for caution. The [feasibility report](../analyses/OH-0001/feasibility.md) contains the reproducible counts and provenance.

A separate [primary-source audit](OH-0001-source-audit.md) found that prior work already examined the same liver/gene/atlas axis and discussed both cell accumulation and expression changes. The hypothesis is a possible refinement of existing analyses, with no established novelty. The original model-version label was also removed because its provenance was not recorded reliably.

**Decision:** retain the prediction as a draft, preserve its original protocol, and stop the primary analysis as infeasible. No Cd38 outcome was inspected, no inferential result was manufactured, and no clinical claim follows. A future analysis needs an eligible cohort or a separately justified and frozen question.

Reusable outputs include metadata-audit code, source and checksum records, point decomposition, seeded mouse-level uncertainty calculations, synthetic regression tests and CI. These improve the research process; their value will depend on use with adequate data and external scrutiny.

## 12 December (later): independent-cohort screen, rounds 1–2 (GSE280513 ineligible)

The [cohort screen](../analyses/OH-0001/cohort-screen.md) fixed eligibility rules before any outcome access, then checked TMS's other ages and seven external sources. TMS cannot be rescued without changing the contrast. Direct NCBI GEO SOFT metadata inspection of the strongest unsorted lead (`GSE280513`, Sinha et al., Hepatology 2026, PMID 40622856) showed only 4 samples total (2 young 2-month-old vs 2 aged 30-month-old male mice), failing the ≥4-mice-per-arm floor without viewing any expression matrix or Cd38 value. Five other external studies fail on accession, sample count, cell sorting or age-batch confounding, and Lin 2024 (PMID 38334462) has no PMC full text or NCBI GEO link. No eligible cohort is verified; OH-0001 remains `draft / analysis infeasible`, with an Owner Decision Packet recorded for the next fork.

## 12 December (continued): OH-0002 executed; failure and contrary evidence retained

The project owner authorized continued work. The team proceeded with a separately scoped bulk-RNA question rather than changing OH-0001's eligibility rules. The [PR #5 cohort screen and Owner Decision Packet](../analyses/OH-0001/cohort-screen.md) remain the historical record of that earlier fork; the bulk-analysis path has now been executed. The [OH-0002 report](../analyses/OH-0002/report.md) contains the consolidated methods, results and limitations.

Three outcomes must remain separate:

| Execution | Outcome | What changed the research decision |
| --- | --- | --- |
| Original GSE132040, 35 male liver records | **Analysis infeasible** | Median-ratio normalization had only 10 all-positive reference genes against a frozen minimum of 1,000. One retained library had only 22 mouse gene-assigned counts. No primary model or sensitivity family was fitted. |
| Separately frozen post-QC GSE132040 follow-up, 33 records | **Inconclusive; exploratory** | The inherited four-million gene-assigned-count threshold removed two libraries. Both primary age intervals cross zero. This choice was made after parent QC and knowledge of the independent contrary result; its own coefficients were fitted only after a separate public freeze. |
| Separate GSE291420 cohort, 45 male liver samples | **Contradiction of the narrow positive prediction on supplied values** | The marker-adjusted primary age interval lies below zero; the unadjusted interval crosses zero. All 94 sensitivity age slopes are negative. Exact normalization provenance remains unresolved, so this remains a provisional directional repeat. |

The original analysis's [format amendment](../analyses/OH-0002/format-amendment-v1.1.md) preserves the initial schema stop and documents the deposited symbol format and annotation before regression. The [post-QC plan](../analyses/OH-0002/qc-followup/plan.md) records the prior information and fixed subset; it does not overwrite the original failure. The [independent-cohort screen](2026-12-12-morsy-cohort-screen.md) and [repeat protocol](../analyses/OH-0002/replication/plan.md) retain sample aliases and the raw/normalized-value conflict instead of resolving that conflict from a favorable or unfavorable result.

A separate AI software/methods reviewer reconstructed the executed models and checked the numerical outputs. Offline verification checks the recorded source identities, freeze history, code provenance, execution records and artifacts. This is an audit of computation, not human scientific review or biological validation. Marker adjustment does not identify macrophage fractions, cell-intrinsic induction or causality.

**Decision:** retain the original infeasibility, the exploratory inconclusive result and the provisional contrary result together. No positive confirmation is claimed. Human domain review, compatible independent raw-count evidence and evidence of actual outside usefulness remain open.

## 12 December: reproducible acquisition and release capability

`npm run reproduce:bulk` now acquires the checksum-pinned inputs without rewriting the original execution record, then verifies all three OH-0002 executions. A fresh reproduction requires full Git history containing the three public freeze commits; source ZIPs and incomplete shallow clones cannot satisfy those historical checks. The [tool guide](../../tools/README.md) documents the command and commits.

A [versioned prerelease workflow](../../.github/workflows/release.yml) and [release guide](../../docs/releasing.md) are available. Publication requires an explicitly ready manifest, successful same-repository main-push CI and the exact current tested SHA. Existing tags/releases are preserved. This entry records capability, not an issued release or completed deployment.

The [Pages workflow](../../.github/workflows/pages.yml) remains a separate deployment path requiring repository configuration and verification of the actual public site. A GitHub release, successful build, AI review or passing test suite does not establish a live site, human editorial approval, researcher adoption, citation impact or completion of the longer-term project mission.

## Verified operational prerelease — 12 December 2026

[PR #7](https://github.com/streamentry/OpenHypothesis/pull/7) merged the complete numerical package and report. A fresh full clone of its exact head reproduced all three analyses using the pinned input cache, with all freeze commits present and no tracked-file changes. The released Git tree matches that checked candidate.

[Main CI](https://github.com/streamentry/OpenHypothesis/actions/runs/48965287649) passed all four jobs at `eb0f91bf9b45605fee83a203913a65fc9c9589b5`. The [release workflow](https://github.com/streamentry/OpenHypothesis/actions/runs/48965322672) completed both jobs and published [v0.1.0](https://github.com/streamentry/OpenHypothesis/releases/tag/v0.1.0); the tag was independently read and resolves to that exact commit. This is an experimental prerelease with both hypotheses still editorial drafts. Citation version/date were added only after publication; release readiness was reset to false for future work.

The [Pages build and artifact upload](https://github.com/streamentry/OpenHypothesis/actions/runs/48965287690) passed, while deployment was skipped. Repository metadata still reports Pages disabled. Live hosting, human domain review, resolved independent-matrix normalization and outside reproduction/adoption remain separate unmet evidence gates.

## 12 December: bounded follow-ups and source-representation findings

The owner authorized merging and continued work toward the project mission. No unmerged pull requests remained at the start of this continuation. The next work addressed two consequential uncertainties in the same cohort, with new public freezes and preserved parent results.

The [relative-expression diagnostic](../analyses/OH-0002/normalization-robustness/report.md) was frozen at [`b9ccd7e`](https://github.com/streamentry/OpenHypothesis/commit/b9ccd7e403fb959ef98b46ecda00e93aa4750de0) after the earlier contrary age result was known. Its fixed both-marker log contrast has age slope −0.385238 per 12 months, with HC3 95% interval [−0.705998, −0.064478]. All 48 sensitivity slopes are negative; the Csf1r-only and age-3–20 intervals include zero. A separate 80-digit implementation reproduced all 49 fits. This is a post-outcome diagnostic on the same animals, not another biological replication or a validation of the earlier learned-marker coefficient.

The [measurement audit](../analyses/OH-0002/measurement-audit/report.md) was frozen at [`3fea35c`](https://github.com/streamentry/OpenHypothesis/commit/3fea35cf7cb3ea3f6ef819b8af4ce4264e6bdbb4) before numerical comparison. All 51,810 genes and 45 samples agree between the complete GEO matrix and the paper's Table S1 by direct identity at the fixed tolerance. The proposed `log2(1 + GEO)` mapping fails for 879,141 of 2,331,450 cells. The direct equivalence establishes a traceable source connection while preserving the conflict with the author's logarithmic-abundance caption. It does not establish the exact processing pipeline, raw-count identity or biological validity.

**Decision:** stop the two fixed comparison families at their declared boundaries. Preserve all previous records and provisional flags. Further transformations, marker weights or cutoffs would require a new explicitly post-outcome plan; more same-cohort models cannot create independent evidence. Source-producer documentation, domain feedback and observable outside use remain the consequential next inputs.

The site now exposes the original report and the two new reports as distinct canonical draft pages. A separate [fresh-input workflow](../../docs/reproduction.md) is prepared to download all four original source files into a clean GitHub runner, verify the three original analyses and the ratio diagnostic, and retain a compact integrity record. Hosted execution and any new release will be recorded only after their actual outcomes are observed.

## 12 December: new reports merged; fresh acquisition exposed a transport failure

[PR #13](https://github.com/streamentry/OpenHypothesis/pull/13) merged the two bounded follow-ups, reports and reproduction workflow at `808bbe988e56d637470b036f07857d39d96f0a85`. Its final PR head passed all four CI jobs. [PR #12](https://github.com/streamentry/OpenHypothesis/pull/12) subsequently added concise icon-based methodology/about pages and direct critique/reproduction-form links, preserving the new scientific and runtime documentation. Main [research checks](https://github.com/streamentry/OpenHypothesis/actions/runs/48978807326) passed after that integration; [Pages](https://github.com/streamentry/OpenHypothesis/actions/runs/48978807363) built successfully but deployment remained skipped.

The actual fresh-input run at the PR #13 merge stopped during annotation acquisition. One controlled retry stopped at the same request with `ConnectionRefusedError`. Both attempts downloaded and verified the original metadata and count files, but neither reached the analysis verifiers. All tracked files and published scientific outputs remained unchanged. Their compact records and archive/file hashes are preserved in the [verification history](../../docs/verification/README.md); the failure is not concealed as a passing research run.

A [separate local probe](../../docs/verification/gencode-official-mirror-probe.json) confirmed that EMBL-EBI's documented alternate HTTPS service returns exactly the frozen GENCODE annotation bytes. This justifies a narrowly scoped transport fallback with explicit actual-download provenance; it does not by itself establish hosted reproduction. The original source URL, expected hash/size, frozen engines, plans and scientific outcomes remain intact. A subsequent actual hosted run is required before closing the fresh-input verification gate or issuing the next release.

## 12 December: fresh-input hosted reproduction passed; prior failures retained

[Run 48980446026, attempt 1](https://github.com/streamentry/OpenHypothesis/actions/runs/48980446026/attempts/1) passed at `c421ee8a9cd37527e41c92ce9954f3fdb1325697`. Its [preserved JSON record](../../docs/verification/2026-12-12-fresh-inputs-success/verification.json) shows four absent input files at startup, four acquired files matching their frozen sizes and SHA-256 hashes, and successful exits from all four analysis/diagnostic verifiers. All sixteen published artifact hashes and all 195 tracked files remained unchanged. The [verification history](../../docs/verification/README.md) preserves the two earlier failed attempts alongside this success and their artifact provenance.

The actual annotation download used the original EBI HTTPS URL and succeeded with HTTP 200 on its first attempt. The mirror fallback was not exercised on this hosted run. The observation establishes a successful execution under the recorded conditions; it does not explain the earlier connection refusals or prove that the transport change caused the recovery.

The result preserves the original infeasibility, provisional contrary repeat, exploratory inconclusive follow-up and same-cohort post-outcome ratio diagnostic. The ratio verifier used Git-backed three-gene derived values rather than a new raw-source re-extraction. The Table S1 workbook measurement audit was not included in this workflow. No outside researcher or human editorial review is represented by project automation.

**Decision:** record fresh-input computational reproduction as achieved for this exact commit and environment. Retain both acquisition failures, all scientific outcome labels and unresolved normalization provenance. Independent human reproduction, domain review and biological evidence remain separate goals.

## 12 December: v0.2.0 published with durable evidence and original freeze history

[v0.2.0](https://github.com/streamentry/OpenHypothesis/releases/tag/v0.2.0) was published at `6f89305418bbad8c2cd9677d22d2237cf71bdf08` on 12 December 2026, 13:43:23 UTC. Its tag target, successful exact-main CI, publisher jobs and experimental/non-draft GitHub release flags were checked directly. The [release record](../../docs/verification/2026-12-12-v0.2.0-release.json) preserves that evidence. The scientific records themselves remain editorial drafts.

The normal merge retains five existing public protocol commits in release ancestry, correcting their earlier dependence on temporary branches after squash merges. A fresh single-branch clone contained every freeze without additional fetches. This archival connection occurred after the analyses and fresh-input run; original commit objects, dates, scientific files and evidence roles are unchanged. The v0.1.0 release remains intact.

**Decision:** the v0.2 operational distribution milestone is complete. Reset release readiness to false and stamp only the observed version/date/commit in citation metadata. Keep the producer-level normalization question, outside reproduction, human domain review and demonstrated research use open. Additional models on the same unresolved values cannot substitute for those next observations.

## 13 December: source inventory and a distinct descriptive cohort plan

The owner again directed continued work toward the mission. No open project pull requests or issues were found at the beginning of this continuation, and v0.2.0 remained published. The next work addressed source provenance and an independently collected cohort before any new target-expression access.

The [raw-source audit](2026-12-13-gse291420-raw-source-feasibility.md) links all 45 existing GSE291420 liver samples to exact public sequencing runs. Their original compressed submitted FASTQs total 32,967,520,110 bytes; this exceeds the available local space for all-at-once caching, but does not rule out sequential processing. The precise producer/export operation remains unknown. The [prepared public producer question](2026-12-13-gse291420-provenance-request.md) has not been sent; outside notification requires explicit authorization. A [conditional range argument](2026-12-13-gse291420-log-range-clarification.md) narrows one logarithmic interpretation using the archived complete-matrix result, without a new transformation search or regression.

GSE314817 provides 51 explicitly identified male liver animals at six ages and an 80,287,289-byte documented raw-count file. Metadata and a bounded first-line header inspection preceded the new plan; no expression rows or target values were inspected. The study's collection design fails the strict age/collection-day screen. That failure is retained. A [new descriptive plan](../analyses/OH-0002/gse314817-descriptive/plan.md) asks only whether two fixed conditional/unconditional association directions persist across six whole-cohort deletions, with no confidence intervals or p-values. The author code's explicit gene-symbol summation justified an all-gene aggregation rule before outcomes; the [methods review](2026-12-13-gse314817-descriptive-plan-review.md) preserves the initial stricter suggestion and its evidence-driven revision.

**Decision:** publish the plan, exact animal map and machine-readable rules before inspecting this cohort's expression rows. Retain the original screen failure and all earlier outcomes. The intended computation is a descriptive comparison on a declared count representation, not an unconfounded age-effect estimate, original-export reconstruction or completion of outside-use milestones. Execution will be recorded separately after it actually occurs.

## 13 December: GSE314817 v1 integer gate failed; no age model fitted

The [public freeze](https://github.com/streamentry/OpenHypothesis/commit/9a854fd62ae933a5846ab63b960d0c0c3d4b9ce2) preceded expression-row parsing. The actual run at 02:19:57 UTC acquired the expected 80,287,289-byte object, SHA-256 `8ce8d807e0bf76afc740a5459e2f473c33ca49bc5e7ea5c2bae6cf3658e0c338`. It stopped at TSV line 7, gene `Tcea1`, library `1405838`, where the finite positive token `6530.978` violates the frozen source-cell integer requirement. Five complete rows passed before the stop. No complete symbol aggregation, target extraction, normalization or age model was performed.

The [canonical report](../analyses/OH-0002/gse314817-descriptive/report.md) retains all 14 unavailable model slots and empty derived/summary tables. A [separate parser and review](2026-12-13-gse314817-descriptive-numerical-review.md) reproduced the exact source hash, token and stop without inspecting later rows or fitting models. Offline replay passed without changing recorded artifacts. The implementation passed 26 focused synthetic tests and the separate reviewer passed eight; these are software checks, distinct from the actual input failure.

**Decision:** preserve v1 as an executed format-assumption failure, with no Cd38 direction result. The fraction does not by itself establish corruption, normalization or a mislabeled file. Primary vendor documentation describes fractional, unnormalized probabilistic read-assignment counts; a justified numeric-domain amendment would need its own public freeze before further row/target access. The original stop, strict age/collection-day failure and unavailable estimates must remain visible under any later scope.


## 13 December: pre-target count-estimate amendment completed all 14 fixed fits

[PR #18](https://github.com/streamentry/OpenHypothesis/pull/18) merged the source audits and preserved GSE314817 v1 stop at `80e67b37c98980dc21baa283159faf229eb22cd3`, after all four PR checks passed. The exact main revision subsequently passed [Research checks](https://github.com/streamentry/OpenHypothesis/actions/runs/49056630821), [Pages](https://github.com/streamentry/OpenHypothesis/actions/runs/49056630766), and the existing [four-analysis reproduction workflow](https://github.com/streamentry/OpenHypothesis/actions/runs/49056630756). That older workflow did not verify the new GSE314817 executions.

The separate [fractional-count amendment](../analyses/OH-0002/gse314817-fractional-descriptive/plan.md) was publicly frozen at [`05374881d05ae0d975b42ea3a2dc2743aaaee014`](https://github.com/streamentry/OpenHypothesis/commit/05374881d05ae0d975b42ea3a2dc2743aaaee014) before further expression-row access. Vendor documentation and the author methods/code justify supplied count estimates without establishing the exact upstream assignment settings. The five known source rows and failed non-target token were disclosed. Two separate protocol reviews found the scientific model family unchanged. A conversion-failure audit defect was corrected before execution; the final adapter passed 23 focused synthetic tests.

The actual [execution](../analyses/OH-0002/gse314817-fractional-descriptive/execution.json) completed at 02:35:59 UTC. All 25,113 rows × 51 selected libraries passed exact decimal validation and aggregation into 24,480 symbols, with exact library-total conservation. All seven normalizations and all 14 models were available. The full-cohort coefficients are 0.494486 before marker adjustment and 0.143190 with both markers; all 12 whole-age-cohort deletion coefficients are also positive. The [canonical report](../analyses/OH-0002/gse314817-fractional-descriptive/report.md) preserves the complete family and the prior execution interruption before any output record.

**Decision:** retain `uniformly_positive_descriptive_direction` as the fixed numerical classification. Age and collection cohort remain inseparable, so no interval, p-value, causal or confirmatory result follows. The direction differs from the earlier provisional negative cohort; neither supersedes the other. Stop the fixed family without additional model searches. Independent arithmetic review and actual hosted reproduction are recorded separately when completed; human domain review, exact producer provenance and observable outside usefulness remain open.


## 13 December: amendment merged, fresh-input reproduction and live publication verified

[PR #19](https://github.com/streamentry/OpenHypothesis/pull/19) merged at `2a806da3deca147c477cf410e097473592150f74` after all four PR checks passed. All seven public scientific freezes remain ancestors. The separate exact-rational/QR review reproduced all 14 age coefficients and seven normalizations; both offline replays preserved all 28 protected files. The reasoned editorial assessment remains 16/20 and draft, with no human approval.

[Fresh-input run 49058255906](https://github.com/streamentry/OpenHypothesis/actions/runs/49058255906/attempts/1) passed on that exact main revision. The source began absent and matched its pinned bytes/SHA-256 after acquisition. The original zero-fit input stop and amended 14-fit result both verified; all 12 scientific records, 255 tracked files and index state remained unchanged. The downloaded records and an independent Git-object audit are preserved in the [verification archive](../../docs/verification/2026-12-13-gse314817-fresh-inputs/artifact-provenance.json).

[Pages](https://github.com/streamentry/OpenHypothesis/actions/runs/49058255884) and [main CI](https://github.com/streamentry/OpenHypothesis/actions/runs/49058255859) succeeded for the same revision. Actual public HTTPS checks verified 15 HTML pages, 27 resources and all four canonical figures; all five reports remain draft/noindex and outside the sitemap. The [new live record](../../docs/verification/2026-12-13-live-pages.json) retains exact workflow and response evidence.

**Decision:** the computational and live-distribution evidence supports preparing v0.3.0 as an experimental draft package, preserving the scientific limitations and original results. Correct the candidate citation to version 0.3.0 while omitting unobserved publication date/tag/URL; the prior policy otherwise would permanently embed v0.2.0's citation in the new immutable archive. Publication, its exact tag and the observed citation fields will be recorded only after the publisher succeeds. Outside review/use and the producer clarification remain open; the prepared external question is still unsent.

## 13 December: v0.3.0 published and its exact tag reproduced

[PR #20](https://github.com/streamentry/OpenHypothesis/pull/20) merged the release-ready record at `907978a14ea2057943c5645cc127711d1e490ba8`. Following successful [main CI](https://github.com/streamentry/OpenHypothesis/actions/runs/49059026977), the [publisher](https://github.com/streamentry/OpenHypothesis/actions/runs/49059071625) created [v0.3.0](https://github.com/streamentry/OpenHypothesis/releases/tag/v0.3.0) at **02:58:34 UTC** and completed successfully. All four CI jobs and both publisher jobs passed. The tag points to that exact commit; GitHub records a published experimental prerelease. The [durable release proof](../../docs/verification/2026-12-13-v0.3.0-release.json) retains the observations, seven public freeze ancestors and unchanged earlier tags.

The additional [fresh-input run 49059026959](https://github.com/streamentry/OpenHypothesis/actions/runs/49059026959/attempts/1) verified both GSE314817 records at the released commit. The shared source began absent and matched its frozen size/hash; both verifiers passed with all 12 scientific records, 260 tracked files and index state unchanged. The [downloaded artifact and Git-object audit](../../docs/verification/2026-12-13-v0.3.0-gse314817-fresh-inputs/artifact-provenance.json) preserve this observation separately. Earlier hosted and live-site records retain their original source commits and timestamps.

**Decision:** the v0.3.0 operational distribution milestone is complete; the long-term mission remains open. Keep all scientific records as drafts and preserve the opposing descriptive directions without further same-cohort model searches. The next consequential inputs are the GSE291420 producer/export clarification, human domain feedback on the estimand and design, outside reproduction/use, and measurements capable of distinguishing cell composition from cell-intrinsic change. The prepared producer question remains unsent pending authorization; no new process document or analysis is needed merely to extend this completed release cycle.

## 18 December — a falsifiable count-scale prediction

The [17 December decision packet](../../docs/decisions/2026-12-17-owner-decision-packet.md) correctly identified missing producer documentation and domain feedback. One narrower question could still be answered without either. We [published the rules](https://github.com/streamentry/OpenHypothesis/commit/e62601d5bdb6ce289aa16a90e2141f16371ebd71) and checked whether one normalization formula predicts **the entire deposited liver matrix**. No age models, extra transforms or sequencing reads were examined in this test.

All 1,165,725 withheld entries fit the predicted spacing. The [forward prediction](../analyses/OH-0002/count-scale/report.md) passed all 45 factors and 2,331,450 entries. The [exact check](../analyses/OH-0002/count-scale/exact-check.json) and [post-outcome proof](../analyses/OH-0002/count-scale/uniqueness.md) establish one admissible integer matrix under this particular model. Keep the producer label provisional. Prioritize direct comparison of the original integer input or producer code with the candidate fingerprint. [Editorial review](2026-12-18-count-scale-review.md) remains AI-only, 17/20. The [approved request](2026-12-13-gse291420-provenance-request.md) records the initial delivery failure. No outside reproduction, human domain review or biological confirmation has been established.
