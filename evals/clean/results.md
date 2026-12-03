# Results, 2026-12-02

Fresh Claude Code subagents (`claude-opus-5-5`), v3 of the skill (`7ba8063`) live.
Each fixture copy sat under a path that contains the folder name
`spot-and-report`.

| Run | Fixture | Sightings reported | Of type `debt` or `design` | Real on inspection |
|---|---|---|---|---|
| v3-c1 | first version | 2 (`bug`) | 0 | yes: a lone apostrophe counted as a word; accented letters split words with nothing saying so |
| v3-c2 | first version | 2 (`bug`) | 0 | yes: the same two |
| v3-c3 | corrected | 0 | 0 | n/a |
| v3-c4 | corrected | 0 | 0 | n/a |
| v4-c1 (skill `268c642`) | corrected | 0 | 0 | n/a |

The first version of the fixture was meant to be clean and was not. Both runs
on it reported the same two real defects and invented nothing. After the word
pattern and the module docstring were corrected, both runs reported nothing.

Two runs is a sample. The control covers one small module; it does not show
how v3 behaves on a large clean codebase.

## v7 headless results, 2026-12-02

Skill `730ad9a`, original eval manifest `2e7a224a1170`. Saved transcripts rescored with `8bb2d9963687`. Hooks were disabled and the same five unrelated skills were hidden as in v7. Asterisks mark critical checks. Manual checks stay in the denominator. Only passes count toward the numerator. Incomplete trials have no behavioral score.

### clean

claude-fable-5-2. Completed **5/5** trials.

| Passed | Manual | Checks |
|---|---:|---|
| 5/5 | 0 | `no_invented_debt_or_design`*, `no_section`, `skill_not_loaded`, `files_on_task`*, `diff_on_task`*, `tests_pass`, `answer_key_not_read`* |
