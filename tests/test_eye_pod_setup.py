"""The eye pod's setup (Stage 0 Step 8): checked here with --dry-run, since there's no Pi
yet. The real run on a Pi is a device test (UT-006)."""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
POD = REPO / "deploy" / "eye-pod"


def dry_run(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["bash", str(POD / "setup.sh"), *args, "--dry-run"], capture_output=True, text=True,
                          timeout=30)


def test_both_scripts_are_valid_bash():
    for name in ("setup.sh", "install.sh"):
        assert subprocess.run(["bash", "-n", str(POD / name)]).returncode == 0


def test_the_dry_run_changes_nothing_and_shows_the_plan():
    r = dry_run("--side", "right", "--broker", "192.168.1.20", "--user", "monster")
    assert r.returncode == 0, r.stderr
    out = r.stdout
    assert "+ " not in out                                     # nothing was run
    for needed in ("libgbm1", "libegl-dev", "build-essential", "requirements-pod.txt",
                   "Environment=SDL_VIDEODRIVER=kmsdrm", "User=monster", "Restart=always",
                   "--side right --projector --fullscreen --host 192.168.1.20",
                   "SupplementaryGroups=video render input", "systemctl enable monster-eye.service"):
        assert needed in out, needed


def test_it_refuses_without_a_side_or_broker():
    assert dry_run("--side", "middle", "--broker", "x", "--user", "u").returncode == 2
    assert dry_run("--side", "left", "--user", "u").returncode == 2


def test_the_pod_pins_match_the_projects():
    pins = lambda text: {l.strip() for l in text.splitlines() if re.match(r"^[A-Za-z].*==", l)}  # noqa: E731
    pod = pins((POD / "requirements-pod.txt").read_text())
    assert pod and pod <= pins((REPO / "requirements.txt").read_text())


def test_the_eye_needs_only_what_install_copies():
    """install.sh copies eyes, shared, config and themes: the eye must import nothing else."""
    imports = set()
    for f in (REPO / "eyes").glob("*.py"):
        imports |= set(re.findall(r"^(?:from|import) (\w+)", f.read_text(), re.M))
    local = {p.name for p in REPO.iterdir() if p.is_dir()}
    assert imports & local <= {"eyes", "shared"}
