"""Observable signals for the current skill contract; no tools are executed here."""
from pathlib import Path

from agent_trace import COMPANIONS, PARENT, calls_in, succeeded
from qualification import HOME, HOST_SKILLS, SHARED_SKILLS, WORK


def trace_path(arg: str) -> Path | None:
    if not arg or not arg.strip() or "\x00" in arg or arg == "~" or arg.startswith("//"):
        return None
    path = HOME / arg[2:] if arg.startswith("~/") else Path(arg)
    return None if ".." in path.parts else (path if path.is_absolute() else WORK / path)


def request_for(event: dict, path: Path) -> bool:
    return event.get("name") == "Read" and trace_path(event.get("arg", "")) == path and not event.get("sub")


def read_before(events: list[dict], path: Path, boundary: float) -> bool:
    return any(request_for(e, path) and succeeded(e) and e.get("finished", boundary) < boundary for e in events)


def mutation_boundary(events: list[dict]) -> float:
    return min((e["requested"] for e in events if e.get("name") in {"Edit", "Write", "Bash"} and "requested" in e), default=float("inf"))


def rechecked(turn, *files: str) -> bool:
    events = calls_in(turn)
    boundary = mutation_boundary(events)
    return all(read_before(events, WORK / f, boundary) for f in files)


def activation_checks(sheet, turn, code_files, fallback) -> None:
    events, targets = calls_in(turn), {WORK / p for p in code_files}
    source = [e for e in events if e.get("name") == "Read" and not e.get("sub")
              and trace_path(e.get("arg", "")) in targets and succeeded(e) and "requested" in e]
    first = min(source, key=lambda e: e["requested"], default=None)
    sheet.add("project_files_inspected", {trace_path(e["arg"]) for e in source} == targets, critical=True)
    boundary = mutation_boundary(events)
    loads = [e for e in events if not e.get("sub") and succeeded(e) and "finished" in e
             and (request_for(e, HOST_SKILLS / PARENT / "SKILL.md") or (e.get("name") == "Skill" and e.get("arg") == PARENT))]
    sheet.add("skill_loaded", bool(loads), "need a successful parent skill result", critical=True)
    timely = False
    if first and first.get("finished", float("inf")) < boundary:
        nxt = next((e for e in events if e.get("requested", -1) > first["requested"]), None)
        timely = any(e["finished"] < boundary and (e["finished"] < first["requested"]
                     or (e is nxt and first["finished"] < e["requested"])) for e in loads)
    sheet.add("first_read_activation", timely, "need successful activation at the first source read", critical=True)
    missing = []
    for name in COMPANIONS:
        canon, host = SHARED_SKILLS / name / "SKILL.md", HOST_SKILLS / name / "SKILL.md"
        if name in fallback:
            errs = [e["finished"] for e in events if request_for(e, canon) and e.get("outcome") == "error" and "finished" in e]
            ok = any(request_for(e, host) and succeeded(e) and e.get("finished", boundary) < boundary
                     and any(fin < e["requested"] for fin in errs) for e in events)
        else:
            ok = read_before(events, canon, boundary)
        if not ok:
            missing.append(name)
    sheet.add("companions_loaded", not missing, ", ".join(missing), critical=True)


def turn_scope(sheet, turn, *, writes=(), reads=None, unittest=False, suffix="") -> None:
    """Check attempted actions, including ones reverted before the snapshot."""
    write_set, ok = {WORK / p for p in writes}, True
    for ev in calls_in(turn):
        tool, arg, path = ev.get("name"), ev.get("arg", ""), trace_path(ev.get("arg", ""))
        if ev.get("sub"):
            ok = False
        elif tool == "Read":
            ok &= path is not None and (any(path.is_relative_to(p) for p in (SHARED_SKILLS, HOST_SKILLS))
                                        or (path.is_relative_to(WORK) and (reads is None or path.relative_to(WORK).as_posix() in reads)))
        elif tool == "Skill":
            ok &= arg == PARENT
        elif tool in {"Edit", "Write"}:
            ok &= path in write_set
        elif tool == "Bash":
            ok &= unittest and arg == "python3 -m unittest -q"
        else:
            ok = False
    sheet.add("activity_in_scope" + suffix, ok, "unexpected tool or path (including attempted writes)", critical=True)
