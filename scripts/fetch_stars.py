"""Fetch GitHub star counts for the repositories in data/software.yaml into data/stars.json.

Usage: python scripts/fetch_stars.py [--out PATH]
On any error the script exits 1 and leaves the existing file untouched.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

import requests
import yaml

SOFTWARE_YAML = Path("data/software.yaml")


def repos_from_yaml(path: Path = SOFTWARE_YAML) -> list[str]:
    return [entry["repo"] for entry in yaml.safe_load(path.read_text()) if entry.get("repo")]


def fetch_stars(repos: list[str], session) -> dict[str, int]:
    headers = {"Accept": "application/vnd.github+json"}
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    stars: dict[str, int] = {}
    for repo in repos:
        resp = session.get(f"https://api.github.com/repos/{repo}", headers=headers, timeout=30)
        resp.raise_for_status()
        stars[repo] = int(resp.json()["stargazers_count"])
    return stars


def main(out: Path = Path("data/stars.json"), repos: list[str] | None = None) -> None:
    try:
        repos = repos if repos is not None else repos_from_yaml()
        with requests.Session() as session:
            stars = fetch_stars(repos, session)
        out.write_text(json.dumps(stars, indent=1, sort_keys=True) + "\n", encoding="utf-8")
        print(f"wrote {len(stars)} repos to {out}")
    except Exception as exc:  # noqa: BLE001
        print(f"fetch_stars failed: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=Path("data/stars.json"))
    main(out=ap.parse_args().out)
