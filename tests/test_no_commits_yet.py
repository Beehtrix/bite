"""A repository with no commits yet said "0 commits changed code in all 0 commits", which reads like a robot.
Say plainly that there is nothing to check yet."""

import subprocess
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
RECENT = str(KIT / "recent.py")


def _git(cwd, *args):
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com", *args], cwd=cwd, check=True,
                   capture_output=True, text=True)


def _free(cwd):
    return subprocess.run([sys.executable, RECENT, "--free", "."], cwd=cwd, capture_output=True, text=True,
                          timeout=300)


def test_a_repo_with_no_commits_says_so(tmp_path):
    _git(tmp_path, "init", "-q")
    (tmp_path / "test_a.py").write_text("def test_a():\n    assert 1\n", encoding="utf-8")
    p = _free(tmp_path)
    out = p.stdout + p.stderr
    assert p.returncode == 0, out
    assert "Bite: this repository has no commits yet, so there's nothing to check. Commit your code and run Bite again." in out, out
    assert "in all 0 commits" not in out, out


def test_a_repo_with_a_commit_keeps_its_wording(tmp_path):
    _git(tmp_path, "init", "-q")
    (tmp_path / "test_a.py").write_text("def test_a():\n    assert 1\n", encoding="utf-8")
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-q", "-m", "add a test")
    out = (lambda p: p.stdout + p.stderr)(_free(tmp_path))
    assert "changed code in all 1 commit." in out, out
    assert "no commits yet" not in out, out


def test_no_commits_yet_beats_a_missing_test_command(tmp_path):
    """git init in an empty folder has no project files and no test command; that is not an error yet."""
    _git(tmp_path, "init", "-q")
    p = _free(tmp_path)
    out = p.stdout + p.stderr
    assert p.returncode == 0, out
    assert "this repository has no commits yet" in out, out
    assert "no test command found" not in out, out


def test_no_commits_yet_beats_a_missing_test_runner(tmp_path):
    _git(tmp_path, "init", "-q")
    (tmp_path / ".bite.ini").write_text("[bite]\ntest_command = no-such-runner-for-bite\n", encoding="utf-8")
    p = _free(tmp_path)
    out = p.stdout + p.stderr
    assert p.returncode == 0, out
    assert "this repository has no commits yet" in out, out
    assert "can't find" not in out, out
