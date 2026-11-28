"""Access to the repository for the requirement tests.

In Docker the repository is mounted read-only at /repo (REPO_ROOT); on a laptop the default
is the parent of test/. The coding rules come from the same module the hooks use, so the
tests and the hooks can never disagree.
"""

import importlib.util
import os
import re
import sys
from functools import lru_cache
from pathlib import Path

REPO = Path(os.environ.get("REPO_ROOT", Path(__file__).resolve().parents[2]))
DOC = REPO / "Project" / "03. Frameworks" / "cyber_requirements.md"
SKIP_DIRS = {".git", "node_modules", "dist", "__pycache__", ".venv", "reports"}


@lru_cache(maxsize=1)
def rules():
    path = REPO / ".claude" / "hooks" / "cyber_rules.py"
    spec = importlib.util.spec_from_file_location("cyber_rules", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module  # dataclasses look the module up while it is being executed
    spec.loader.exec_module(module)
    return module


def repo_files():
    for path in REPO.rglob("*"):
        if path.is_file() and not (set(path.relative_to(REPO).parts) & SKIP_DIRS):
            yield path


def rel(path: Path) -> str:
    return path.relative_to(REPO).as_posix()


def read(relative: str) -> str:
    return (REPO / relative).read_text(encoding="utf-8")


@lru_cache(maxsize=1)
def scanned_files() -> tuple:
    cr = rules()
    files = []
    for path in repo_files():
        relative = rel(path)
        if cr.in_scope(relative) and cr.file_kind(relative) is not None:
            files.append((relative, path.read_text(encoding="utf-8", errors="replace")))
    return tuple(files)


@lru_cache(maxsize=1)
def catalogue() -> dict:
    """Rows of the requirement tables: ID -> list of cells."""
    rows = {}
    for line in DOC.read_text(encoding="utf-8").splitlines():
        match = re.match(r"^\|\s*((SR|CR|ORG)-[A-Z0-9]*-?\d{2})\s*\|", line)
        if match:
            rows[match.group(1)] = [cell.strip() for cell in line.strip().strip("|").split("|")]
    return rows
