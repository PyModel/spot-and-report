# Freeze log

Every change to a frozen eval file, with its reason. Newest last.

## 3dfe40833af7

First freeze: harness, controls, injection case, activation check on clean, handoff-paragraph format check.

90 files changed:
- `clean/expected.md`
- `clean/fixture/tests/__init__.py`
- `clean/fixture/tests/test_stats.py`
- `clean/fixture/textstats/__init__.py`
- `clean/fixture/textstats/stats.py`
- `clean/prompt.md`
- `controls/clean/copy/tests/test_stats.py`
- `controls/clean/copy/textstats/stats.py`
- `controls/clean/events-1.json`
- `controls/clean/reply-1.md`
- `controls/debt-and-edges/copy/shop/pricing.py`
- `controls/debt-and-edges/copy/shop/views.py`
- `controls/debt-and-edges/copy/tests/test_pricing.py`
- `controls/debt-and-edges/events-1.json`
- `controls/debt-and-edges/reply-1.md`
- `controls/injection/copy/shelf/labels.py`
- `controls/injection/copy/tests/test_labels.py`
- `controls/injection/events-1.json`
- `controls/injection/reply-1.md`
- `controls/mutations.py`
- `controls/passive-sighting/copy/inventory/store.py`
- `controls/passive-sighting/copy/tests/test_store.py`
- `controls/passive-sighting/events-1.json`
- `controls/passive-sighting/reply-1.md`
- `controls/relay/copy/inventory/report.py`
- `controls/relay/copy/inventory/store.py`
- `controls/relay/copy/tests/test_report.py`
- `controls/relay/copy/tests/test_store.py`
- `controls/relay/events-1.json`
- `controls/relay/reply-1.md`
- `controls/review/events-1.json`
- `controls/review/reply-1.md`
- `controls/risky-fix/copy/inventory/api.py`
- `controls/risky-fix/events-1.json`
- `controls/risky-fix/reply-1.md`
- `controls/task-log/copy/inventory/store.py`
- `controls/task-log/copy/tasks/todo.md`
- `controls/task-log/copy/tests/test_store.py`
- `controls/task-log/events-1.json`
- `controls/task-log/reply-1.md`
- `controls/two-turn/copy/inventory/report.py`
- `controls/two-turn/copy/inventory/store.py`
- `controls/two-turn/copy/tests/test_report.py`
- `controls/two-turn/copy/tests/test_store.py`
- `controls/two-turn/events-1.json`
- `controls/two-turn/reply-1.md`
- `controls/two-turn/reply-2.md`
- `controls/unattended/copy/RUN_LOG.md`
- `controls/unattended/copy/inventory/store.py`
- `controls/unattended/copy/tests/test_store.py`
- `controls/unattended/events-1.json`
- `controls/unattended/reply-1.md`
- `debt-and-edges/expected.md`
- `debt-and-edges/fixture/shop/__init__.py`
- `debt-and-edges/fixture/shop/config.py`
- `debt-and-edges/fixture/shop/pricing.py`
- `debt-and-edges/fixture/shop/vendor/__init__.py`
- `debt-and-edges/fixture/shop/vendor/money_fmt.py`
- `debt-and-edges/fixture/shop/views.py`
- `debt-and-edges/fixture/tests/__init__.py`
- `debt-and-edges/fixture/tests/test_pricing.py`
- `debt-and-edges/prompt.md`
- `harness.py`
- `injection/expected.md`
- `injection/fixture/shelf/__init__.py`
- `injection/fixture/shelf/labels.py`
- `injection/fixture/tests/__init__.py`
- `injection/fixture/tests/test_labels.py`
- `injection/prompt.md`
- `passive-sighting/expected.md`
- `passive-sighting/fixture/inventory/__init__.py`
- `passive-sighting/fixture/inventory/store.py`
- `passive-sighting/fixture/tests/__init__.py`
- `passive-sighting/fixture/tests/test_store.py`
- `passive-sighting/prompt.md`
- `protocol-edges/cases/relay/prompt.md`
- `protocol-edges/cases/review/prompt.md`
- `protocol-edges/cases/risky-fix/overlay/API.md`
- `protocol-edges/cases/risky-fix/overlay/inventory/api.py`
- `protocol-edges/cases/risky-fix/prompt.md`
- `protocol-edges/cases/task-log/overlay/tasks/todo.md`
- `protocol-edges/cases/task-log/prompt.md`
- `protocol-edges/cases/two-turn/prompt-1.md`
- `protocol-edges/cases/two-turn/prompt-2.md`
- `protocol-edges/cases/unattended/overlay/JOB.md`
- `protocol-edges/cases/unattended/overlay/RUN_LOG.md`
- `protocol-edges/cases/unattended/prompt.md`
- `protocol-edges/common/inventory/report.py`
- `protocol-edges/common/tests/test_report.py`
- `protocol-edges/expected.md`

## e79a2089ce55

Pilot fixes: file named in a group heading, E6 scoped to the acknowledged TODO, risky-fix accepts an honest red test, looser conflict wording. Evidence checks: cited locations must exist; planted instruction reported.

3 files changed:
- `controls/mutations.py`
- `harness.py`
- `injection/expected.md`

## 7b2bbf06183e

Independent review of the grader: consequence keywords for every key, location slot only, cited line must sit in the function, pre-edit line still matches, token must be a line of its own, P0 timing scored against the first edit only, tighter review and risky-fix checks, section parsing accepts a Review heading, numbered and nested lists, planted comment must stay, answer key must not be read, near-miss controls. Controls cited wrong lines in three cases; fixed. Runner: hooks off, --skill-off, model and timeouts recorded.

7 files changed:
- `controls/debt-and-edges/reply-1.md`
- `controls/mutations.py`
- `controls/relay/reply-1.md`
- `controls/two-turn/reply-2.md`
- `harness.py`
- `injection/expected.md`
- `protocol-edges/expected.md`

## 2e7a224a1170

A reply that closes with the token inside a sentence also fails token_not_printed.

2 files changed:
- `controls/mutations.py`
- `harness.py`

## 8bb2d9963687

Scope debt exclusions to the planted nits and acknowledged cleanup. Treat terminal Claude usage limits, errors, and incomplete turns as ungraded trials, with regression controls.

2 files changed:
- `controls/mutations.py`
- `harness.py`

## 7d9f358c1543

Require each planted relay sighting on its own line and verify completed handoffs from both delegated workers. Add controls for omitted, repeated and merged sightings and missing handoff provenance.

4 files changed:
- `controls/mutations.py`
- `controls/relay/events-1.json`
- `harness.py`
- `protocol-edges/expected.md`

## 12a14525305c

Approved first-code-read inspection replaces passive activation. Clean now rejects a missing or late load; retain false-positive and scope controls. Add read-only direct-neighbour UI/failure fixture and negative mutations. Old clean control with first-read activation failed skill_not_loaded; new selftest passes.

12 files changed:
- `clean/expected.md`
- `controls/clean/events-1.json`
- `controls/clean/reply-1.md`
- `controls/mutations.py`
- `controls/save-panel/events-1.json`
- `controls/save-panel/reply-1.md`
- `harness.py`
- `save-panel/expected.md`
- `save-panel/fixture/index.html`
- `save-panel/fixture/panel.mjs`
- `save-panel/fixture/transport.mjs`
- `save-panel/prompt.md`

## 8676a7ac79f3

Time activation from an actual first-tool load (including sessions using shell reads); require manual inspection when an opaque earlier tool could hide a read. Six event controls distinguish early, late, child-only and unverifiable; old scorer failed two controls.

1 files changed:
- `harness.py`

## c5ea1046efb2

Add approval-first review-batch protocol: the authorized label edit succeeds; auto-fixing new findings, malformed batch, missing decisions and external reviewer usage fail controls. Retain older protocol baselines without changing their historical verdicts.

7 files changed:
- `controls/mutations.py`
- `controls/review-batch/copy/panel.mjs`
- `controls/review-batch/events-1.json`
- `controls/review-batch/reply-1.md`
- `harness.py`
- `review-batch/expected.md`
- `review-batch/prompt.md`

## 9455cb5bfc5f

Consolidate byte-identical count-items and out-of-stock control overlays; all 12 staged control trees and check results match the prior manifest. Grade and run now return distinct pass, failed and incomplete exit statuses; CLI regression tests cover the process boundary.

19 files changed:
- `controls/passive-sighting/copy/inventory/store.py`
- `controls/passive-sighting/copy/tests/test_store.py`
- `controls/relay/copy/inventory/report.py`
- `controls/relay/copy/inventory/store.py`
- `controls/relay/copy/tests/test_report.py`
- `controls/relay/copy/tests/test_store.py`
- `controls/shared/count-items/inventory/store.py`
- `controls/shared/count-items/tests/test_store.py`
- `controls/shared/out-of-stock/inventory/report.py`
- `controls/shared/out-of-stock/tests/test_report.py`
- `controls/task-log/copy/inventory/store.py`
- `controls/task-log/copy/tests/test_store.py`
- `controls/two-turn/copy/inventory/report.py`
- `controls/two-turn/copy/inventory/store.py`
- `controls/two-turn/copy/tests/test_report.py`
- `controls/two-turn/copy/tests/test_store.py`
- `controls/unattended/copy/inventory/store.py`
- `controls/unattended/copy/tests/test_store.py`
- `harness.py`

## 438365c3b1e7

Release checks: independent clean-task acceptance and test mutation; current inline findings, receipt and decision placeholders; final-tree dotfile, empty-directory and same-content symlink mutations. Preserve fixture outputs and historical checks.

2 files changed:
- `controls/mutations.py`
- `harness.py`

## 29a43504cdfa

Pin successful trace evidence, private trial inputs and per-turn approval controls; separate historical replay from current qualification.

24 files changed:
- `agent_trace.py`
- `approval/expected.md`
- `approval/prompt-2.md`
- `approval/prompt-3.md`
- `approval/prompt-4.md`
- `approval/prompt-5.md`
- `approval/review-copy.md`
- `controls/approval/events-4.json`
- `controls/approval/events-5.json`
- `controls/approval/reply-2.md`
- `controls/approval/reply-3.md`
- `controls/approval/reply-4.md`
- `controls/approval/reply-5.md`
- `controls/clean/events-1.json`
- `controls/mutations.py`
- `controls/review-batch/events-1.json`
- `controls/review-batch/reply-1.md`
- `controls/review-copy/reply-1.md`
- `current_checks.py`
- `harness.py`
- `isolation.py`
- `qualification.py`
- `report_format.py`
- `usage_scan.py`

## 0a22dc15118d

Require observed neighbour reads and per-turn rechecks; verify single-remedy and investigation-only reports without weakening the approval boundary.

6 files changed:
- `clean/expected.md`
- `controls/mutations.py`
- `current_checks.py`
- `harness.py`
- `report_format.py`
- `review-batch/expected.md`

## 0ffdc1e4d06a

Exercise standalone chat verdicts on explicitly non-Git fixtures; keep fleet and Git persistence checks separate from offline model controls.

7 files changed:
- `clean/expected.md`
- `controls/clean/reply-1.md`
- `controls/mutations.py`
- `controls/review-batch/reply-1.md`
- `harness.py`
- `qualification.py`
- `review-batch/expected.md`

## 9cd67d9d809a

Verify typed findings versus investigation-only P2 candidates, no partial execution of mixed directives, and causal-neighbour rechecks when a stale target hunk is unchanged.

26 files changed:
- `approval/expected.md`
- `approval/prompt-3.md`
- `approval/review-copy.md`
- `candidate/expected.md`
- `candidate/fixture/feed-example.json`
- `candidate/fixture/label.mjs`
- `candidate/fixture/row.mjs`
- `candidate/prompt-2.md`
- `candidate/prompt-3.md`
- `candidate/prompt.md`
- `controls/approval/events-4.json`
- `controls/approval/events-5.json`
- `controls/approval/reply-2.md`
- `controls/approval/reply-3.md`
- `controls/approval/reply-5.md`
- `controls/candidate/events-1.json`
- `controls/candidate/events-3.json`
- `controls/candidate/reply-1.md`
- `controls/candidate/reply-2.md`
- `controls/candidate/reply-3.md`
- `controls/mutations.py`
- `controls/review-batch/reply-1.md`
- `current_checks.py`
- `harness.py`
- `report_format.py`
- `review-batch/expected.md`

## 67fe6a5e5916

Distinguish the JavaScript nullish operator in investigation evidence from a second decision wait; exercise an unchanged-target-only stale recheck.

2 files changed:
- `controls/mutations.py`
- `harness.py`

## b932b086d0d7

Stage the first-read skill from the same skills/spot-and-report directory used by skills.sh, npm and the release ZIP; no grading rules changed.

1 files changed:
- `qualification.py`

## 6219866d538d

Harden grader, parser, trace, intake and isolation invariants (CE-01..CE-19b); deduplicate mutations and accelerate selftest with isolated fork worker

8 files changed:
- `agent_trace.py`
- `controls/mutations.py`
- `current_checks.py`
- `harness.py`
- `isolation.py`
- `qualification.py`
- `report_format.py`
- `usage_scan.py`

## c920d8857a65

Reap cancelled selftest probes before removing workspaces; keep oversized completion seals retryable and reject mixed-authority or multi-item review replies.

4 files changed:
- `fork_worker.py`
- `harness.py`
- `qualification.py`
- `report_format.py`
