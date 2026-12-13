# Publishing an operational research prerelease

The [Research prerelease workflow](../.github/workflows/release.yml) turns a reviewed release decision into a versioned GitHub distribution of the exact commit that passed CI. It publishes an **experimental prerelease**, retaining the scientific records' editorial status and measurement limits. A software/research package release is not human scientific review, biological confirmation or completion of the project's longer-term adoption and validation mission.

The [release manifest](../release-manifest.json) records the explicit publication decision. [v0.3.0](https://github.com/streamentry/OpenHypothesis/releases/tag/v0.3.0) was published on 13 December 2026 at `907978a14ea2057943c5645cc127711d1e490ba8` after [successful main CI](https://github.com/streamentry/OpenHypothesis/actions/runs/49059026977). The [publisher](https://github.com/streamentry/OpenHypothesis/actions/runs/49059071625), exact tag target, published experimental prerelease, release-body provenance, and fresh-input reproduction at that revision were verified. The [durable release record](verification/2026-12-13-v0.3.0-release.json) preserves the observations. The [v0.2.0 record](verification/2026-12-12-v0.2.0-release.json) remains historical; v0.1.0 and v0.2.0 tags remain unchanged. Readiness is reset to `false` for subsequent work. Prepare a new version explicitly before enabling it again; existing version tags must not be moved.

## Release procedure

1. Complete the [operational release checklist](release-checklist.md), including exact analysis provenance, verification, source terms, review status and actual findings. Retain negative and contradictory results and unresolved measurement limitations.
2. Write the version's Markdown release notes in the repository. The initial manifest points to `release-notes.md`. Include what is delivered, the principal results, limitations, reproducibility entry points and unresolved gates. Do not announce a live site, DOI, reviewed scientific finding or independent confirmation without evidence.
3. In `release-manifest.json`, set a new numeric semantic version such as `v0.1.0`, the checked-in notes path, `prerelease: true` and explicitly `ready: true`. The supported schema has exactly five fields: `schemaVersion`, `ready`, `version`, `releaseNotes`, and `prerelease`.
4. Merge the reviewed candidate into `main`. The complete **Research checks** workflow must succeed for that main-branch push. A green pull-request check does not publish anything.
5. Inspect the **Research prerelease** run and its actual GitHub release URL. Verify that its tag resolves to the recorded successful CI SHA and that notes retain the research's limitations. Only then record the observed publication date, tag commit and release URL in the durable release record and subsequent citation metadata.

Before merging a new release candidate, set `CITATION.cff` to its intended package `version`, matching the manifest without the `v` prefix. Remove stale `date-released`, `commit` and release-specific `url` fields rather than carrying an earlier release's identity into the immutable new tag. Those fields are optional in the [official CFF 1.2.0 schema](https://citation-file-format.github.io/1.2.0/schema.json); the version describes the software package and does not assert that publication has occurred. Keep the stable repository URL and scientific-status message. After verified publication, stamp the observed optional fields on subsequent `main` and preserve the full release evidence. Never retag an existing release to fill them.

The release notes path must be a regular, nonsymlink Markdown file within the checked-out repository. Absolute paths, parent traversal, hidden-prefix paths and shell expressions are rejected. Paths are parsed as data and are never executed. Notes can be absent while readiness is false; setting readiness true requires a nonempty file.

After publication, set `ready` back to false in subsequent work until another version is ready. A later main commit that retains an already-used ready version will fail safely because that tag points to an earlier SHA. Bump the version for a new release; never move an existing tag to make a check pass.

## What the workflow verifies

| Gate | Behavior |
| --- | --- |
| Trigger | Only completion of the workflow named `Research checks`, filtered to `main` |
| Origin and event | Same repository, `push` event, `main` branch, completed status, successful conclusion |
| Current revision | Read `refs/heads/main` and require its SHA to equal the tested `head_sha`; check again before creating a tag or release |
| Source checkout | Check out the tested SHA, with credentials not persisted; do not use `GITHUB_SHA` from the later `workflow_run` event as the tested revision |
| Explicit decision | Require strict manifest schema, `ready: true`, a numeric `vX.Y.Z` version and `prerelease: true` |
| Notes integrity | Read notes from that checkout; verify manifest and notes SHA-256 values again in the publisher job |
| Publication | Create a tag at the tested SHA and an experimental prerelease with source-commit and successful-CI links |
| Existing version | Resolve lightweight or annotated tags to their commit; never move a tag, update a release or overwrite notes |

If a tag already resolves to the same tested SHA and its published prerelease already exists, rerunning is an idempotent no-op. A tag at another SHA fails. An existing draft/stable release, missing tag or ambiguous release state fails rather than silently changing someone else's release. If tag creation succeeds but release creation fails, a rerun for the same still-current tested commit can create the missing release. Preserve evidence of partial failures; do not delete or retag automatically.

Current-main checks occur immediately before publication calls. GitHub's reference and release APIs are separate operations; an unrelated later main-branch push does not move the version tag. This workflow preserves existing tags and never substitutes a new head for the tested commit; it does not change repository tag-protection settings.

## Privileges and pull-request isolation

The preparation job has only `contents: read`. Only the publisher job has `contents: write`, and that job requires a validated explicit release decision. Official checkout and GitHub Script actions are pinned to full commit SHAs. The workflow uses the repository's ordinary `GITHUB_TOKEN`; it requires no personal access token, additional secret, external service or permission workaround.

`workflow_run` can receive privileges that the triggering workflow did not have. Therefore the publisher explicitly excludes pull-request and fork runs, executes no checked-in repository scripts, installs no project dependencies, restores no cache and downloads no CI/PR artifact. Release inputs come only from the successful same-repository main commit. GitHub's [workflow-run documentation](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#workflow_run) and [secure-use reference](https://docs.github.com/en/actions/reference/security/secure-use) explain this trust boundary.

Existing repository or organization policies may restrict release creation or tag names. A denial remains a failed gate; do not add a personal token, widen unrelated permissions or bypass repository protection. See the official [release API](https://docs.github.com/en/rest/releases/releases#create-a-release) and [Git reference API](https://docs.github.com/en/rest/git/refs#create-a-reference) for the supported operations.

## GitHub release and website deployment are separate

A GitHub prerelease provides a version tag, release notes and GitHub's source archives. It does not activate GitHub Pages, change repository settings or establish that a website is live. Pages requires its own configuration, successful deployment and direct public-URL checks. This repository completed those separate steps on 12 December 2026: [the site](https://streamentry.github.io/OpenHypothesis/) and [its deployment proof](verification/2026-12-12-live-pages.json) are verified. Follow the [deployment guide](deployment.md) for current trigger behavior, first-time setup and verification after changes.

## Validation before enabling readiness

Review the workflow's origin/event/current-head checks and immutable-tag logic. Validate YAML and embedded JavaScript syntax, then exercise simulated API responses for readiness false, malformed manifests, unsafe paths, stale main, a different existing tag, a matching existing prerelease and a new prerelease. These checks must not call mutating remote APIs. Actual publication remains gated on the reviewed manifest and successful main CI; a local simulation is not evidence that a release has been published.
