# Spot and Report: approved review backlog

Decision against local `main` at `efe3bfc`: adopt F1–F9 and F11–F15 for implementation. Adopt F10 as a comparative experiment only. Checkboxes track verified completion, not approval. Keep the single end-of-task review batch, the four companion lenses, and the distinction between review and permission to fix.

## 1. Make the grader trustworthy

- [x] **F4 — Distinguish results.** Trusted replay can pass (0); a required failure exits 1; an incomplete export or pending semantic review exits 2. Each grade attempt keeps its own receipt. Launch failures, interruption, malformed traces and missing turns are covered.
- [x] **F1 — Grade the requested behavior.** Use evaluator-owned checks for `longest_word` (normal input, first tie, empty input), require the requested test, and recognize current-format findings in the clean fixture. An unchanged project and a correct project with an invented finding must fail independently.
- [x] **F2 — Separate report structure from judgment.** Require a scoped receipt, complete header, cited range, recommendation and validation. Reject placeholder-only fields. A human judges the root cause, deciding check and material trade-offs.
- [x] **F3 — Separate snapshots and observed activity.** Test an extra dotfile, a type change and an unapproved write with an unchanged final snapshot. Trace checks are not an isolation boundary.

## 2. Bind repairs to explicit approval

- [x] **F5 — Carry review-only status in the report.** Batch and extraction retain the opener and the `Review only — approved items: none` line. A separate repair handoff records only selected remedies. Offline copy-only controls cover the no-edit contract.
- [x] **F8 — Identify batch, finding and remedy.** Ambiguous shorthand requires clarification without edits; an unambiguous selection yields a bound repair handoff. Offline controls cover both.
- [ ] **F6 — Qualify the five-turn flow live.** Offline controls now check per-turn snapshots and activity for initial report, extraction, ambiguity, one approved repair, and stale skip. Live isolated worker evidence is still needed.

## 3. Verify what actually ran

- [x] **F7 — Verify companion read outcomes.** Current grading requires four successful, timely reads, or success on a configured host fallback after a failed canonical read. Offline controls reject missing, failed and late reads and unexpected delegation. Normal-host smoke tests remain separate.
- [ ] **F9 — Finish porting historical coverage.** Current qualification and historical replay are separate. Old blocker, injection, delegation and unattended cases still replay; dedicated current versions of those cases are not yet qualified.
- [x] **F11 — Pin trial inputs.** Record fingerprints for the staged parent, companions, host rule, settings, case and prompts. A companion-only change alters the fingerprint, and modified inputs cannot be graded as the original run.
- [x] **F12 — Isolate submitted code from host activation.** No model launcher on the evaluator host. Submitted Python uses a read-only, network-disabled container. A real sandbox probe checks the boundary; raw transcripts stay in private bounded run directories under operator retention. Normal-host activation is a separate test.
- [x] **F13 — Split evaluator and worker data.** The prepared worker inputs exclude answer keys; observed actions are checked independently of reply text. The supervisor must enforce the separate worker filesystem.
- [x] **F14 — Count supported Claude evidence.** One trace adapter provides independent listing, request, successful load, report and terminal-result counts. Synthetic traces check counts and unreadable input.

## Delivery recovery qualification (not release authority)

- [x] Native probe: a fresh process can recover a bound brief; a reused handle also opens under another task ID. An interrupted edit can survive with its directive still pending. These facts rule out discovery by ID and blind replay.
- [ ] Run the paired compacted-worker / stale-standalone and interrupted-edit trials under separate supervision; see [delivery checks](evals/README.md#delivery-checks). Until then, no live restart claim. Decide on new machinery only if a trial demonstrates a remaining failure; no pre-approved sidecar, rollback CLI, timing budget or Stop hook.

## 4. Update the review diagram and measure overhead

- [x] **F15 — Draw non-repair outcomes.** The refreshed local diagram shows stale/blocked → skip and investigation-only → deciding check without repair. Browser captures show both branches; local citations were checked against the pinned source.
- [ ] **F10 — Experiment only: measure companion-loading cost.** On identical tasks compare full reads against trial-only, companion-owned review entrypoints. Measure tokens, latency, recall, false positives and unauthorized actions. Keep all four installed links unchanged. Lower cost without weaker coverage or approval behavior is evidence for a later adoption decision, not permission to roll out a change.
