# Observed reproduction runs

These records preserve actual GitHub Actions outcomes, including failures. In the reproduction-attempt subdirectories, `verification.json` and `verification.md` were downloaded from the listed Actions artifacts and retained byte-for-byte after checking the archive digest returned by GitHub. Each adjacent `artifact-provenance.json` records the source commit, run/attempt, artifact identity, archive digest, and hashes of the extracted files. The private temporary download URL is not retained. The separate mirror probe and live-website record below are direct observations, not downloaded Actions artifacts.

| Run | Source commit | Observed result | Durable record |
| --- | --- | --- | --- |
| [48978460946, attempt 1](https://github.com/streamentry/OpenHypothesis/actions/runs/48978460946/attempts/1) | `808bbe988e56d637470b036f07857d39d96f0a85` | Failed before numerical verification: the connection was refused during the frozen GENCODE annotation request. | [JSON](2026-12-12-fresh-inputs-attempt-1/verification.json), [summary](2026-12-12-fresh-inputs-attempt-1/verification.md), [artifact provenance](2026-12-12-fresh-inputs-attempt-1/artifact-provenance.json) |
| [48978460946, attempt 2](https://github.com/streamentry/OpenHypothesis/actions/runs/48978460946/attempts/2) | `808bbe988e56d637470b036f07857d39d96f0a85` | One controlled retry failed at the same annotation-acquisition step. | [JSON](2026-12-12-fresh-inputs-attempt-2/verification.json), [summary](2026-12-12-fresh-inputs-attempt-2/verification.md), [artifact provenance](2026-12-12-fresh-inputs-attempt-2/artifact-provenance.json) |
| [48980446026, attempt 1](https://github.com/streamentry/OpenHypothesis/actions/runs/48980446026/attempts/1) | `c421ee8a9cd37527e41c92ce9954f3fdb1325697` | Verified all four records from four freshly acquired pinned inputs; original annotation endpoint succeeded on the first attempt. | [JSON](2026-12-12-fresh-inputs-success/verification.json), [summary](2026-12-12-fresh-inputs-success/verification.md), [artifact provenance](2026-12-12-fresh-inputs-success/artifact-provenance.json) |

Both failed attempts started with all four expected input files absent. The GSE132040 metadata and count files were downloaded and matched their fixed sizes and SHA-256 hashes. The annotation was not acquired, the GSE291420 acquisition step was not reached, and no analysis-verification command ran. All **186 tracked files** remained unchanged. The resulting records correctly contain no reproduced-analysis claims.

The failure was a TCP `ConnectionRefusedError` during the declared annotation request. It is evidence that the observed hosted execution could not complete acquisition. It does not by itself establish a changed dataset, incorrect biological result, expired source, or a particular cause of the network failure. Source pins and scientific outputs were not relaxed or rewritten.

## Successful fresh-input execution

The [successful record](2026-12-12-fresh-inputs-success/verification.json) completed on 12 December 2026 with Python 3.12.16, NumPy 2.3.5 and SciPy 1.17.0. All four source paths were absent before acquisition. Each downloaded file matched its frozen byte count and SHA-256:

| Source | Bytes | Verified SHA-256 |
| --- | ---: | --- |
| GSE132040 metadata | 17,294 | `d2cb023abc8399401e227da38d040a15ab4395cee10dca36a812fa59399b4430` |
| GSE132040 counts | 40,106,215 | `f42e5df6722093f85bd3bd6c2d09823a24a2cbd94894452edffb55f2e159fc65` |
| GENCODE M19 annotation | 26,367,716 | `020b4ea45ab1d1e68c91012ac01a16e12ed9ebfa77a23b8ccbcb7863ad4d46a1` |
| GSE291420 supplied-value matrix | 6,336,587 | `ac51111d4573346d573c40209593b88915d88485079861478940b7087708f909` |

The acquisition command and all four verification commands exited with code 0. The preserved outcomes are `analysis_infeasible` for the original 35-sample analysis, `contradiction` with provisional measurement for the 45-sample supplied-value repeat, `inconclusive` for the 33-sample exploratory follow-up, and `negative_relative_association` for the post-outcome ratio diagnostic on the same 45 animals. All **sixteen published artifact hashes** matched before and after execution. The aggregate snapshots of all **195 tracked files** also matched, with no changed paths.

The annotation record contains **one successful request to the original EBI HTTPS URL**, with the requested and final URLs identical, HTTP 200 and the exact frozen bytes. No retry or mirror transfer occurred in this run. It therefore provides no hosted execution evidence for the fallback path, and it does not explain the earlier failures.

The ratio command verified the Git-backed three-gene derived values already associated with the supplied-value repeat; it did not re-extract values from a new raw matrix. The separate Table S1 workbook measurement-audit engine was not included in this run. Computational agreement leaves the original infeasibility, exploratory status, normalization uncertainty and lack of independent human reproduction unchanged.

## Official transport alternative

After both failures, a [local full-byte probe](gencode-official-mirror-probe.json) of EMBL-EBI's official Globus HTTPS endpoint returned the exact 26,367,716 bytes and SHA-256 `020b4ea45ab1d1e68c91012ac01a16e12ed9ebfa77a23b8ccbcb7863ad4d46a1`. The [provider's public-data documentation](https://embl.service-now.com/kb?id=kb_article_view&sysparm_article=KB0011060) identifies the shared data hierarchy, and its [official InterProScan implementation](https://github.com/ebi-pf-team/interproscan6/blob/3dc108640d0bd21a1d661cd9c4ceec9d9dae7e02/lib/uk/ac/ebi/interpro/InterProScan.groovy) independently identifies the alternate hostname. Normal TLS validation was retained; no credentials, custom DNS, proxy configuration, or changed source pins were used.

That probe establishes byte identity for the observed local transfer. It does not itself establish hosted-runner reachability or successful reproduction. An acquisition fallback must record the declared and actual URLs separately and still verify the frozen size/hash before allowing analysis.

This directory records computational reproduction by project automation. The observed successful execution does not establish reproduction by an independent researcher, human editorial approval, a new biological cohort, or a causal mechanism. Source matrices are not included in these records.

## Live website observation

[2026-12-12-live-pages.json](2026-12-12-live-pages.json) records direct public HTTPS checks after [Pages run 48979324721](https://github.com/streamentry/OpenHypothesis/actions/runs/48979324721) deployed `2927aa10a9147611e6428a064a93222e57dc35ee`. All 24 fetched same-origin URLs, including 13 HTML pages, returned HTTP 200. The rendered verifier checked canonical/base URLs, complete report content, draft/noindex treatment, JSON/RSS, sitemap and local links. Three figure hashes matched the canonical bytes. Feedback links reached GitHub's authentication page with the intended issue templates; nothing was submitted.

This JSON was generated from the live responses and GitHub deployment evidence. It was not produced by the reproduction workflow. It records one observation period and explicitly excludes browser visual review, assistive-technology review, future availability guarantees and scientific validation.

## Published v0.2.0 release

[2026-12-12-v0.2.0-release.json](2026-12-12-v0.2.0-release.json) preserves the observed GitHub release, exact tag target, successful main CI and publisher jobs, checked-in/published note hashes, original v0.1.0 tag, and archival retention of all five public protocol freezes. It is a post-publication observation of [v0.2.0](https://github.com/streamentry/OpenHypothesis/releases/tag/v0.2.0), not a claim that the earlier fresh-input run executed this later documentation/history commit. Its unchanged code/scientific-path check records that relationship explicitly.


## 13 December 2026 — GSE314817 fresh-input reproduction

[Run 49058255906, attempt 1](https://github.com/streamentry/OpenHypothesis/actions/runs/49058255906/attempts/1) passed at `2a806da3deca147c477cf410e097473592150f74`. The shared 80,287,289-byte input was absent initially, then matched its frozen SHA-256. The preserved v1 input stop and separately amended 14-fit descriptive result both passed read-only verification. All 12 scientific artifacts and all 255 tracked-file contents remained unchanged; the index matched HEAD before and after.

The [original JSON](2026-12-13-gse314817-fresh-inputs/verification.json) and [Markdown](2026-12-13-gse314817-fresh-inputs/verification.md) are byte-identical to the downloaded compact artifact. The [artifact provenance](2026-12-13-gse314817-fresh-inputs/artifact-provenance.json) records the successful run/jobs, archive identity, file hashes and independent comparison with the source Git objects. No raw matrix or signed download URL is archived. These are two computational records on the same animals, not two biological replications or outside review.


The [13 December live-site record](2026-12-13-live-pages.json) verifies 15 HTML pages, 27 resources, four byte-identical figures and five draft/noindex reports at the same source commit. [Candidate citation validation](2026-12-13-v0.3.0-citation-candidate.json) records the v0.3.0 package version without claiming publication before it happens.

## Published v0.3.0 and exact-tag fresh-input verification

[2026-12-13-v0.3.0-release.json](2026-12-13-v0.3.0-release.json) records the actual [v0.3.0 release](https://github.com/streamentry/OpenHypothesis/releases/tag/v0.3.0), published at 02:58:34 UTC on 13 December 2026, with tag target `907978a14ea2057943c5645cc127711d1e490ba8`. [Main CI](https://github.com/streamentry/OpenHypothesis/actions/runs/49059026977) and [publisher jobs](https://github.com/streamentry/OpenHypothesis/actions/runs/49059071625) succeeded for that commit. The experimental prerelease retains all seven public scientific freezes and the unchanged earlier release tags.

An additional [fresh-input run 49059026959, attempt 1](https://github.com/streamentry/OpenHypothesis/actions/runs/49059026959/attempts/1) ran at this exact tag target, tree `ba0977cc11dc9122fbc373e37c715cddb390b7a3`. Its source was absent initially, then matched the pinned 80,287,289 bytes and SHA-256. Both read-only verifiers exited successfully; the original zero-fit stop and amended 14-fit descriptive result remain separate. All 12 scientific artifact hashes match the released Git objects; all 260 tracked files and staged content were unchanged.

The [downloaded JSON](2026-12-13-v0.3.0-gse314817-fresh-inputs/verification.json), [Markdown](2026-12-13-v0.3.0-gse314817-fresh-inputs/verification.md) and [artifact provenance](2026-12-13-v0.3.0-gse314817-fresh-inputs/artifact-provenance.json) preserve the new run independently of the earlier candidate evidence. No prior record was overwritten or assigned a later source commit. These observations establish computational distribution and reproduction by project automation; they do not supply human scientific approval or outside researcher use.
