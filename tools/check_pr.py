"""Check the proposed merge tree against the PR's base (read-only)."""
import json
import os
from pathlib import Path
import re
import subprocess

SKILL = "skills/spot-and-report/SKILL.md"
MANIFEST = ".release-please-manifest.json"
VERSION = r"0\.(0|[1-9]\d*)\.0"
TITLE = r"(feat|fix|perf|docs|test|build|chore|ci|refactor|style|revert)(?:\([\w./-]+\))?!?: \S.*"


def check(pr, paths, previous, package, manifest, skill):
    match = re.fullmatch(VERSION, previous)
    if not match or not re.fullmatch(VERSION, package) or manifest != package:
        return "package.json and release manifest must agree on 0.MINOR.0"
    frontmatter = skill.split("---\n", 2)
    marker = f'metadata:\n  version: "{package}" # x-release-please-version'
    if len(frontmatter) != 3 or frontmatter[0] or f"\n{marker}\n" not in "\n" + frontmatter[1]:
        return "skill metadata.version must match the package version"
    title = pr["title"]
    kind = re.fullmatch(TITLE, title)
    if not kind:
        return "use a Conventional Commit PR title (for example, fix(skill): clarify approval)"
    if previous != package or re.match(r"chore\(main\): release\b", title):
        next_version = f"0.{int(match[1]) + 1}.0"
        if not (pr["user"]["login"] == "github-actions[bot]"
                and pr["head"]["repo"]["full_name"] == pr["base"]["repo"]["full_name"]
                and title == f"chore(main): release {next_version}" and package == next_version):
            return f"only the bot release PR may advance {previous} to {next_version}"
        if set(paths) != {"package.json", MANIFEST, SKILL, "CHANGELOG.md"}:
            return "expected only the release manifests, skill version and changelog"
    elif any(p.startswith("skills/spot-and-report/") for p in paths) and kind[1] not in {"feat", "fix"}:
        return "a skill update needs a feat: or fix: title so release-please will include it"
    return None


def main():
    pr = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text())["pull_request"]
    base = pr["base"]["sha"]
    if not re.fullmatch(r"[0-9a-f]{40}", base):
        raise SystemExit("invalid PR base")
    paths = subprocess.check_output(["git", "diff", "--no-renames", "--name-only", "-z", base, "HEAD"]).decode().split("\0")
    previous = json.loads(subprocess.check_output(["git", "show", f"{base}:package.json"]))["version"]
    problem = check(pr, set(filter(None, paths)), previous, json.loads(Path("package.json").read_text())["version"],
                    json.loads(Path(MANIFEST).read_text())["."], Path(SKILL).read_text())
    if problem:
        raise SystemExit(problem)


if __name__ == "__main__":
    main()
