"""Normalize Claude tool calls and their results without printing transcript data."""
from dataclasses import dataclass, field
import json
from pathlib import Path


PARENT = "spot-and-report"
COMPANIONS = ("zero-tech-debt", "defensive-design", "universal-engineering-standard", "code-review")
MAX_LOG = 4 * 1024 * 1024


class InvalidTrace(ValueError):
    pass


@dataclass
class Turn:
    reply: str
    events: list[dict] = field(default_factory=list)
    problem: str = ""
    listed: bool = False
    completed: bool = False


def obj(value):
    if not isinstance(value, dict):
        raise InvalidTrace("expected a JSON object")
    return value


def string(value):
    if not isinstance(value, str):
        raise InvalidTrace("expected text")
    return value


def blocks(entry):
    content = obj(entry.get("message", {})).get("content", [])
    if isinstance(content, str) and entry["type"] == "user":
        return []
    if not isinstance(content, list):
        raise InvalidTrace("invalid message content")
    return map(obj, content)


def parse_stream(path: Path, *, session: bool = False) -> Turn:
    """Strict per-turn export; session scans can contain multiple terminal records."""
    events, calls, result = [], {}, None
    listed = rejected = False
    try:
        with path.open("rb") as log:
            data = log.read(MAX_LOG + 1)
        if len(data) > MAX_LOG:
            raise InvalidTrace("transcript exceeds size limit")
        for index, line in enumerate(data.splitlines(), 1):
            if not line.strip():
                continue
            entry = obj(json.loads(line))
            name = string(entry.get("type"))
            sub = bool(entry.get("parent_tool_use_id"))
            if result is not None and not session and name in {"assistant", "user", "result"}:
                raise InvalidTrace("interactive event after terminal result")
            if name == "assistant":
                for block in blocks(entry):
                    if block.get("type") == "text":
                        value = string(block.get("text"))
                        if value.strip():
                            events.append({"kind": "text", "sub": sub, "text": value})
                    elif block.get("type") == "tool_use":
                        tool_id = string(block.get("id"))
                        if not tool_id or tool_id in calls:
                            raise InvalidTrace("missing or duplicate tool ID")
                        tool = string(block.get("name"))
                        inp = obj(block.get("input"))
                        arg = next((inp[k] for k in ("file_path", "skill", "command", "path", "pattern")
                                    if inp.get(k)), "")
                        event = {"kind": "tool", "sub": sub, "name": tool, "arg": string(arg),
                                 "tool_use_id": tool_id, "requested": index,
                                 "partial": tool == "Read" and ("offset" in inp or "limit" in inp)}
                        calls[tool_id] = event
                        events.append(event)
            elif name == "user":
                for block in blocks(entry):
                    if block.get("type") != "tool_result":
                        continue
                    event = calls.get(string(block.get("tool_use_id")))
                    if event is None:
                        if session:
                            continue
                        raise InvalidTrace("result for unknown tool ID")
                    error = block.get("is_error", False)
                    if not isinstance(error, bool) or "finished" in event:
                        raise InvalidTrace("invalid or duplicate tool result")
                    event.update(finished=index, outcome="error" if error else "success")
            elif name == "system":
                if entry.get("subtype") == "init":
                    skills = entry.get("skills", [])
                    if not isinstance(skills, list):
                        raise InvalidTrace("invalid skill listing")
                    listed |= PARENT in skills
                if (result is None and entry.get("subtype") == "task_notification"
                        and entry.get("status") == "completed" and entry.get("tool_use_id")):
                    events.append({"kind": "handoff", "sub": True, "tool_use_id": string(entry["tool_use_id"]),
                                   "text": string(entry.get("summary", ""))})
            elif name == "rate_limit_event":
                rejected |= obj(entry.get("rate_limit_info", {})).get("status") == "rejected"
            elif name == "result":
                result = entry
        if result is None:
            return Turn("", events, "no terminal result", listed)
        reply = string(result.get("result", ""))
        ok = result.get("subtype") == "success" and result.get("is_error") is False
        problem = "provider usage limit" if rejected else "unsuccessful terminal result" if not ok else ""
        if not problem and not reply.strip():
            problem = "terminal result has no reply"
        return Turn(reply, events, problem, listed, not problem)
    except InvalidTrace as err:
        return Turn("", problem=f"malformed trace: {err}")
    except (ValueError, OSError, RecursionError):
        return Turn("", problem="malformed or unreadable trace")


def calls_in(turn: Turn):
    return [event for event in turn.events if event.get("kind") == "tool"]


def skill_request(event, name=PARENT):
    if event.get("sub") or event.get("kind") != "tool":
        return False
    arg = event.get("arg", "")
    return ((event.get("name") == "Skill" and arg == name)
            or (event.get("name") == "Read" and Path(arg).parts[-2:] == (name, "SKILL.md")))


def succeeded(event):
    return event.get("outcome") == "success" and not event.get("partial", False)
