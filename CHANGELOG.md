# Changelog

## [0.2.0](https://github.com/PyModel/spot-and-report/compare/v0.1.0...v0.2.0) (2026-12-03)


### Features

* **skill:** track linear versions for pull request updates ([#2](https://github.com/PyModel/spot-and-report/issues/2)) ([b8bd458](https://github.com/PyModel/spot-and-report/commit/b8bd45812c4fbc32075ebe90eb40480f9bb4e220))


### Bug Fixes

* publish the npm package under the PyModel scope ([#4](https://github.com/PyModel/spot-and-report/issues/4)) ([1aad227](https://github.com/PyModel/spot-and-report/commit/1aad2274d2d169ac21daa4a48ccd8afc0675f7b8))

## 0.1.0 (2026-12-03)


### Features

* distribute the skill through skills.sh and automate minor releases ([fe48ea4](https://github.com/PyModel/spot-and-report/commit/fe48ea49df1d277b66ad4265926b841ddfa267b3))
* **skill:** publish supervised review routing for coding agents ([4e0a3d5](https://github.com/PyModel/spot-and-report/commit/4e0a3d57c20a1b64169128270c4a49ef8258d1d8))

## Changelog

## Before the first public release

### Review routing

- Deliver the same review through standalone Git-directory receipts and chat, or Firstmate worker task files and keyed inbox decisions. Supervisors skip it. No hook required.
- Distinguish typed findings from candidates. Investigate candidates only on selection; a conflicting directive executes nothing. Recheck behavior at the owner and its neighbour; do not roll back whole files or publish from the review.
- Bind recovery to the original launcher/session and exact batch; reconcile interrupted work before replay or acknowledgement. Add a read-only candidate trial, negative controls and opt-in native Firstmate protocol probes. Live restart behavior remains unqualified.

### Local preview — 2026-12-03

The private development tag was not published. Public versions below 1.0 advance by minor release.

- Start inspecting on the first project-code read. Read four linked companions, follow direct neighbours, and report confirmed findings separately from candidates and coverage gaps.
- Copyable batches and extracted comments state that nothing is approved. Separate repair handoffs identify the selected batch, items and remedies; ambiguous or stale selections do not result in edits.
- Require the smallest verified root-cause repair after approval. Placeholders, symptom masking and workarounds do not count as fixes.
- Add a README, SVG title banner, local check command, and read-only GitHub Actions workflow. The installable archive contains the skill, glossary, and activation instructions—not transcripts, fixtures, or graders.
- Verify and package one clean, pinned revision to a new commit-addressed output. A failed build cannot publish a replacement archive.
- Separate historical replay from current qualification. Remove the host model launcher. Prepare private pinned inputs, require exact ordered turns and snapshots, and execute submitted Python only in a restricted container.
- Check completed skill reads, temporary out-of-scope writes, baseline test preservation, and selective approval across turns. Format checks reject placeholder decisions; evidence and root-cause judgment remain manual.

**Qualification:** Offline controls, the isolation probe and archive verification qualify the local tooling only. No live cross-host or unattended sign-off. See the [backlog](BACKLOG.md).
