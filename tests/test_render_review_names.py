"""Tests for render-review.py output-name validation."""

import subprocess
import sys
from pathlib import Path

import pytest

TESTS = Path(__file__).resolve().parent
REPO_ROOT = TESTS.parent
SCRIPT = REPO_ROOT / "scripts" / "render-review.py"


def _run(tmp_path, flag, value):
    return subprocess.run(
        [
            sys.executable,
            str(SCRIPT),
            "--input",
            str(TESTS / "fixtures" / "post-validation.sample.json"),
            "--config",
            str(REPO_ROOT / "schemas" / "render-config.default.json"),
            "--out-dir",
            str(tmp_path / "out"),
            "--project-name",
            value if flag == "--project-name" else "myapp",
            *([flag, value] if flag == "--scope-slug" else []),
        ],
        capture_output=True,
        text=True,
    )


@pytest.mark.parametrize("flag", ["--project-name", "--scope-slug"])
@pytest.mark.parametrize("value", ["../evil", "a/b", "a\b", "..", "x..y"])
def test_unsafe_name_rejected(tmp_path, flag, value):
    result = _run(tmp_path, flag, value)
    assert result.returncode == 2
    assert not (tmp_path / "out").exists()
    assert not (tmp_path / "evil.json").exists()
