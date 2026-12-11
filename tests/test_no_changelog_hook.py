"""The no-changelog pre-commit hook that repos copy from .pre-commit-config.yaml."""

from __future__ import annotations

import re
from pathlib import Path

import pytest

CONFIG = (Path(__file__).resolve().parent.parent / ".pre-commit-config.yaml").read_text()


def field(name: str) -> str:
    block = re.search(r"- id: no-changelog\n(.*?)(?=\n\s*\n)", CONFIG, re.S)
    assert block is not None
    value = re.search(rf"^\s+{name}: '([^']+)'$", block.group(1), re.M)
    assert value is not None, name
    return value.group(1)


@pytest.mark.parametrize(
    ("path", "blocked"),
    [
        ("CHANGELOG.md", True),
        ("docs/project/changelog.md", True),
        ("pkg/ChangeLog.md", True),
        ("scripts/changelog-section.sh", False),
        ("docs/changelog-policy.md", False),
    ],
)
def test_the_hook_refuses_a_changelog_anywhere_in_any_case(path: str, blocked: bool) -> None:
    """pre-commit matches `files` with re.search on the path from the repo root."""
    assert (re.search(field("files"), path) is not None) is blocked


def test_the_hook_fails_without_a_script() -> None:
    """`language: fail` needs nothing installed, so a repo copies the hook as it is."""
    assert re.search(r"- id: no-changelog\n(?:.*\n)*?\s+language: fail\n", CONFIG)
