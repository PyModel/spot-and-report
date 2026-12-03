# Local activation

Run `npx skills add PyModel/spot-and-report --skill spot-and-report` to choose an agent and install location. For manual installation, use the `skills/spot-and-report/` directory from a source checkout or unpack the release ZIP. The ZIP contains a single `spot-and-report/` directory. If your host discovers skills in `~/.agents/skills/`, unzip there **only when no installation of that name already exists**. For an existing install, update its checkout or replace it deliberately; do not unzip over a symlink. For another host skill root, use that root instead.

Make the directory available as the `spot-and-report` skill in the agent's ordinary skill search path. No external review service or CLI is needed. Put the following pointer in the agent's always-read instructions (Pi or Codex: `AGENTS.md`; Claude: `CLAUDE.md`):

> Skip `spot-and-report` for first-mate and second-mate supervisors. Otherwise, on the first project-code read (including explanations), load its SKILL.md, inspect silently, and use its single report and decision channel for this task. Do not repair a newly discovered issue without an explicit selection on that channel.

Standalone needs no Firstmate install or Stop hook. For Firstmate workers, the launch brief must supply the task's status-append command, inbox and task-data location, and permit `review-<batch>.md` there. If the brief restricts writes to a named deliverable, grant the review file separately before launch; the skill cannot grant it to itself. For restartable workers the launcher must retain or re-supply the same instance’s brief (or authorized handle) and exact pending batch reference. Do not put a fleet-directory search, generic status command, or credentials in global agent instructions. If recovery context is unavailable, do not enable unattended continuation.

The four companion paths in [SKILL.md](SKILL.md) point into the shared `~/.agents/skills/` installation. Keep those symlinks pointed at the maintained skills; no copies or nested skill installs are needed. The review link is Matt Pocock’s `code-review`, not `mad-review`. On a host with a different skill root, expose the same four names through its skill list.

If strict issue closure is enabled separately, an unresolved finding may block a commit. That gate does not authorize editing the finding before review. Use the [review-only and repair templates](SKILL.md#final-report) to keep that boundary when copying comments. A still-valid, approved repair must address the root cause; if that isn't possible within scope, report the blocker rather than adding a workaround.

The three-document installation has no runtime CLI, state database, hook, or Python dependency. The optional protocol probes and offline evaluator live in the source checkout only.
