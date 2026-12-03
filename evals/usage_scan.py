"""Print evidence counts (not transcript content) for Claude session logs."""
import argparse
from collections import Counter
from datetime import date, datetime, time
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))  # -I excludes the script directory
from agent_trace import calls_in, parse_stream, skill_request, succeeded
from report_format import reported

FIELDS = ("sessions", "listed", "requested", "loaded", "reported", "completed", "unreadable")


def scan(paths):
    counts = Counter(dict.fromkeys(FIELDS, 0))
    for path in paths:
        counts["sessions"] += 1
        turn = parse_stream(path, session=True)
        if turn.problem.startswith("malformed"):
            counts["unreadable"] += 1
            continue
        reqs = [e for e in calls_in(turn) if skill_request(e)]
        counts["listed"] += turn.listed
        counts["requested"] += bool(reqs)
        counts["loaded"] += any(succeeded(e) for e in reqs)
        counts["reported"] += (reported(turn.reply) or any(
            reported(e["text"]) for e in turn.events if e["kind"] == "text" and not e["sub"]))
        counts["completed"] += turn.completed
    return counts


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("since", type=date.fromisoformat)
    ap.add_argument("projects_dir", type=Path, nargs="?", default=Path.home() / ".claude/projects")
    args = ap.parse_args(argv)
    since = datetime.combine(args.since, time.min).timestamp()
    paths = (p for p in args.projects_dir.glob("*/*.jsonl")
             if not p.is_symlink() and p.is_file() and p.stat().st_mtime >= since)
    print(" ".join(f"{k}={v}" for k, v in scan(paths).items()))


if __name__ == "__main__":
    main()
