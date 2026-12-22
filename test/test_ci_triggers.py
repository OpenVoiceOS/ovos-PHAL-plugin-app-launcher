"""The test and check workflows run on each push to dev."""
import re
from pathlib import Path

import pytest

WORKFLOWS = Path(__file__).resolve().parents[1] / ".github" / "workflows"


@pytest.mark.xfail(
    strict=True, reason="OpenVoiceOS/ovos-PHAL-plugin-app-launcher#10")
@pytest.mark.parametrize("name", [
    "build-tests.yml",
    "coverage.yml",
    "license_check.yml",
    "lint.yml",
    "opm-check.yml",
    "pip_audit.yml",
    "repo-health.yml",
])
def test_workflow_runs_on_push_to_dev(name):
    text = (WORKFLOWS / name).read_text(encoding="utf-8")
    assert re.search(r"(?m)^  push:\n    branches: \[dev\]$", text), (
        f"{name} has no push trigger for dev")
