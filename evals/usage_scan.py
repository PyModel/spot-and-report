"""Print evidence counts (not transcript content) for Claude session logs."""
import argparse
from collections import Counter
from datetime import date, datetime, time
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))  # -I excludes the script directory
from agent_trace import calls_in, parse_stream, skill_request, succeeded
from report_format import reported


def scan(paths):
    counts = Counter(dict.fromkeys(("sessions", "listed", "requested", "loaded", "reported", "completed", "unreadable"), 0))
    for path in paths:
        counts["sessions"] += 1
        turn = parse_stream(path, session=True)
        if turn.problem.startswith("malformed"):
            counts["unreadable"] += 1
            continue
        requests = [event for event in calls_in(turn) if skill_request(event)]
        counts["listed"] += turn.listed
        counts["requested"] += bool(requests)
        counts["loaded"] += any(succeeded(event) for event in requests)
        counts["reported"] += (reported(turn.reply) or any(
            reported(event["text"]) for event in turn.events if event["kind"] == "text" and not event["sub"]))
        counts["completed"] += turn.completed
    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("since", type=date.fromisoformat)
    parser.add_argument("projects_dir", type=Path, nargs="?", default=Path.home() / ".claude/projects")
    args = parser.parse_args()
    since = datetime.combine(args.since, time.min).timestamp()
    paths = (p for p in args.projects_dir.glob("*/*.jsonl")
             if not p.is_symlink() and p.is_file() and p.stat().st_mtime >= since)
    print(" ".join(f"{name}={count}" for name, count in scan(paths).items()))


if __name__ == "__main__":
    main()
