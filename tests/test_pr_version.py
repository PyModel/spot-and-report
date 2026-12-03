import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from check_pr import MANIFEST, SKILL, check


def policy(title, version="0.1.0", *, bot=False, manifest=None, header=None, paths=(SKILL,)):
    repo = {"repo": {"full_name": "org/repo"}}
    pr = {"head": repo, "base": repo, "title": title, "user": {"login": "github-actions[bot]" if bot else "developer"}}
    skill = f'---\nname: spot-and-report\nmetadata:\n  version: "{header or version}" # x-release-please-version\n---\n'
    return check(pr, paths, "0.1.0", version, manifest or version, skill)


class LinearReleases(unittest.TestCase):
    def test_skill_updates_are_releasable_without_hand_bumps(self):
        self.assertIsNone(policy("fix(skill): recheck the owner"))
        self.assertIsNone(policy("docs: explain the workflow", paths=["README.md"]))
        self.assertIsNotNone(policy("docs: not in release notes"))
        self.assertIsNotNone(policy("fix: update", "0.2.0"))
        self.assertIsNotNone(policy("fix: update", header="0.0.0"))
        self.assertIsNotNone(policy("fix: update", manifest="0.2.0"))

    def test_only_next_minor_bot_release_is_valid(self):
        files = [SKILL, "package.json", MANIFEST, "CHANGELOG.md"]
        self.assertIsNone(policy("chore(main): release 0.2.0", "0.2.0", bot=True, paths=files))
        for version in ("0.0.0", "0.1.0", "0.1.1", "0.3.0", "1.0.0"):
            with self.subTest(version=version):
                self.assertIsNotNone(policy("chore(main): release " + version, version, bot=True, paths=files))
        self.assertIsNotNone(policy("chore(main): release 0.2.0", "0.2.0", paths=files))
        self.assertIsNotNone(policy("chore(main): release 0.2.0", "0.2.0", bot=True, paths=files + ["extra"]))
