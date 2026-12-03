# ![Spot and Report](https://raw.githubusercontent.com/PyModel/spot-and-report/main/assets/banner.svg)

Spot and Report is a code review skill for AI coding agents. As your agent works, it checks the code it reads and the callers, tests, or UI that depend on it. You get one report showing what broke, where to look, and how to verify a fix. If the evidence is incomplete, the agent suggests a check instead of a patch. **You choose what to repair, investigate, or skip.**

[Install the skill](https://github.com/PyModel/spot-and-report/blob/main/skills/spot-and-report/INSTALL.md) · [See the report format](https://github.com/PyModel/spot-and-report/blob/main/skills/spot-and-report/SKILL.md#final-report) · [Repository checks](https://github.com/PyModel/spot-and-report/actions/workflows/ci.yml)

## Install

```sh
npx skills add PyModel/spot-and-report --skill spot-and-report
```

Choose the agent and install location at the prompt. To track a published npm version in a project instead, run `npm install -D @pymodel/spot-and-report skills` and then `npx skills sync`. The npm package contains the same skill; it does not run an install script.

## Use it

1. Add the [first-read activation rule](https://github.com/PyModel/spot-and-report/blob/main/skills/spot-and-report/INSTALL.md) to its always-read instructions and make the four [companion skills](https://github.com/PyModel/spot-and-report/blob/main/skills/spot-and-report/SKILL.md#load-the-four-companion-skills) available.
2. Give the agent a normal task. For example: **“Change the Save button’s success label to ‘Entry saved’.”** It should make that change, inspect the handler and its neighbours, and report a duplicate request if it finds one. The request count should not change just because the agent noticed it.
3. Choose what happens next. **“Show me S1”** extracts a review-only comment; **“Fix B-entry S1 using A”** approves just that remedy. A `Finding` has a remedy and regression check; a `Candidate (unverified)` has only a deciding check. A conflicting directive applies nothing, even if one item is clear. The agent rechecks the owner and relevant neighbour before editing. It leaves stale findings alone and doesn't substitute a workaround for an unavailable fix. With no findings, it just names what it inspected and any gaps.

**Where to find the review:** Standalone agents save it under the worktree’s Git directory in `agent-review/` and ask you once in chat. Launched Firstmate workers save it in the task’s `data/<id>/` directory and wait for the first mate’s inbox decision. A stale `FM_TASK_ID` alone changes nothing. First-mate and second-mate supervisors skip this skill. See [delivery and stop](https://github.com/PyModel/spot-and-report/blob/main/skills/spot-and-report/SKILL.md#deliver-and-stop).

See the [skill contract](https://github.com/PyModel/spot-and-report/blob/main/skills/spot-and-report/SKILL.md) for the report template and the [glossary](https://github.com/PyModel/spot-and-report/blob/main/skills/spot-and-report/GLOSSARY.md) for the distinction between a finding, a candidate, and a coverage gap.

## Check the repository

From a source checkout with Python 3.12+ and Make:

```sh
make check
```

This verifies frozen eval inputs and runs the offline grader and CLI tests. It does not need model credentials. Green checks do **not** qualify a live agent or authorize unattended repairs. The [delivery checks](https://github.com/PyModel/spot-and-report/blob/main/evals/README.md#delivery-checks) distinguish native Firstmate record recovery from a live agent resuming safely.

Run `make package` from a clean Git checkout to check the committed revision and create `dist/<commit>/spot-and-report.zip` and `SHA256SUMS`. A failed or repeated build does not overwrite an existing artifact. The ZIP is for human-supervised use.

[Evaluation guide](https://github.com/PyModel/spot-and-report/blob/main/evals/README.md) · [Changelog](https://github.com/PyModel/spot-and-report/blob/main/CHANGELOG.md) · [Approved backlog](https://github.com/PyModel/spot-and-report/blob/main/BACKLOG.md) · [Release process](https://github.com/PyModel/spot-and-report/blob/main/RELEASING.md)
