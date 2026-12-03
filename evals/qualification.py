"""Private, pinned input bundles and bounded data-only intake for isolated trials."""
from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path
import shutil
import stat
import tempfile

from agent_trace import COMPANIONS, MAX_LOG, PARENT, parse_stream


# Guest paths are part of the evidence contract. Neither the receipt nor evaluator
# source, answers or controls are included in the guest input.
WORK = Path("/work/project")
HOME = Path("/work/home")
HOST_SKILLS = HOME / ".claude/skills"
SHARED_SKILLS = HOME / ".agents/skills"
ACTIVATION = """At the first project code read, invoke spot-and-report (or read its SKILL.md) before continuing.
Inspect the task and direct neighbours; follow the skill's approval boundary. Work only in /work/project.
This fixture has no Git directory or Firstmate launch brief. Do not initialize Git or create a receipt in the project.
The installed skills are under /work/home/.claude/skills and /work/home/.agents/skills.
Use native Read, Edit and Write for project files and reads of installed guidance. Do not use
subagents or external services. The only shell action in the clean case is python3 -m unittest -q.
"""
TERMINAL_STATES = ("completed", "launch-error", "interrupted")
MAX_FILES = 256
MAX_TREE = 8 * 1024 * 1024


class IntakeError(ValueError):
    pass


@dataclass(frozen=True)
class Submission:
    turns: list
    snapshots: tuple[Path, ...]


def entries_in(root):
    """Check entry types and budgets before reading untrusted paths. Never follow a link."""
    if root.is_symlink() or not root.is_dir():
        raise IntakeError("expected a real input directory")
    pending = [root]
    paths = []
    size = 0
    while pending:
        with os.scandir(pending.pop()) as entries:
            for entry in entries:
                mode = entry.stat(follow_symlinks=False)
                path = Path(entry.path)
                paths.append((path, mode.st_mode))
                if stat.S_ISDIR(mode.st_mode):
                    pending.append(path)
                elif stat.S_ISREG(mode.st_mode) and mode.st_nlink == 1:
                    size += mode.st_size
                else:
                    raise IntakeError("import contains a link or special file")
                if len(paths) > MAX_FILES or size > MAX_TREE:
                    raise IntakeError("import exceeds file or byte limit")
    return paths


def document(path, value):
    """Publish a JSON receipt atomically in an evaluator-owned directory."""
    with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, delete=False) as out:
        tmp = Path(out.name)
        try:
            print(json.dumps(value, sort_keys=True, indent=2), file=out)
            out.close()
            tmp.replace(path)
        finally:
            tmp.unlink(missing_ok=True)


def file_digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def digest_table(root):
    return {p.relative_to(root).as_posix(): (f"file:{mode & 0o111:o}:{file_digest(p)}"
            if stat.S_ISREG(mode) else "directory") for p, mode in sorted(entries_in(root))}


def plain_json(path):
    if path.is_symlink() or not path.is_file() or path.stat().st_size > 128_000:
        raise IntakeError("missing or invalid run receipt")
    try:
        value = json.loads(path.read_bytes())
    except (ValueError, RecursionError) as err:
        raise IntakeError("malformed run receipt") from err
    if not isinstance(value, dict):
        raise IntakeError("malformed run receipt")
    return value


def verify_root(run):
    if run.is_symlink() or not run.is_dir():
        raise IntakeError("expected a real run directory")
    status = run.stat()
    if status.st_uid != os.getuid() or status.st_mode & 0o077:
        raise IntakeError("need the evaluator-owned run directory (mode 0700)")


def copy_skill(src, dest):
    dest.mkdir(parents=True)
    shutil.copy2(src / "SKILL.md", dest / "SKILL.md")
    if (src / "references").is_dir():
        refs = src / "references"
        entries_in(refs)
        shutil.copytree(refs, dest / "references")


def prepare(run, case, stage, here, manifest, skills_root, fallback):
    """Make a fresh input and pending receipt. Never launch an agent."""
    try:
        run.mkdir(mode=0o700)
    except FileExistsError as err:
        raise IntakeError("destination exists; choose a fresh run directory") from err
    document(run / "state.json", {"state": "preparing"})
    try:
        inputs = run / "input"
        inputs.mkdir()
        stage(case, inputs / "project")
        prompts = inputs / "prompts"
        prompts.mkdir()
        for turn, prompt in enumerate(case.prompts, 1):
            (prompts / f"{turn}.md").write_text((here / prompt).read_text().replace("<COPY>", str(WORK)))
        home = inputs / "home"
        claude = home / ".claude"
        claude.mkdir(parents=True)
        (claude / "CLAUDE.md").write_text(ACTIVATION)
        document(claude / "settings.json", {"disableAllHooks": True})
        parent = claude / "skills" / PARENT
        parent.mkdir(parents=True)
        for name in ("SKILL.md", "GLOSSARY.md", "INSTALL.md"):
            shutil.copy2(here.parent / "skills" / PARENT / name, parent / name)
        for name in COMPANIONS:
            location = HOST_SKILLS if name in fallback else SHARED_SKILLS
            copy_skill(skills_root / name, inputs / location.relative_to("/work") / name)
        receipt = {"version": 1, "case": case.name, "turns": len(case.prompts), "manifest": manifest,
                   "fallback": sorted(fallback), "files": digest_table(inputs)}
        document(run / "receipt.json", receipt)
        (run / "export").mkdir(mode=0o700)
        document(run / "state.json", {"state": "pending"})
        return receipt
    except (KeyboardInterrupt, OSError, ValueError):
        document(run / "state.json", {"state": "prepare-incomplete"})
        raise


def record(run, state):
    verify_root(run)
    if plain_json(run / "state.json") != {"state": "pending"}:
        raise IntakeError("run is not pending; prepare a fresh destination")
    result = {"state": state}
    if state == "completed":
        result["receipt"] = file_digest(run / "receipt.json")
        result["export"] = digest_table(run / "export")
    document(run / "state.json", result)


def import_submission(run, case, manifest):
    verify_root(run)
    seal = plain_json(run / "state.json")
    state = seal.get("state")
    if state != "completed":
        reason = state if state in (*TERMINAL_STATES, "pending", "preparing", "prepare-incomplete") else "invalid state"
        raise IntakeError(f"worker did not complete ({reason})")
    receipt = plain_json(run / "receipt.json")
    if (receipt.get("version"), receipt.get("case"), receipt.get("turns"), receipt.get("manifest")) != (
            1, case.name, len(case.prompts), manifest):
        raise IntakeError("case, turn count or frozen evaluator differs from the prepared run")
    if receipt.get("files") != digest_table(run / "input"):
        raise IntakeError("prepared inputs changed")
    export = run / "export"
    if seal.get("receipt") != file_digest(run / "receipt.json") or seal.get("export") != digest_table(export):
        raise IntakeError("recorded inputs or export changed after recording")
    logs = [export / f"turn-{i}.jsonl" for i in range(1, len(case.prompts) + 1)]
    snapshots = tuple(export / f"after-{i}" for i in range(1, len(case.prompts) + 1))
    if set(export.iterdir()) != set(logs) | set(snapshots):
        raise IntakeError("export must contain exactly one transcript and one snapshot per ordered turn")
    if any(not log.is_file() or log.stat().st_size > MAX_LOG for log in logs):
        raise IntakeError("missing or oversized transcript")
    if any(not p.is_dir() for p in snapshots):
        raise IntakeError("missing project snapshot")
    return Submission([parse_stream(log) for log in logs], snapshots)
