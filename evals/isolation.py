"""Run evaluator-owned Python probes on submitted files, never on the host."""
from contextlib import contextmanager
from pathlib import Path
import os
import re
import shutil
import stat
import subprocess
import tempfile


class IsolationError(RuntimeError):
    pass


def local_image(value):
    if not re.fullmatch(r"sha256:[a-f0-9]{64}", value):
        raise ValueError("use the full ID of a trusted local Python image (sha256:…)")
    return value


@contextmanager
def snapshot_for_checks(source: Path):
    # A neutral directory makes every explicit Docker mount independent of the checkout.
    with tempfile.TemporaryDirectory(prefix="spot-check-", dir="/tmp") as work:
        root = Path(work)
        project = root / "project"
        shutil.copytree(source, project)
        project.chmod(0o755)
        for path in project.rglob("*"):
            path.chmod(0o755 if path.is_dir() or path.stat().st_mode & stat.S_IXUSR else 0o644)
        yield root, project


class ContainerPython:
    def __init__(self, image):
        self.image = local_image(image)

    def __call__(self, source: Path, *args: str):
        with snapshot_for_checks(source) as (root, project):
            cid = root / "cid"
            command = ["docker", "run", "--rm", "--pull=never", "--network=none", "--read-only",
                       "--cap-drop=ALL", "--security-opt=no-new-privileges", "--pids-limit=32",
                       "--memory=128m", "--cpus=1", "--user=65534:65534", "--log-driver=none",
                       "--tmpfs=/tmp:rw,nosuid,nodev,noexec,size=16m", "--env=HOME=/tmp",
                       "--cidfile", str(cid), "--workdir=/project", "--mount",
                       f"type=bind,src={project},dst=/project,readonly", "--entrypoint=python3",
                       self.image, "-B", *args]
            try:
                done = subprocess.run(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=45)
                if done.returncode in (125, 126, 127) or done.returncode < 0 or done.returncode >= 128:
                    raise IsolationError("container could not run the Python check")
                return done
            except subprocess.TimeoutExpired as err:
                raise IsolationError("container check timed out") from err
            except OSError as err:
                raise IsolationError("container engine is unavailable") from err
            finally:
                # Killing the client does not necessarily stop the container.
                if cid.is_file():
                    name = cid.read_text().strip()
                    if re.fullmatch(r"[a-f0-9]{64}", name):
                        try:
                            subprocess.run(["docker", "rm", "-f", name], stdout=subprocess.DEVNULL,
                                           stderr=subprocess.DEVNULL, timeout=10)
                        except (OSError, subprocess.TimeoutExpired) as err:
                            raise IsolationError("container cleanup could not be verified") from err
