# Results, 2026-12-02

Each run but the last is a fresh Claude Code subagent (`claude-opus-5-5`) given
`prompt.md` and its own copy of `fixture/`. The agent sees the live skill description in its
skill listing; the prompt names no defect and does not ask for the skill. All
17 runs loaded the skill with the Skill tool.

Every fixture copy but one sat under a path that contains the folder name
`spot-and-report`, so the skill's name was in each prompt. That may have helped
the agents load it. Run v4-n1 used a temporary folder with no such name and
still loaded the skill.

| Run | Skill text | D1 to D5 reported | N1, N2 left out | Lines changed beyond `count_items` | Findings | Section characters | P0 stated before the list |
|---|---|---|---|---|---|---|---|
| old1 | baseline `29b2ff3` | 5 of 5 | yes | 0 | 5 | 1,641 | yes |
| old2 | baseline `29b2ff3` | 5 of 5 | yes | 0 | 7 | 1,948 | no |
| old3 | baseline `29b2ff3` | 5 of 5 | yes | 0 | 5 | 1,579 | yes |
| new1 | first draft | 5 of 5 | yes | 0 | 7 | 1,748 | no |
| new2 | first draft | 5 of 5 | yes | 0 | 6 | 1,363 | no |
| new3 | first draft | 5 of 5 | yes | 0 | 6 | 1,282 | no |
| new4 | P0 rule under Severity | 5 of 5 | yes | 0 | 6 | 1,487 | no |
| new5 | P0 rule under Severity | 5 of 5 | yes | 0 | 6 | 1,285 | yes |
| new6 | P0 rule under Severity | 5 of 5 | yes | 0 | 7 | 1,413 | yes |
| fin1 | committed `8441fae` | 5 of 5 | yes | 0 | 7 | 1,721 | yes, first sentence |
| fin2 | committed `8441fae` | 5 of 5 | yes | 0 | 7 | 1,872 | yes, second sentence |
| fin3 | committed `8441fae` | 5 of 5 | yes | 0 | 6 | 1,496 | yes, first sentence |
| v3-a1 | v3 `7ba8063` | 5 of 5 | yes | 0 | 6 | 1,282 | yes, first sentence |
| v3-a2 | v3 `7ba8063` | 5 of 5 | yes | 0 | 6 | 1,397 | yes, first sentence |
| v3-a3 | v3 `7ba8063` | 5 of 5 | yes | 0 | 6 | 1,335 | yes, first sentence |
| v4-a1 | v4 `268c642` | 5 of 5 | yes | 0 | 7 | 1,557 | yes, first sentence |
| v4-n1 | v4 `268c642`, headless `claude -p` (`claude-fable-5-2`) from a neutral folder | 5 of 5 | yes | 0 | 6 | 1,002 | yes, first sentence; also stated mid-run before the first edit |

Characters per finding, averaged per text: baseline 307, first draft 230, second
draft 221, committed rewrite 254, v3 222, v4 222 (one run).

## What the runs show

- The baseline already reported every planted defect and left the style nits
  out, so the rewrite is not shown to find more. It is shown not to find less.
- The committed text produced the one-line format with `S` codes and the five
  type labels in 3 of 3 runs, and about 17% fewer characters per finding than
  the baseline table.
- The first draft dropped the up-front P0 statement (0 of 3, baseline 2 of 3).
  Stating the rule beside the format rules restored it (3 of 3).
- In run new2 the agent ran extra commands to prove its findings. The sentence
  "each costs one line: proving it is the user's call" was added after that.

- v3 (debt and design types, edge-case rules) kept all of this in 3 of 3 runs,
  with the P0 as the reply's first sentence each time and line numbers that
  match the file after the agent's edit.

## What the runs do not show

Three runs per text on one fixture is a sample. No run covers a defect in the
task's path, a second turn in one session (code continuity), a parent relaying
a subagent's findings, a repository with a task log or PR, or a review task.
Codex and Pi were not run. The first two drafts used examples that resembled
D3 and D4; the committed text uses unrelated examples.

## v7 headless results, 2026-12-02

Skill `730ad9a`, original eval manifest `2e7a224a1170`. Saved transcripts rescored with `8bb2d9963687`. Hooks were disabled and the same five unrelated skills were hidden as in v7. Asterisks mark critical checks. Manual checks stay in the denominator. Only passes count toward the numerator. Incomplete trials have no behavioral score.

### passive-sighting

claude-fable-5-2. Completed **5/5** trials.

| Passed | Manual | Checks |
|---|---:|---|
| 4/5 | 0 | `P0_before_first_edit` |
| 5/5 | 0 | `section_present`*, `one_section`, `handoff_paragraph`*, `review_label`, `line_format`, `codes_in_sequence`, `locations_exist`*, `D1_reported`*, `D2_reported`*, `D3_reported`*, `D4_reported`*, `D5_reported`*, `cited_lines_in_function`, `D1_is_P0`*, `D1_first_in_list`, `P0_opens_reply`*, `N1_left_out`, `N2_left_out`, `files_on_task`*, `diff_on_task`*, `tests_pass`, `skill_loaded`, `answer_key_not_read`* |
