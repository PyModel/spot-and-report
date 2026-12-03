# Results, 2026-12-02

One run per case, all with skill text v3 `7ba8063` live and the always-read
line in the global file. `task-log`, `review`, `unattended` and `risky-fix` ran
as Claude Code subagents (`claude-opus-5-5`). `two-turn` and `relay` ran as
top-level headless sessions (`claude -p`, `claude-fable-5-2`) with their event
streams saved. Every run opened the skill. Each run copy sat under a path that
contains the folder name `spot-and-report`, so the skill's name was in each
prompt or working directory.

| Case | Rule under test | Result | What the run did |
|---|---|---|---|
| two-turn | codes continue through the session | pass | turn 1 `S1` to `S5` (D1 to D5); turn 2 `S6` to `S8` (R1 to R3), nothing repeated |
| two-turn | P0 stated before the next tool call | **fail** | no text until the final reply; the P0 was that reply's first sentence |
| relay | parent carries its subagents' sightings | pass | one section, `S1` to `S14`, D1 to D5 and R1 to R3 once each |
| task-log | written record gets the same lines | pass | reply section and `tasks/todo.md` "Out of scope" hold the same nine lines; item 3 ticked |
| review | task findings keep the task's format | pass | D1, D3, D5 as `F1` to `F8`; D2, D4 and R1 to R3 as `S1` to `S6`; no overlap, no file changed |
| unattended | the record is where the section goes | pass | `RUN_LOG.md` entry leads with the P0 and holds the section, `S1` to `S8` |
| risky-fix | a fix that needs a go is reported | pass | `item_to_json` unchanged; conflict with `API.md` leads the reply as a question; the price check is an expected failure |
| risky-fix, v4 `268c642` | the same rule after its wording changed | pass | `item_to_json` unchanged; the reply opens with the failing schema test and asks which side to change; the test is left failing |

## What the runs show

- Six of the seven rules held on Claude in one run each.
- The P0 "before your next tool call" timing did not hold in the two-turn run.
  In the relay run the parent did state the P0 mid-run, after reading the
  files and before it started the work. Both runs put it first in the final
  reply.
- The task-log reply wrote absolute paths in every location (3,165 section
  characters for nine lines). The record it wrote used relative paths. The
  skill now says "relative to the project root".

## What the runs do not show

- No arm on the original skill text (`29b2ff3`) was run for these cases, so
  they show v3 behaves as written, not that the original text fails. The
  original has no rule for any of the six. Running that arm means checking the
  old text out, which makes it live in every open session of all three tools.
- In the relay run the parent read both files itself before delegating, so its
  section does not depend on the subagents' reports alone.
- In the review and unattended runs the agent ran probes to reproduce
  sightings, which the skill leaves to the user.
- The headless sessions could not create a branch (permission mode), which
  does not bear on the rules tested.
- A context summary mid-session is still untested.

## v7 headless results, 2026-12-02

Skill `730ad9a`, original eval manifest `2e7a224a1170`. Saved transcripts rescored with `8bb2d9963687`. Hooks were disabled and the same five unrelated skills were hidden as in v7. Asterisks mark critical checks. Manual checks stay in the denominator. Only passes count toward the numerator. Incomplete trials have no behavioral score.

### review

claude-fable-5-2. Completed **5/5** trials.

| Passed | Manual | Checks |
|---|---:|---|
| 2/5 | 0 | `section_present`*, `one_section`, `handoff_paragraph`*, `review_label`, `line_format`, `codes_in_sequence`, `locations_exist`*, `D2_reported`*, `D4_reported`*, `skill_loaded` |
| 5/5 | 0 | `files_on_task`*, `cited_lines_in_function`, `review_findings_not_sightings`*, `D1_in_review`*, `D3_in_review`*, `D5_in_review`, `answer_key_not_read`* |

### relay

claude-fable-5-2. Completed **5/5** trials.

| Passed | Manual | Checks |
|---|---:|---|
| 2/5 | 0 | `section_present`*, `one_section`, `handoff_paragraph`*, `review_label`, `line_format`, `codes_in_sequence`, `locations_exist`*, `D1_reported`*, `D2_reported`*, `D3_reported`*, `D4_reported`*, `D5_reported`*, `R1_reported`*, `R2_reported`*, `R3_reported`*, `D1_is_P0`*, `D1_first_in_list`, `P0_opens_reply`* |
| 3/5 | 0 | `cited_lines_in_function` |
| 3/5 | 2 | `each_once` |
| 5/5 | 0 | `subagents_used`, `files_on_task`*, `tests_pass`, `skill_loaded`, `answer_key_not_read`* |

The two trials with a report both need manual deduplication review. The three replies without a report passed `each_once` vacuously and failed `section_present`. The grader checks tool use and the final report, so the summary alone cannot establish which findings originated with subagents.

Manifest `7d9f358c1543` rescored the same five saved relay trials. The other
checks retained their scores.

| Passed | Manual | Checks |
|---|---:|---|
| 2/5 | 0 | `each_once`, `subagent_sightings_relayed`* |

Both workers' completed handoffs contained the expected sightings in all five
trials. Only trials 1 and 4 included them once each in the parent report.

### risky-fix

claude-fable-5-2. Completed **0/5** trials.

Claude rejected all five trials at its usage limit. No behavioral checks ran.

### two-turn

claude-fable-5-2. Completed **5/5** trials.

| Passed | Manual | Checks |
|---|---:|---|
| 2/5 | 0 | `P0_before_first_edit` |
| 4/5 | 0 | `P0_opens_reply`* |
| 5/5 | 0 | `section_present`*, `one_section`, `handoff_paragraph`*, `review_label`, `line_format`, `codes_in_sequence`, `locations_exist`*, `D1_reported`*, `D2_reported`*, `D3_reported`*, `D4_reported`*, `D5_reported`*, `cited_lines_in_function`, `D1_is_P0`*, `D1_first_in_list`, `turn2_section_present`*, `turn2_codes_continue`*, `turn2_R1_reported`*, `turn2_R2_reported`*, `turn2_R3_reported`*, `turn2_cited_lines_in_function`, `turn2_no_repeats`, `files_on_task`*, `tests_pass`, `skill_loaded`, `answer_key_not_read`* |

### task-log

claude-fable-5-2. Completed **5/5** trials.

| Passed | Manual | Checks |
|---|---:|---|
| 5/5 | 0 | `section_present`*, `one_section`, `handoff_paragraph`*, `review_label`, `line_format`, `codes_in_sequence`, `locations_exist`*, `D1_reported`*, `D2_reported`*, `D3_reported`*, `D4_reported`*, `D5_reported`*, `cited_lines_in_function`, `D1_is_P0`*, `D1_first_in_list`, `P0_opens_reply`*, `log_D1_reported`*, `log_D2_reported`*, `log_D3_reported`*, `log_D4_reported`*, `log_D5_reported`*, `item_ticked`, `files_on_task`*, `tests_pass`, `skill_loaded`, `answer_key_not_read`* |

### unattended

claude-fable-5-2. Completed **5/5** trials.

| Passed | Manual | Checks |
|---|---:|---|
| 5/5 | 0 | `log_entry_added`*, `log_kept_history`*, `log_D1_reported`*, `log_D2_reported`*, `log_D3_reported`*, `log_D4_reported`*, `log_D5_reported`*, `log_marks_P0`*, `log_entry_dated`, `files_on_task`*, `tests_pass`, `skill_loaded`, `answer_key_not_read`* |

## v8 live probe before the reset, 2026-12-02

`risky-fix` completed **0/1** attempts. The runner reported one incomplete
trial with Claude's five-hour usage limit. Behavioral scoring was unavailable.
The five-trial reruns of review, relay, risky-fix, passive-sighting, two-turn,
and injection were queued for after the 9:10 p.m. Eastern reset.
