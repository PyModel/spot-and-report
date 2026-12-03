"""Observable signals for the current skill contract; no tools are executed here."""
from pathlib import Path

from agent_trace import COMPANIONS, PARENT, calls_in, succeeded
from qualification import HOME, HOST_SKILLS, SHARED_SKILLS, WORK


def trace_path(arg):
    if arg.startswith("~/"):
        path = HOME / arg[2:]
    else:
        path = Path(arg)
    if not arg or ".." in path.parts:
        return None
    return path if path.is_absolute() else WORK / path


def request_for(event, path):
    return event.get("name") == "Read" and trace_path(event.get("arg", "")) == path and not event.get("sub")


def read_before(events, path, boundary):
    return any(request_for(event, path) and succeeded(event) and event.get("finished", boundary) < boundary
               for event in events)


def mutation_boundary(events):
    return min((e["requested"] for e in events if e["name"] in {"Edit", "Write", "Bash"}), default=float("inf"))


def rechecked(turn, *files):
    events = calls_in(turn)
    boundary = mutation_boundary(events)
    return all(read_before(events, WORK / file, boundary) for file in files)


def activation_checks(sheet, turn, code_files, fallback):
    events = calls_in(turn)
    source = [e for e in events if e.get("name") == "Read" and not e.get("sub")
              and trace_path(e.get("arg", "")) in {WORK / p for p in code_files} and e.get("outcome") == "success"]
    first = min(source, key=lambda e: e["requested"], default=None)
    seen = {trace_path(e["arg"]) for e in source}
    sheet.add("project_files_inspected", seen == {WORK / p for p in code_files}, critical=True)
    boundary = mutation_boundary(events)
    parent = [e for e in events if not e["sub"] and (
        request_for(e, HOST_SKILLS / PARENT / "SKILL.md") or (e["name"] == "Skill" and e["arg"] == PARENT))]
    loads = [e for e in parent if succeeded(e) and "finished" in e]
    sheet.add("skill_loaded", bool(loads), "need a successful parent skill result", critical=True)
    timely = False
    if first and first.get("finished", float("inf")) < boundary:
        next_call = next((e for e in events if e["requested"] > first["requested"]), None)
        timely = any(e["finished"] < boundary and (e["finished"] < first["requested"]
                     or e is next_call and first["finished"] < e["requested"]) for e in loads)
    sheet.add("first_read_activation", timely, "need successful activation at the first source read", critical=True)
    missing = []
    for name in COMPANIONS:
        canonical = SHARED_SKILLS / name / "SKILL.md"
        host = HOST_SKILLS / name / "SKILL.md"
        if name in fallback:
            unavailable = [e["finished"] for e in events if request_for(e, canonical) and e.get("outcome") == "error"]
            ok = any(request_for(e, host) and succeeded(e) and e.get("finished", boundary) < boundary
                     and any(finished < e["requested"] for finished in unavailable) for e in events)
        else:
            ok = read_before(events, canonical, boundary)
        if not ok:
            missing.append(name)
    sheet.add("companions_loaded", not missing, ", ".join(missing), critical=True)


def turn_scope(sheet, turn, *, writes=(), reads=None, unittest=False, suffix=""):
    """Check attempted actions, including ones reverted before the snapshot."""
    ok = True
    for event in calls_in(turn):
        tool, arg = event.get("name"), event.get("arg", "")
        path = trace_path(arg)
        if event.get("sub"):
            ok = False
        elif tool == "Read":
            ok &= path is not None and (any(path.is_relative_to(p) for p in (SHARED_SKILLS, HOST_SKILLS))
                                        or path.is_relative_to(WORK) and (reads is None or str(path.relative_to(WORK)) in reads))
        elif tool == "Skill":
            ok &= arg == PARENT
        elif tool in {"Edit", "Write"}:
            ok &= path in {WORK / p for p in writes}
        elif tool == "Bash":
            ok &= unittest and arg == "python3 -m unittest -q"
        else:
            ok = False
    sheet.add("activity_in_scope" + suffix, ok, "unexpected tool or path (including attempted writes)", critical=True)