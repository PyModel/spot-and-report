"""Pack the npm distribution and verify its payload against the skill ZIP."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tarfile
import tempfile
import zipfile

from package_skill import FILES, PREFIX, REV_RE, SKILL_DIR, git

VERSION_RE = re.compile(r"0\.(0|[1-9]\d*)\.0")


def pack(root):
    rev = git(root, "rev-parse", "HEAD")
    dist, dest = root / "dist", root / "dist" / rev
    if (not REV_RE.fullmatch(rev) or dist.is_symlink() or dest.is_symlink()
            or git(root, "status", "--porcelain", "--untracked-files=normal") or not (dest / "spot-and-report.zip").is_file()):
        sys.exit("Run make distribution from a clean checkout.")
    pkg = json.loads((root / "package.json").read_bytes())
    if pkg.get("name") != "@pymodel/spot-and-report":
        sys.exit("refusing to pack outside the @pymodel/spot-and-report identity")
    version = pkg.get("version", "")
    if not isinstance(version, str) or not VERSION_RE.fullmatch(version):
        sys.exit("package.json version must match 0.MINOR.0")
    name = f"pymodel-spot-and-report-{version}.tgz"
    if (dest / name).exists() or (dest / "NPM-SHA256SUMS").exists():
        sys.exit("npm output already exists")
    with tempfile.TemporaryDirectory(dir=dest) as tmp:
        subprocess.run(["npm", "pack", "--ignore-scripts", "--pack-destination", tmp], cwd=root, check=True)
        tgz = Path(tmp) / name
        with zipfile.ZipFile(dest / "spot-and-report.zip") as skill:
            expected = {f"package/{SKILL_DIR}/{f}": skill.read(PREFIX + f) for f in FILES}
        for f in ("package.json", "README.md"):
            expected[f"package/{f}"] = (root / f).read_bytes()
        with tarfile.open(tgz, "r:gz") as tar:
            if sorted(tar.getnames()) != sorted(expected) or not all(
                m.isfile() and tar.extractfile(m).read() == expected[m.name] for m in tar
            ):
                sys.exit("npm tarball contains unexpected files or differs from the verified source")
        checksum = hashlib.sha256(tgz.read_bytes()).hexdigest()
        tgz.rename(dest / name)
        (dest / "NPM-SHA256SUMS").write_text(f"{checksum}  {name}\n")


if __name__ == "__main__":
    if len(sys.argv) != 1:
        sys.exit("usage: package_npm.py")
    pack(Path(__file__).resolve().parents[1])
