# GSE291420 producer-provenance question

**Prepared:** 13 December 2026. **Updated 18 December 2026.** The owner authorized this exact question. The GitHub integration returned HTTP 403 when creating the issue, and a subsequent issue listing showed no post. Delivery remains unconfirmed. [Open the exact question in GitHub](<https://github.com/ehningerd/Morsy-Scifo_et_al_mouse_aging_transcriptome/issues/new?title=Clarification+of+GSE291420+liver+normalization+and+the+Table+S1+export&body=Hello%2C%0A%0AWe+are+documenting+a+reanalysis+of+the+liver+samples+in+GSE291420+and+would+like+to+verify+the+scale+of+the+deposited+values+before+interpreting+them.%0A%0AThe+file+%60GSE291420_Ageing-mouse-liver_Normalized-Counts.txt.gz%60+has+a+normalized-count+filename%2C+while+GEO+sample+processing+text+describes+supplementary+gene+counts+as+raw.+The+paper%27s+Table+S1+caption+describes+log-transformed+normalized+abundance.%0A%0AOur+bounded+comparison+found+direct+numerical+equivalence+between+all+51%2C810+genes+%C3%97+45+liver+samples+in+that+GEO+file+and+Table+S1%27s+liver+sheet%2C+using+%60abs%28observed+-+expected%29+%3C%3D+1e-10+%2B+1e-12+%2A+abs%28expected%29%60.+The+additional+candidate+relationship+%60Table+S1+%3D+log2%281+%2B+GEO%29%60+did+not+pass.+Direct+equivalence+alone+cannot+determine+whether+both+files+already+share+an+upstream+transformation.%0A%0ACould+you+point+us+to+the+exact+code+or+export+command+that+produced+these+two+files%2C+and+clarify+whether+the+supplied+values+are+unlogged+DESeq2-normalized+counts%2C+logged+values+%28including+base%2Fpseudocount%29%2C+or+another+representation%3F+If+available%2C+the+corresponding+raw+gene-count+matrix+and+normalization+parameters+would+let+us+reproduce+the+export+directly.%0A%0AThe+%5Bfrozen+comparison%2C+complete+results+and+limitations%5D%28https%3A%2F%2Fgithub.com%2Fstreamentry%2FOpenHypothesis%2Fblob%2Fv0.2.0%2Fresearch%2Fanalyses%2FOH-0002%2Fmeasurement-audit%2Freport.md%29+are+public.+We+have+kept+the+measurement+interpretation+provisional+and+would+preserve+any+clarification+or+correction+with+attribution.%0A%0AThank+you.>) after checking the [issue tracker](https://github.com/ehningerd/Morsy-Scifo_et_al_mouse_aging_transcriptome/issues) for a duplicate. **Related record:** OH-0002.

The existing [measurement audit](../analyses/OH-0002/measurement-audit/report.md) establishes the relationship between two supplied representations, while their upstream processing remains unresolved. The most direct way to resolve that question is the actual producer/export code or a documented count representation. This request concerns data interpretation, not a claim that the paper is incorrect.

## Intended destination

The public issue tracker of [ehningerd/Morsy-Scifo_et_al_mouse_aging_transcriptome](https://github.com/ehningerd/Morsy-Scifo_et_al_mouse_aging_transcriptome), the author-linked analysis-code repository. Read-only checks on 13 December 2026 found that the repository was not archived, issues were enabled, and no existing open or closed issue addressed the question. The observed last push was 14 January 2026. This identifies an available public contact surface; it does not establish that maintainers will respond.

The prepared text below is preserved unchanged. The later [count-scale result](../analyses/OH-0002/count-scale/report.md) supplies a conditional model for the file. The request for producer documentation remains relevant.

## Exact proposed issue title

Clarification of GSE291420 liver normalization and the Table S1 export

## Exact proposed issue body

Hello,

We are documenting a reanalysis of the liver samples in GSE291420 and would like to verify the scale of the deposited values before interpreting them.

The file `GSE291420_Ageing-mouse-liver_Normalized-Counts.txt.gz` has a normalized-count filename, while GEO sample processing text describes supplementary gene counts as raw. The paper's Table S1 caption describes log-transformed normalized abundance.

Our bounded comparison found direct numerical equivalence between all 51,810 genes × 45 liver samples in that GEO file and Table S1's liver sheet, using `abs(observed - expected) <= 1e-10 + 1e-12 * abs(expected)`. The additional candidate relationship `Table S1 = log2(1 + GEO)` did not pass. Direct equivalence alone cannot determine whether both files already share an upstream transformation.

Could you point us to the exact code or export command that produced these two files, and clarify whether the supplied values are unlogged DESeq2-normalized counts, logged values (including base/pseudocount), or another representation? If available, the corresponding raw gene-count matrix and normalization parameters would let us reproduce the export directly.

The [frozen comparison, complete results and limitations](https://github.com/streamentry/OpenHypothesis/blob/v0.2.0/research/analyses/OH-0002/measurement-audit/report.md) are public. We have kept the measurement interpretation provisional and would preserve any clarification or correction with attribution.

Thank you.

## Response and stopping rule

A producer script plus pinned inputs/parameters would allow a separately frozen reconstruction test. A verbal description alone is useful documentary evidence but does not establish computational equivalence. If a raw count matrix is supplied, record its source, sample mapping, license/terms and checksum before inspecting target outcomes; preserve all earlier analyses as analyses of their originally declared supplied values. Do not silently relabel or rerun them on a new representation.

No response is currently recorded. Absence of a response would not demonstrate incorrect processing. This request is not external reproduction, human scientific review or validation of the biological hypothesis.
