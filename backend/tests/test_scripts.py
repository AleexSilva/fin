"""Start/stop scripts run against a stub docker to check idempotency and volume safety."""

import os
import shutil
import stat
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
STUB = """#!/usr/bin/env bash
echo "$@" >> "$DOCKER_LOG"
case "$1 $2" in
  "image inspect") exit "${IMAGE_EXISTS:-0}" ;;
  "ps -q") [ -n "${RUNNING:-}" ] && echo abc123; exit 0 ;;
esac
exit 0
"""


@pytest.fixture
def sandbox(tmp_path):
    """Copy scripts and .env.example next to a stub docker on PATH."""
    shutil.copytree(ROOT / "scripts", tmp_path / "scripts")
    shutil.copy(ROOT / ".env.example", tmp_path / ".env.example")
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    docker = bin_dir / "docker"
    docker.write_text(STUB)
    docker.chmod(docker.stat().st_mode | stat.S_IEXEC)
    return tmp_path


def run(sandbox, script, *args, **env):
    """Run a script in the sandbox; return (result, docker calls)."""
    log = sandbox / "docker.log"
    full_env = {**os.environ, "PATH": f"{sandbox / 'bin'}:{os.environ['PATH']}",
                "DOCKER_LOG": str(log), **env}
    result = subprocess.run(["bash", str(sandbox / "scripts" / script), *args],
                            env=full_env, capture_output=True, text=True)
    calls = log.read_text().splitlines() if log.exists() else []
    return result, calls


def test_start_creates_env_and_runs_with_volume(sandbox):
    result, calls = run(sandbox, "start_mac.sh", IMAGE_EXISTS="0")
    assert result.returncode == 0
    assert (sandbox / ".env").exists()
    run_call = next(c for c in calls if c.startswith("run "))
    assert "-v finally-data:/app/db" in run_call
    assert "-p 8000:8000" in run_call
    assert "--env-file .env" in run_call
    assert not any(c.startswith("build ") for c in calls)


def test_start_builds_when_image_missing_or_flag(sandbox):
    _, calls = run(sandbox, "start_mac.sh", IMAGE_EXISTS="1")
    assert any(c.startswith("build ") for c in calls)
    _, calls = run(sandbox, "start_mac.sh", "--build", IMAGE_EXISTS="0")
    assert any(c.startswith("build ") for c in calls)


def test_start_is_noop_when_already_running(sandbox):
    result, calls = run(sandbox, "start_mac.sh", RUNNING="1")
    assert "Already running" in result.stdout
    assert not any(c.startswith(("run ", "rm ")) for c in calls)


def test_start_rejects_unknown_option(sandbox):
    result, _ = run(sandbox, "start_mac.sh", "--bogus")
    assert result.returncode == 1


def test_stop_removes_container_never_volume(sandbox):
    result, calls = run(sandbox, "stop_mac.sh")
    assert result.returncode == 0
    assert calls == ["rm -f finally"]
    assert not any("volume" in c for c in calls)


def test_powershell_scripts_use_same_container_and_volume():
    start = (ROOT / "scripts" / "start_windows.ps1").read_text()
    stop = (ROOT / "scripts" / "stop_windows.ps1").read_text()
    assert '$Volume = "finally-data"' in start
    assert "${Volume}:/app/db" in start
    assert "--env-file .env" in start
    assert "docker rm -f finally" in stop
    assert "docker volume" not in stop
