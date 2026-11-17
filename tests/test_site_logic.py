"""Run optional JS logic checks with an existing Node binary; no package install."""

import shutil
import subprocess

import pytest

from scripts.schema import ROOT


def test_vanilla_javascript_filters_and_values():
    """Exercise linked-project AND semantics, blanks, exact digits and unit labels."""
    node = shutil.which("node")
    if not node:
        pytest.skip("Optional JS logic check needs an existing Node binary, not an npm dependency.")
    result = subprocess.run(
        [node, str(ROOT / "tests/site_logic.cjs")],
        cwd=ROOT, capture_output=True, text=True,
    )
    assert result.returncode == 0, result.stdout + result.stderr
