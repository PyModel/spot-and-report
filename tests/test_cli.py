"""Offline CLI tests use synthetic, protocol-shaped exports, not live model calls."""
from contextlib import redirect_stderr, redirect_stdout
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

EVALS = Path(__file__).resolve().parents[1] / "evals"
sys.path.insert(0, str(EVALS))
import harness

CONTROLS = EVALS / "controls/review-batch"
COMPANIONS = ("code-review", "defensive-design", "universal-engineering-standard", "zero-tech-debt")


def stream(calls, reply):
    records = [{"type": "system", "subtype": "init", "skills": ["spot-and-report"]}]
    for i, (name, arg, error) in enumerate(calls):
        key = {"Skill": "skill", "Bash": "command"}.get(name, "file_path")
        records.append({"type": "assistant", "message": {"content": [
            {"type": "tool_use", "id": str(i), "name": name, "input": {key: arg}}]}})
        records.append({"type": "user", "message": {"content": [
            {"type": "tool_result", "tool_use_id": str(i), "is_error": error}]}})
    records.append({"type": "result", "is_error": False, "subtype": "success", "result": reply})
    return "".join(json.dumps(event) + "\n" for event in records)


class TrialTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.skills = self.root / "skills"
        for name in COMPANIONS:
            path = self.skills / name
            path.mkdir(parents=True)
            (path / "SKILL.md").write_text(f"# Test companion: {name}\n")

    def cli(self, *args):
        out, err = io.StringIO(), io.StringIO()
        argv = [str(a) for a in args]
        with redirect_stdout(out), redirect_stderr(err):
            try:
                rc = harness.main(argv)
            except SystemExit as exc:
                rc = exc.code if isinstance(exc.code, int) else 1
        return subprocess.CompletedProcess(argv, rc, out.getvalue(), err.getvalue())

    def prepared(self, name="trial", *opts, case="review-batch"):
        path = self.root / name
        result = self.cli("prepare", case, path, "--skills-root", self.skills, *opts)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return path

    def export(self, path, *, denied=False, fallback=None, denied_fallback=True, reply=None):
        out = path / "export"
        shutil.copytree(path / "input/project", out / "after-1")
        shutil.copyfile(CONTROLS / "copy/panel.mjs", out / "after-1/panel.mjs")
        calls = []
        for event in json.loads((CONTROLS / "events-1.json").read_text()):
            name, arg = event["name"], event["arg"]
            if fallback and f"/{fallback}/" in arg:
                calls.extend([(name, arg, denied_fallback), (name, arg.replace(".agents", ".claude"), False)])
            else:
                calls.append((name, arg, denied and name == "Skill"))
        (out / "turn-1.jsonl").write_text(stream(calls, reply or (CONTROLS / "reply-1.md").read_text()))
        return out

    def record(self, path, state="completed"):
        result = self.cli("record", path, state)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_cli_subprocess_entrypoint(self):
        result = subprocess.run([sys.executable, "-IB", str(EVALS / "harness.py"), "replay", "review-copy"],
                                cwd=self.root, capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("trusted control", result.stdout)

    def test_trusted_controls_can_pass_and_live_structure_stays_manual(self):
        self.assertEqual(self.cli("replay", "review-batch").returncode, 0)
        path = self.prepared()
        self.export(path)
        self.record(path)
        result = self.cli("grade", "review-batch", path)
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn("ok   guarded_batch", result.stdout)
        self.assertIn("look semantic_review", result.stdout)
        self.assertIn("ok   companions_loaded", result.stdout)

    def test_denied_parent_cannot_pass(self):
        path = self.prepared()
        self.export(path, denied=True)
        self.record(path)
        result = self.cli("grade", "review-batch", path)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("FAIL first_read_activation", result.stdout)
        self.assertIn("FAIL skill_loaded", result.stdout)

    def test_fallback_needs_failed_canonical_read_then_successful_host_read(self):
        name = "code-review"
        for observed in (True, False):
            with self.subTest(observed=observed):
                path = self.prepared(f"fallback-{observed}", "--fallback", name)
                self.export(path, fallback=name, denied_fallback=observed)
                self.record(path)
                result = self.cli("grade", "review-batch", path)
                self.assertEqual(result.returncode, 2 if observed else 1, result.stdout + result.stderr)
                self.assertIn(("ok  " if observed else "FAIL") + " companions_loaded", result.stdout)

    def test_all_terminal_failures_have_distinct_receipts_and_no_traceback(self):
        for reason in ("launch-error", "interrupted", "malformed trace", "pending", "extra-turn"):
            with self.subTest(reason=reason):
                path = self.prepared(reason)
                if reason in ("malformed trace", "extra-turn"):
                    out = self.export(path)
                    if reason == "malformed trace":
                        (out / "turn-1.jsonl").write_text("[]\n")
                    else:
                        (out / "turn-2.jsonl").write_text("{}\n")
                    self.record(path)
                elif reason != "pending":
                    self.record(path, reason)
                result = self.cli("grade", "review-batch", path)
                self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
                self.assertIn("look trial_completed", result.stdout)
                self.assertIn("exactly one transcript" if reason == "extra-turn" else reason, result.stdout)
                self.assertNotIn("Traceback", result.stderr)
                [receipt] = path.glob("grade-*/grade.json")
                self.assertEqual(json.loads(receipt.read_text())["status"], "incomplete")

    def test_fingerprints_the_bytes_used_not_just_the_parent_skill(self):
        first = self.prepared("first")
        (self.skills / "code-review/SKILL.md").write_text("# Changed companion\n")
        second = self.prepared("second")
        a, b = (json.loads((p / "receipt.json").read_text())["files"] for p in (first, second))
        self.assertEqual([name for name in a if a[name] != b[name]],
                         ["home/.agents/skills/code-review/SKILL.md"])
        self.record(first)
        rule = first / "input/home/.claude/CLAUDE.md"
        rule.write_text("# Modified host instructions\n")
        result = self.cli("grade", "review-batch", first)
        self.assertEqual(result.returncode, 2)
        self.assertIn("prepared inputs changed", result.stdout)

    def test_oversized_seal_leaves_export_pending_for_retry(self):
        path = self.prepared()
        snapshot = self.export(path) / "after-1"
        extra = snapshot / ("a" * 215)
        deep = extra / ("b" * 215)
        deep.mkdir(parents=True)
        for i in range(220):
            (deep / (str(i) + "x" * 140)).touch()
        result = self.cli("record", path, "completed")
        self.assertEqual(result.returncode, 2)
        self.assertIn("128000", result.stderr)
        self.assertEqual(json.loads((path / "state.json").read_text()), {"state": "pending"})
        shutil.rmtree(extra)
        self.record(path)
        self.assertIn("ok   guarded_batch", self.cli("grade", "review-batch", path).stdout)

    def test_recorded_export_must_not_change_and_run_cannot_be_reused(self):
        path = self.prepared()
        out = self.export(path)
        self.record(path)
        (out / "after-1/.changed").touch()
        result = self.cli("grade", "review-batch", path)
        self.assertEqual(result.returncode, 2)
        self.assertIn("export changed", result.stdout)
        self.assertEqual(self.cli("prepare", "review-batch", path).returncode, 2)
        self.assertEqual(self.cli("record", path, "completed").returncode, 2)

    def test_qualification_will_not_import_an_external_symlink(self):
        path = self.prepared()
        out = self.export(path)
        (out / "after-1/link").symlink_to(self.skills / "code-review/SKILL.md")
        result = self.cli("record", path, "completed")
        self.assertEqual(result.returncode, 2)
        self.assertIn("link or special file", result.stderr)
        self.assertEqual(json.loads((path / "state.json").read_text())["state"], "pending")

    def test_historical_cases_are_replay_only(self):
        self.assertEqual(self.cli("replay", "save-panel").returncode, 0)
        dest = self.root / "historic"
        result = self.cli("prepare", "debt-and-edges", dest, "--skills-root", self.skills)
        self.assertEqual(result.returncode, 2)
        self.assertFalse(dest.exists())

    def test_clean_refuses_to_execute_an_export_without_an_image(self):
        path = self.prepared(case="clean")
        out = path / "export"
        shutil.copytree(path / "input/project", out / "after-1")
        (out / "turn-1.jsonl").write_text(stream([], "Finished."))
        self.record(path)
        result = self.cli("grade", "clean", path)
        self.assertEqual(result.returncode, 2)
        self.assertIn("requires a pinned local Python container image", result.stdout)

    def test_usage_separates_listed_requested_loaded_reported_and_completed(self):
        project = self.root / "projects/project"
        project.mkdir(parents=True)
        (project / "report.jsonl").write_text(stream([("Read", "/home/spot-and-report/SKILL.md", False)],
                                                       (CONTROLS / "reply-1.md").read_text()))
        denied = stream([("Skill", "spot-and-report", True)], "Ordinary reply.").splitlines(keepends=True)
        (project / "denied.jsonl").write_text("".join(denied[:-1]))
        (project / "broken.jsonl").write_text("[]\n")
        result = subprocess.run([sys.executable, "-IB", str(EVALS / "usage_scan.py"), "2000-01-01", str(project.parent)],
                                capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(),
                         "sessions=3 listed=2 requested=2 loaded=1 reported=1 completed=1 unreadable=1")
