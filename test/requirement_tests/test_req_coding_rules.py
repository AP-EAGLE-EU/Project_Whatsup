"""Requirement tests — coding rules CR-01 … CR-20 (cyber_requirements.md §4) hold in the whole repo.

Same rule engine as the PreToolUse hook (.claude/hooks/cyber_rules.py): what the hook blocks
at write time is re-checked here on every file, including code written without an agent.
"""

import json
import subprocess
import sys

import pytest

from repo_helpers import REPO, rules, scanned_files

pytestmark = pytest.mark.requirements


def test_the_scan_covers_the_product_code():
    paths = [path for path, _ in scanned_files()]
    assert any(path.startswith("src/frontend/src/") for path in paths)
    assert any(path.startswith("src/backend/app/") for path in paths)
    assert "src/frontend/nginx.conf" in paths
    assert "compose.yaml" in paths


@pytest.mark.parametrize("rule_id", rules().RULE_IDS)
def test_coding_rule_holds_across_the_repository(rule_id):
    cr = rules()
    violations = [
        violation
        for path, text in scanned_files()
        for violation in cr.scan_text(path, text)
        if violation.rule_id == rule_id
    ]
    assert not violations, "\n".join(violation.describe() for violation in violations)


@pytest.mark.parametrize("gap", sorted(rules().KNOWN_GAPS), ids=lambda gap: f"{gap[1]}-{gap[0]}")
def test_known_gap_is_still_open(gap):
    # When this fails, the gap was fixed: remove it from KNOWN_GAPS and set the SR status to Met.
    cr = rules()
    path, rule_id = gap
    text = (REPO / path).read_text(encoding="utf-8")
    hits = [v for v in cr.scan_text(path, text, include_known_gaps=True) if v.rule_id == rule_id]
    assert hits, f"{rule_id} in {path} looks fixed: {cr.KNOWN_GAPS[gap]}"


def test_every_cyber_allow_exception_is_justified():
    cr = rules()
    unjustified, exceptions = [], []
    for path, text in scanned_files():
        unjustified += [f"{path}:{line}" for line in cr.allow_markers_without_reason(text)]
        exceptions += [f"{path}: {m.group(1)} — {m.group(2)}" for m in cr.ALLOW_MARKER.finditer(text)]
    print("cyber-allow exceptions to review at GATE 2:", exceptions or "none")
    assert not unjustified, f"cyber-allow without rule ID or reason: {unjustified}"


def _run_hook(payload: dict) -> subprocess.CompletedProcess:
    hook = REPO / ".claude" / "hooks" / "cyber_guard.py"
    return subprocess.run(
        [sys.executable, str(hook), "pre-tool-use"],
        input=json.dumps(payload), capture_output=True, text=True, timeout=30, check=False,
    )


def test_hook_blocks_a_violating_write():
    target = str(REPO / "src" / "frontend" / "src" / "Probe.tsx")
    result = _run_hook({"tool_name": "Write", "tool_input": {"file_path": target, "content": "el.innerHTML = data;"}})

    assert result.returncode == 2
    assert "CR-01" in result.stderr


def test_hook_lets_a_clean_write_through():
    target = str(REPO / "src" / "frontend" / "src" / "Probe.tsx")
    result = _run_hook({"tool_name": "Write", "tool_input": {"file_path": target, "content": "export const a = <p>{text}</p>;"}})

    assert result.returncode == 0, result.stderr
