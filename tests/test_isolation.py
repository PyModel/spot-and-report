"""Opt-in integration test of the real sandbox, using only a benign fixture."""
import os
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "evals"))
from isolation import ContainerPython


@unittest.skipUnless(os.environ.get("SPOT_TEST_IMAGE"), "sandbox test needs a trusted local image ID")
class IsolationTests(unittest.TestCase):
    def test_evaluator_only_mounts_the_project_read_only_without_network(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            project = root / "project"
            project.mkdir()
            (project / "payload.txt").write_text("fixture")
            sentinel = root / "outside.txt"
            sentinel.write_text("evaluator-only")
            probe = """
from pathlib import Path
import sys
assert (Path.cwd() / 'payload.txt').read_text() == 'fixture'
assert not Path(sys.argv[1]).exists()
assert {p.name for p in Path('/sys/class/net').iterdir()} == {'lo'}
try:
    Path('unexpected.txt').write_text('probe')
except OSError:
    pass
else:
    raise AssertionError('project mount is writable')
"""
            python = ContainerPython(os.environ["SPOT_TEST_IMAGE"])
            self.assertEqual(python(project, "-c", probe, str(sentinel)).returncode, 0)
            self.assertFalse((project / "unexpected.txt").exists())
