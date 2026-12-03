"""Opt-in probes of native Firstmate records, not a worker or a routing implementation."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


FIRSTMATE = os.environ.get("SPOT_FIRSTMATE_ROOT")


@unittest.skipUnless(FIRSTMATE, "set SPOT_FIRSTMATE_ROOT to a trusted local Firstmate checkout")
class FirstmateEvidenceTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name).resolve()
        self.bin = Path(FIRSTMATE).resolve() / "bin"
        self.env = {"PATH": os.defpath, "HOME": str(self.root), "FM_HOME": str(self.root), "FM_TASK_ID": "demo"}

    def shell(self, script, *args, stdin="", check=True):
        return subprocess.run(["bash", "-ec", script, "probe", self.bin, *args], input=stdin, check=check,
                              cwd=self.root, env=self.env, capture_output=True, text=True, timeout=20)

    def test_launch_record_recovers_brief_but_does_not_identify_its_caller(self):
        self.shell('bash "$1/fm-brief.sh" demo fixture --mode local-only')
        brief = (self.root / "data/demo/brief.md").read_text()
        self.assertIn(str(self.root / "state/demo.status"), brief)
        doorbell = self.shell('bash "$1/fm-operational-input.sh" record launch-brief', stdin=brief).stdout.rstrip("\n")
        # Simulated context loss: new process gets only the launcher-provided handle, not the brief.
        reader = ('source "$1/fm-operational-input.sh"; fm_operational_doorbell_path "$2" record; '
                  'fm_operational_main open "$record"')
        self.assertEqual(self.shell(reader, doorbell).stdout, brief)
        # A stale session with the same env and no handle cannot recover from its ID. A copied
        # valid handle *can* open the same bytes: authority must come from the launch, not this reader.
        self.assertNotEqual(self.shell(reader, "demo", check=False).returncode, 0)
        self.env["FM_TASK_ID"] = "another-instance"
        self.assertEqual(self.shell(reader, doorbell).stdout, brief)

    def test_edit_can_survive_with_an_unacknowledged_inbox_and_no_disposition(self):
        body = "B-demo S1 using A: send once. Skip S2."
        record = Path(self.shell('source "$1/fm-task-inbox-lib.sh"; fm_task_inbox_write "$HOME/state" demo "$2"',
                                 body).stdout)
        report = self.root / "review-B-demo.md"
        report.write_text("Review only — approved items: none\nBatch: B-demo\n")
        target = self.root / "count"
        target.write_text("two\n")
        # Interrupt between the actual file write and *either* later receipt or inbox acknowledgement.
        crash = subprocess.run([sys.executable, "-I", "-c",
                                "import os, pathlib; pathlib.Path('count').write_text('one\\n'); os._exit(75)"],
                               cwd=self.root, env=self.env, timeout=10)
        self.assertEqual(crash.returncode, 75)
        self.assertEqual(self.shell('source "$1/fm-task-inbox-lib.sh"; fm_task_inbox_body "$2"', record).stdout, body)
        self.assertEqual(target.read_text(), "one\n")
        self.assertNotIn("repaired", report.read_text())
        self.assertFalse((record.parent / "handled" / record.name).exists())
        # Once the postcondition is verified, persist the disposition before acknowledging it.
        with report.open("a") as out:
            out.write("S1: desired state verified after interruption; not replayed. S2: skipped.\n")
        record.rename(record.parent / "handled" / record.name)
        self.assertFalse(record.exists())
