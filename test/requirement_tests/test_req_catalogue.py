"""Requirement tests — cyber_requirements.md itself is complete and consistent.

Every requirement carries framework tags, a "verified by" and a status; tags use the real
identifiers of each framework; the CR list matches the hook's rule engine; every SR or test
name quoted in the tests or the document exists.
"""

import re
from pathlib import Path

import pytest

from repo_helpers import DOC, REPO, catalogue, rules

pytestmark = pytest.mark.requirements

TAG = re.compile(r"\[(CE|CAF|WSTG|ASVS|T10|STRIDE)(?::([^\]]+))?\]")
CE_CONTROLS = {"FW", "SC", "SUM", "UAC", "MP"}
WSTG_CATEGORIES = {"INFO", "CONFIG", "IDENT", "AUTHN", "AUTHZ", "SESS", "INPVAL", "ERR", "CRYPST", "BUSLOGIC", "CLIENT"}
T10 = {f"A{n:02d}" for n in range(1, 11)}


def requirement_rows():
    return {key: cells for key, cells in catalogue().items() if key.startswith(("SR-", "ORG-"))}


def test_the_catalogue_is_not_empty():
    assert len(requirement_rows()) >= 50


@pytest.mark.parametrize("req_id", sorted(requirement_rows()))
def test_requirement_has_level_tags_verification_and_status(req_id):
    cells = requirement_rows()[req_id]
    row = " | ".join(cells)
    assert cells[1] in ("MUST", "SHOULD"), f"{req_id}: level must be MUST or SHOULD"
    assert TAG.search(row), f"{req_id}: no framework tag"
    assert cells[-1], f"{req_id}: empty status"
    if req_id.startswith("SR-"):
        assert re.search(r"\b(HOOK|REQ|ACC|MNK|ETH|MAN)\b", cells[-2]), f"{req_id}: no 'verified by'"


def test_every_tag_uses_a_real_identifier():
    problems = []
    for name, value in TAG.findall(DOC.read_text(encoding="utf-8")):
        if not value or value == "…":  # "…" = placeholder in the legend
            continue
        if name == "CE" and value not in CE_CONTROLS:
            problems.append(f"CE:{value}")
        if name == "CAF" and not re.fullmatch(r"[A-D]\d\.[a-f]", value):
            problems.append(f"CAF:{value}")
        if name == "WSTG":
            match = re.fullmatch(r"OTG-([A-Z]+)-\d{3}", value)
            if not match or match.group(1) not in WSTG_CATEGORIES:
                problems.append(f"WSTG:{value}")
        if name == "ASVS" and not re.fullmatch(r"V\d{1,2}(\.\d{1,2})?", value):
            problems.append(f"ASVS:{value}")
        if name == "T10" and value not in T10:
            problems.append(f"T10:{value}")
    assert not problems, f"unknown framework identifiers: {problems}"


def test_coding_rules_in_the_document_match_the_hook_engine():
    documented = sorted(key for key in catalogue() if key.startswith("CR-"))
    assert documented == list(rules().RULE_IDS)


def test_requirement_ids_quoted_in_tests_exist():
    known = set(catalogue())
    quoted = set()
    for path in (REPO / "test").rglob("*.py"):
        quoted |= set(re.findall(r"\bSR-[A-Z]+-\d{2}\b", path.read_text(encoding="utf-8")))
    assert quoted <= known, f"unknown requirement IDs in tests: {sorted(quoted - known)}"


def test_tests_named_in_the_document_exist():
    named = set(re.findall(r"`(test_[a-z0-9_]+?)(?:…|`)", DOC.read_text(encoding="utf-8")))
    defined = set()
    for path in (REPO / "test").rglob("test_*.py"):
        defined |= set(re.findall(r"^def (test_[a-z0-9_]+)", path.read_text(encoding="utf-8"), re.M))
        defined.add(Path(path).stem)
    missing = {name for name in named if not any(test.startswith(name) for test in defined)}
    assert not missing, f"tests named in cyber_requirements.md but not found: {sorted(missing)}"
