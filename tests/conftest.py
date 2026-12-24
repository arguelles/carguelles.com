"""Shared fixtures: build the site once per session and parse pages."""

import subprocess
from pathlib import Path

import pytest
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="session")
def repo() -> Path:
    return ROOT


@pytest.fixture(scope="session")
def site(tmp_path_factory, repo) -> Path:
    out = tmp_path_factory.mktemp("public")
    subprocess.run(
        ["hugo", "--minify", "--destination", str(out)],
        check=True,
        cwd=repo,
        capture_output=True,
        text=True,
    )
    return out


@pytest.fixture(scope="session")
def html(site):
    def _parse(rel_path: str) -> BeautifulSoup:
        return BeautifulSoup((site / rel_path).read_text(encoding="utf-8"), "html.parser")

    return _parse
