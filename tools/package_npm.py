"""Pack the npm distribution and verify its payload against the skill ZIP."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
import zipfile

from package_skill import FILES, PREFIX, SKILL_DIR, git


def pack(root):
    rev = git(root, "rev-parse", "HEAD")
    dest = root / "dist" / rev
    if git(root, "status", "--porcelain") or not (dest / "spot-and-report.zip").is_file():
        sys.exit("Run make distribution from a clean checkout.")
    package = json.loads((root / "package.json").read_bytes())
    if package["name"] != "@pymodel/spot-and-report":
        sys.exit("refusing to pack outside the @pymodel/spot-and-report identity")
    name = f"pymodel-spot-and-report-{package['version']}.tgz"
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
