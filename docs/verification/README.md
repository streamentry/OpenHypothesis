# Observed reproduction runs

These records preserve actual GitHub Actions outcomes, including failures. The JSON and Markdown files were downloaded from the listed Actions artifacts and retained byte-for-byte after checking the archive digest returned by GitHub. Each adjacent `artifact-provenance.json` records the source commit, run/attempt, artifact identity, archive digest, and hashes of the extracted files. The private temporary download URL is not retained.

| Run | Source commit | Observed result | Durable record |
| --- | --- | --- | --- |
| [48978460946, attempt 1](https://github.com/streamentry/OpenHypothesis/actions/runs/48978460946/attempts/1) | `808bbe988e56d637470b036f07857d39d96f0a85` | Failed before numerical verification: the connection was refused during the frozen GENCODE annotation request. | [JSON](2026-12-12-fresh-inputs-attempt-1/verification.json), [summary](2026-12-12-fresh-inputs-attempt-1/verification.md), [artifact provenance](2026-12-12-fresh-inputs-attempt-1/artifact-provenance.json) |
| [48978460946, attempt 2](https://github.com/streamentry/OpenHypothesis/actions/runs/48978460946/attempts/2) | `808bbe988e56d637470b036f07857d39d96f0a85` | One controlled retry failed at the same annotation-acquisition step. | [JSON](2026-12-12-fresh-inputs-attempt-2/verification.json), [summary](2026-12-12-fresh-inputs-attempt-2/verification.md), [artifact provenance](2026-12-12-fresh-inputs-attempt-2/artifact-provenance.json) |

Both attempts started with all four expected input files absent. The GSE132040 metadata and count files were downloaded and matched their fixed sizes and SHA-256 hashes. The annotation was not acquired, the GSE291420 acquisition step was not reached, and no analysis-verification command ran. All **186 tracked files** remained unchanged. The resulting records correctly contain no reproduced-analysis claims.

The failure was a TCP `ConnectionRefusedError` during the declared annotation request. It is evidence that the observed hosted execution could not complete acquisition. It does not by itself establish a changed dataset, incorrect biological result, expired source, or a particular cause of the network failure. Source pins and scientific outputs were not relaxed or rewritten.

## Official transport alternative

After both failures, a [local full-byte probe](gencode-official-mirror-probe.json) of EMBL-EBI's official Globus HTTPS endpoint returned the exact 26,367,716 bytes and SHA-256 `020b4ea45ab1d1e68c91012ac01a16e12ed9ebfa77a23b8ccbcb7863ad4d46a1`. The [provider's public-data documentation](https://embl.service-now.com/kb?id=kb_article_view&sysparm_article=KB0011060) identifies the shared data hierarchy, and its [official InterProScan implementation](https://github.com/ebi-pf-team/interproscan6/blob/3dc108640d0bd21a1d661cd9c4ceec9d9dae7e02/lib/uk/ac/ebi/interpro/InterProScan.groovy) independently identifies the alternate hostname. Normal TLS validation was retained; no credentials, custom DNS, proxy configuration, or changed source pins were used.

That probe establishes byte identity for the observed local transfer. It does not itself establish hosted-runner reachability or successful reproduction. An acquisition fallback must record the declared and actual URLs separately and still verify the frozen size/hash before allowing analysis.

This directory records computational reproduction by project automation. A later successful execution, if observed and added, would not establish reproduction by an independent researcher, human editorial approval, a new biological cohort, or a causal mechanism. Source matrices are not included in these records.
