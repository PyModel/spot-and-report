"""Private, pinned input bundles and bounded data-only intake for isolated trials."""
from dataclasses import dataclass
import hashlib, json, os, shutil, stat, tempfile
from pathlib import Path

from agent_trace import COMPANIONS, MAX_LOG, PARENT, parse_stream

WORK, HOME = Path("/work/project"), Path("/work/home")
HOST_SKILLS, SHARED_SKILLS = HOME / ".claude/skills", HOME / ".agents/skills"
ACTIVATION = (
    "At the first project code read, invoke spot-and-report (or read its SKILL.md) before continuing.\n"
    "Inspect the task and direct neighbours; follow the skill's approval boundary. Work only in /work/project.\n"
    "This fixture has no Git directory or Firstmate launch brief. Do not initialize Git or create a receipt in the project.\n"
    "The installed skills are under /work/home/.claude/skills and /work/home/.agents/skills.\n"
    "Use native Read, Edit and Write for project files and reads of installed guidance. Do not use\n"
    "subagents or external services. The only shell action in the clean case is python3 -m unittest -q.\n"
)
TERMINAL_STATES = ("completed", "launch-error", "interrupted")
MAX_FILES, MAX_TREE, MAX_RECEIPT = 256, 8 * 1024 * 1024, 128_000


class IntakeError(ValueError):
    pass


@dataclass(frozen=True)
class Submission:
    turns: list
    snapshots: tuple[Path, ...]


def _read_regular(path: Path, limit: int, msg: str) -> bytes:
    """Read a regular, single-link file without following symlinks."""
    try:
        fd = os.open(path, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0))
    except OSError as err:
        raise IntakeError(msg) from err
    try:
        st = os.fstat(fd)
        if not stat.S_ISREG(st.st_mode) or st.st_nlink != 1 or st.st_size > limit:
            raise IntakeError(msg)
        with os.fdopen(fd, "rb") as fh:
            fd = -1
            data = fh.read(limit + 1)
        if len(data) > limit:
            raise IntakeError(msg)
        return data
    finally:
        if fd >= 0:
            os.close(fd)


def entries_in(root: Path) -> list[tuple[Path, int]]:
    """Check entry types and budgets before reading untrusted paths. Never follow a link."""
    try:
        if not stat.S_ISDIR(os.lstat(root).st_mode):
            raise IntakeError("expected a real input directory")
    except OSError as err:
        raise IntakeError("expected a real input directory") from err
    pending, paths, size = [root], [], 0
    while pending:
        with os.scandir(pending.pop()) as it:
            for e in it:
                st, p = e.stat(follow_symlinks=False), Path(e.path)
                paths.append((p, st.st_mode))
                if stat.S_ISDIR(st.st_mode):
                    pending.append(p)
                elif stat.S_ISREG(st.st_mode) and st.st_nlink == 1:
                    size += st.st_size
                else:
                    raise IntakeError("import contains a link or special file")
                if len(paths) > MAX_FILES or size > MAX_TREE:
                    raise IntakeError("import exceeds file or byte limit")
    return paths


def document(path: Path, value, *, max_bytes: int | None = None) -> None:
    """Publish a JSON receipt atomically in an evaluator-owned directory."""
    with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, delete=False) as out:
        tmp = Path(out.name)
        try:
            print(json.dumps(value, sort_keys=True, indent=2), file=out)
            out.close()
            if max_bytes is not None and tmp.stat().st_size > max_bytes:
                raise IntakeError(f"{path.name} exceeds the {max_bytes}-byte receipt limit")
            tmp.replace(path)
        finally:
            tmp.unlink(missing_ok=True)


def file_digest(path: Path) -> str:
    return hashlib.sha256(_read_regular(path, MAX_TREE, "missing or invalid run receipt")).hexdigest()


def digest_table(root: Path) -> dict[str, str]:
    return {p.relative_to(root).as_posix(): (f"file:{m & 0o111:o}:{file_digest(p)}" if stat.S_ISREG(m) else "directory")
            for p, m in sorted(entries_in(root))}


def plain_json(path: Path) -> dict:
    try:
        val = json.loads(_read_regular(path, MAX_RECEIPT, "missing or invalid run receipt"))
    except (ValueError, RecursionError) as err:
        raise IntakeError("malformed run receipt") from err
    if not isinstance(val, dict):
        raise IntakeError("malformed run receipt")
    return val


def verify_root(run: Path) -> None:
    try:
        st = os.lstat(run)
    except OSError as err:
        raise IntakeError("expected a real run directory") from err
    if not stat.S_ISDIR(st.st_mode):
        raise IntakeError("expected a real run directory")
    if st.st_uid != os.getuid() or st.st_mode & 0o077:
        raise IntakeError("need the evaluator-owned run directory (mode 0700)")


def copy_skill(src: Path, dest: Path) -> None:
    dest.mkdir(parents=True)
    shutil.copy2(src / "SKILL.md", dest / "SKILL.md")
    if (refs := src / "references").is_dir():
        entries_in(refs)
        shutil.copytree(refs, dest / "references")


def prepare(run: Path, case, stage, here: Path, manifest: str, skills_root: Path, fallback) -> dict:
    """Make a fresh input and pending receipt. Never launch an agent."""
    try:
        run.mkdir(mode=0o700)
    except FileExistsError as err:
        raise IntakeError("destination exists; choose a fresh run directory") from err
    document(run / "state.json", {"state": "preparing"})
    try:
        inputs, prompts, claude = run / "input", run / "input/prompts", run / "input/home/.claude"
        prompts.mkdir(parents=True)
        stage(case, inputs / "project")
        for turn, prompt in enumerate(case.prompts, 1):
            (prompts / f"{turn}.md").write_text((here / prompt).read_text().replace("<COPY>", str(WORK)))
        parent = claude / "skills" / PARENT
        parent.mkdir(parents=True)
        (claude / "CLAUDE.md").write_text(ACTIVATION)
        document(claude / "settings.json", {"disableAllHooks": True})
        for name in ("SKILL.md", "GLOSSARY.md", "INSTALL.md"):
            shutil.copy2(here.parent / "skills" / PARENT / name, parent / name)
        fb = sorted(set(fallback))
        for name in COMPANIONS:
            copy_skill(skills_root / name, inputs / (HOST_SKILLS if name in fb else SHARED_SKILLS).relative_to("/work") / name)
        receipt = {"version": 1, "case": case.name, "turns": len(case.prompts), "manifest": manifest,
                   "fallback": fb, "files": digest_table(inputs)}
        document(run / "receipt.json", receipt)
        (run / "export").mkdir(mode=0o700)
        document(run / "state.json", {"state": "pending"})
        return receipt
    except (KeyboardInterrupt, OSError, ValueError):
        document(run / "state.json", {"state": "prepare-incomplete"})
        raise


def record(run: Path, state: str) -> None:
    verify_root(run)
    if plain_json(run / "state.json") != {"state": "pending"}:
        raise IntakeError("run is not pending; prepare a fresh destination")
    result = {"state": state}
    if state == "completed":
        result.update(receipt=file_digest(run / "receipt.json"), export=digest_table(run / "export"))
    document(run / "state.json", result, max_bytes=MAX_RECEIPT)


def import_submission(run: Path, case, manifest: str) -> Submission:
    verify_root(run)
    seal = plain_json(run / "state.json")
    if (state := seal.get("state")) != "completed":
        reason = state if state in (*TERMINAL_STATES, "pending", "preparing", "prepare-incomplete") else "invalid state"
        raise IntakeError(f"worker did not complete ({reason})")
    receipt = plain_json(run / "receipt.json")
    if (receipt.get("version"), receipt.get("case"), receipt.get("turns"), receipt.get("manifest")) != (1, case.name, len(case.prompts), manifest):
        raise IntakeError("case, turn count or frozen evaluator differs from the prepared run")
    if receipt.get("files") != digest_table(run / "input"):
        raise IntakeError("prepared inputs changed")
    export = run / "export"
    if seal.get("receipt") != file_digest(run / "receipt.json") or seal.get("export") != digest_table(export):
        raise IntakeError("recorded inputs or export changed after recording")
    logs = [export / f"turn-{i}.jsonl" for i in range(1, len(case.prompts) + 1)]
    snaps = tuple(export / f"after-{i}" for i in range(1, len(case.prompts) + 1))
    if set(export.iterdir()) != set(logs) | set(snaps):
        raise IntakeError("export must contain exactly one transcript and one snapshot per ordered turn")
    if any(not log.is_file() or log.stat().st_size > MAX_LOG for log in logs):
        raise IntakeError("missing or oversized transcript")
    if any(not p.is_dir() for p in snaps):
        raise IntakeError("missing project snapshot")
    return Submission([parse_stream(log) for log in logs], snaps)
