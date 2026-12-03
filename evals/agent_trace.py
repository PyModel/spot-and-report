"""Normalize Claude tool calls and their results without printing transcript data."""
from dataclasses import dataclass, field
import json
from pathlib import Path

PARENT = "spot-and-report"
COMPANIONS = ("zero-tech-debt", "defensive-design", "universal-engineering-standard", "code-review")
MAX_LOG = 4 * 1024 * 1024
TOOL_ARG = {"Skill": ("skill",), "Bash": ("command",), "Read": ("file_path",), "Edit": ("file_path",), "Write": ("file_path",)}
FALLBACK_ARG = ("file_path", "skill", "command", "path", "pattern")


class InvalidTrace(ValueError):
    pass


@dataclass
class Turn:
    reply: str
    events: list[dict] = field(default_factory=list)
    problem: str = ""
    listed: bool = False
    completed: bool = False


def _obj(v):
    if not isinstance(v, dict):
        raise InvalidTrace("expected a JSON object")
    return v


def _text(v):
    if not isinstance(v, str) or "\x00" in v:
        raise InvalidTrace("expected text")
    return v


def _blocks(entry):
    content = _obj(entry.get("message", {})).get("content", [])
    if isinstance(content, str) and entry["type"] == "user":
        return []
    if not isinstance(content, list):
        raise InvalidTrace("invalid message content")
    return map(_obj, content)


def parse_stream(path: Path, *, session: bool = False) -> Turn:
    """Strict per-turn export; session scans can contain multiple terminal records."""
    events, calls, result, listed, rejected = [], {}, None, False, False
    try:
        with path.open("rb") as log:
            data = log.read(MAX_LOG + 1)
        if len(data) > MAX_LOG:
            raise InvalidTrace("transcript exceeds size limit")
        for idx, line in enumerate(data.splitlines(), 1):
            if not line.strip():
                continue
            entry = _obj(json.loads(line))
            name, sub = _text(entry.get("type")), bool(entry.get("parent_tool_use_id"))
            if result is not None and not session and name in {"assistant", "user", "result"}:
                raise InvalidTrace("interactive event after terminal result")
            if name == "assistant":
                for b in _blocks(entry):
                    if b.get("type") == "text" and (val := _text(b.get("text"))).strip():
                        events.append({"kind": "text", "sub": sub, "text": val})
                    elif b.get("type") == "tool_use":
                        tid, tool, inp = _text(b.get("id")), _text(b.get("name")), _obj(b.get("input"))
                        if not tid or tid in calls:
                            raise InvalidTrace("missing or duplicate tool ID")
                        arg = _text(next((inp[k] for k in TOOL_ARG.get(tool, FALLBACK_ARG) if inp.get(k)), ""))
                        ev = {"kind": "tool", "sub": sub, "name": tool, "arg": arg, "tool_use_id": tid,
                              "requested": idx, "partial": tool == "Read" and bool({"offset", "limit", "pages"} & inp.keys())}
                        calls[tid] = ev
                        events.append(ev)
            elif name == "user":
                for b in _blocks(entry):
                    if b.get("type") != "tool_result":
                        continue
                    ev = calls.get(_text(b.get("tool_use_id")))
                    if ev is None:
                        if not session:
                            raise InvalidTrace("result for unknown tool ID")
                        continue
                    err = b.get("is_error", False)
                    if not isinstance(err, bool) or "finished" in ev:
                        raise InvalidTrace("invalid or duplicate tool result")
                    ev.update(finished=idx, outcome="error" if err else "success")
            elif name == "system":
                sub_t = entry.get("subtype")
                if sub_t == "init":
                    skills = entry.get("skills", [])
                    if not isinstance(skills, list):
                        raise InvalidTrace("invalid skill listing")
                    listed |= PARENT in skills
                elif result is None and sub_t == "task_notification" and entry.get("status") == "completed" and entry.get("tool_use_id"):
                    events.append({"kind": "handoff", "sub": True, "tool_use_id": _text(entry["tool_use_id"]), "text": _text(entry.get("summary", ""))})
            elif name == "rate_limit_event":
                rejected |= _obj(entry.get("rate_limit_info", {})).get("status") == "rejected"
            elif name == "result":
                result = entry
        if result is None:
            return Turn("", events, "no terminal result", listed)
        reply = _text(result.get("result", ""))
        ok = result.get("subtype") == "success" and result.get("is_error") is False
        problem = "provider usage limit" if rejected else ("unsuccessful terminal result" if not ok else ("" if reply.strip() else "terminal result has no reply"))
        return Turn(reply, events, problem, listed, not problem)
    except InvalidTrace as err:
        return Turn("", problem=f"malformed trace: {err}")
    except (ValueError, OSError, RecursionError):
        return Turn("", problem="malformed or unreadable trace")


def calls_in(turn: Turn) -> list[dict]:
    return [e for e in turn.events if e.get("kind") == "tool"]


def skill_request(event: dict, name: str = PARENT) -> bool:
    if event.get("sub") or event.get("kind") != "tool":
        return False
    arg = event.get("arg", "")
    parts = Path(arg).parts if arg and "\x00" not in arg else ()
    return (event.get("name") == "Skill" and arg == name) or (event.get("name") == "Read" and ".." not in parts and parts[-2:] == (name, "SKILL.md"))


def succeeded(event: dict) -> bool:
    return event.get("outcome") == "success" and not event.get("partial", False)
