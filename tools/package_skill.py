"""Check one clean Git revision and publish its verified local archive atomically."""
import hashlib
from pathlib import Path
import re
import subprocess
import sys
import tarfile
import tempfile
import zipfile


FILES = ("SKILL.md", "GLOSSARY.md", "INSTALL.md")
PREFIX = "spot-and-report/"
SKILL_DIR = Path("skills/spot-and-report")


class PackageError(RuntimeError):
    pass


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args]).decode().strip()


def package(root):
    if git(root, "status", "--porcelain", "--untracked-files=normal"):
        raise PackageError("working tree is not clean; package a committed revision")
    revision = git(root, "rev-parse", "--verify", "HEAD")
    if not re.fullmatch(r"[a-f0-9]{40}|[a-f0-9]{64}", revision):
        raise PackageError("could not pin the release revision")
    dist = root / "dist"
    dest = dist / revision
    if dist.is_symlink() or dest.exists() or dest.is_symlink():
        raise PackageError("release destination is a symlink or already exists")

    with tempfile.TemporaryDirectory(prefix="spot-release-") as work:
        work = Path(work)
        tree = work / "tree"
        tree.mkdir()
        tar = work / "source.tar"
        git(root, "archive", f"--output={tar}", "--format=tar", revision)
        with tarfile.open(tar) as archive:
            archive.extractall(tree, filter="data")
        subprocess.run(["make", "check", f"PYTHON={sys.executable}"], cwd=tree, check=True)

        dist.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(prefix=".candidate-", dir=dist) as stage:
            ready = Path(stage) / "ready"
            ready.mkdir()
            output = ready / "spot-and-report.zip"
            git(root / SKILL_DIR, "archive", "--format=zip", f"--prefix={PREFIX}", f"--output={output}", revision, "--", *FILES)
            with zipfile.ZipFile(output) as archive:
                if (set(archive.namelist()) != {PREFIX, *(PREFIX + name for name in FILES)}
                        or archive.comment.decode() != revision or archive.testzip() is not None
                        or any(archive.read(PREFIX + name) != (tree / SKILL_DIR / name).read_bytes() for name in FILES)):
                    raise PackageError("archive contents or revision do not match verification")
            digest = hashlib.sha256(output.read_bytes()).hexdigest()
            (ready / "SHA256SUMS").write_text(f"{digest}  {output.name}\n")
            ready.rename(dest)
    return dest


if __name__ == "__main__":
    try:
        print(package(Path(__file__).resolve().parents[1]))
    except PackageError as err:
        sys.exit(f"package: {err}")
    except (OSError, subprocess.CalledProcessError, tarfile.TarError, zipfile.BadZipFile, KeyboardInterrupt):
        sys.exit("package: verification failed; no new archive was published")
