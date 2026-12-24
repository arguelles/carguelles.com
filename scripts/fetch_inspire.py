"""Fetch Carlos's publication list from INSPIRE and write data/publications.json.

Usage: python scripts/fetch_inspire.py [--out PATH]
On any error the script exits 1 and leaves the existing file untouched.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

import requests
import yaml

RECID = 1074902
API = "https://inspirehep.net/api/literature"
FIELDS = ",".join(
    [
        "control_number",
        "titles.title",
        "authors.full_name",
        "authors.recid",
        "collaborations.value",
        "arxiv_eprints.value",
        "dois.value",
        "publication_info",
        "earliest_date",
        "citation_count",
        "document_type",
    ]
)
EXCLUDE_FILE = Path("data/publications_exclude.yaml")
OVERRIDE_FILE = Path("data/publications_overrides.yaml")
MAX_FULL_AUTHORS = 10
TRUNCATED_AUTHORS = 3


def fetch_all(recid: int, session: requests.Session, page_size: int = 250) -> list[dict]:
    """Page through every INSPIRE literature record for the author `recid`."""
    records: list[dict] = []
    page = 1
    while True:
        resp = session.get(
            API,
            params={
                "q": f"authors.recid:{recid}",
                "size": page_size,
                "page": page,
                "sort": "mostrecent",
                "fields": FIELDS,
            },
            timeout=60,
        )
        resp.raise_for_status()
        hits = resp.json()["hits"]["hits"]
        if not hits:
            return records
        records.extend(hits)
        page += 1


def _initials(full_name: str) -> str:
    """'Argüelles Delgado, Carlos A.' -> 'C. A. Argüelles Delgado'."""
    if "," in full_name:
        last, first = [s.strip() for s in full_name.split(",", 1)]
    else:
        parts = full_name.split()
        last, first = parts[-1], " ".join(parts[:-1])
    initials = " ".join(f"{p[0]}." for p in first.replace(".", " ").split() if p)
    return f"{initials} {last}".strip()


def _journal(info: list[dict] | None) -> str | None:
    if not info:
        return None
    pi = info[0]
    title = pi.get("journal_title")
    if not title:
        return None
    parts = [title]
    if pi.get("journal_volume"):
        parts.append(pi["journal_volume"])
    page = pi.get("artid") or pi.get("page_start")
    if page:
        parts[-1] = f"{parts[-1]}, {page}" if len(parts) > 1 else page
    text = " ".join(parts)
    if pi.get("year"):
        text = f"{text} ({pi['year']})"
    return text


_TAG = re.compile(r"<[^>]+>")
_GREEK = {"nu": "ν", "mu": "μ", "tau": "τ", "pi": "π", "gamma": "γ", "alpha": "α", "beta": "β", "delta": "δ", "Delta": "Δ",
          "theta": "θ", "sigma": "σ", "chi": "χ", "phi": "φ", "epsilon": "ε", "eta": "η", "lambda": "λ", "omega": "ω", "Omega": "Ω",
          "to": "→", "rightarrow": "→", "times": "×", "sim": "~", "pm": "±", "geq": "≥", "leq": "≤", "infty": "∞"}


def _latex_to_text(expr: str) -> str:
    expr = re.sub(r"\\bar\{([^}]*)\}", lambda m: m.group(1) + "\u0304", expr)
    expr = re.sub(r"\\(?:mathrm|text|mathbf|textrm|mathit)\{([^}]*)\}", r"\1", expr)
    expr = re.sub(r"\\([A-Za-z]+)", lambda m: _GREEK.get(m.group(1), m.group(1)), expr)
    expr = re.sub(r"[_^]\{([^}]*)\}", r"\1", expr)
    expr = re.sub(r"[_^](\S)", r"\1", expr)
    return expr.replace("{", "").replace("}", "")


def clean_title(title: str) -> str:
    """INSPIRE titles can carry inline MathML or LaTeX math; keep readable text, drop the markup."""
    text = _TAG.sub("", title)
    text = re.sub(r"\$([^$]+)\$", lambda m: _latex_to_text(m.group(1)), text)
    return re.sub(r"\s+", " ", text).strip()


def clean_collaboration(value: str | None) -> str | None:
    """'(IceCube Collaboration)*' -> 'IceCube'."""
    if not value:
        return None
    v = re.sub(r"[^A-Za-z0-9 \-]", "", value)
    v = re.sub(r"\s*Collaboration\d*\s*$", "", v, flags=re.I).strip()
    if v.isupper() and len(v) > 4:
        v = _CANONICAL.get(v.lower(), v)
    return v or None


_CANONICAL = {"icecube": "IceCube", "km3net": "KM3NeT", "tambo": "TAMBO", "antares": "ANTARES", "hawc": "HAWC"}


def normalize(record: dict) -> dict:
    m = record["metadata"]
    authors_raw = m.get("authors", [])
    n = len(authors_raw)
    shown = authors_raw if n <= MAX_FULL_AUTHORS else authors_raw[:TRUNCATED_AUTHORS]
    collab = clean_collaboration((m.get("collaborations") or [{}])[0].get("value"))
    arxiv = (m.get("arxiv_eprints") or [{}])[0].get("value")
    doi = (m.get("dois") or [{}])[0].get("value")
    date = m.get("earliest_date") or ""
    year = int(date[:4]) if date[:4].isdigit() else None
    return {
        "id": m["control_number"],
        "title": clean_title(m["titles"][0]["title"]),
        "authors": [_initials(a["full_name"]) for a in shown],
        "n_authors": n,
        "collaboration": collab,
        "arxiv": arxiv,
        "doi": doi,
        "journal": _journal(m.get("publication_info")),
        "year": year,
        "date": date,
        "citations": int(m.get("citation_count") or 0),
        "type": (m.get("document_type") or ["article"])[0],
        "inspire_url": f"https://inspirehep.net/literature/{m['control_number']}",
    }


def apply_exclusions(pubs: list[dict], path: Path = EXCLUDE_FILE) -> list[dict]:
    """Drop records listed in data/publications_exclude.yaml (INSPIRE control numbers that are not Carlos's)."""
    if not path.exists():
        return pubs
    entries = yaml.safe_load(path.read_text(encoding="utf-8")) or []
    excluded = {int(e["id"]) for e in entries if e.get("id")}
    return [p for p in pubs if int(p["id"]) not in excluded]


def apply_overrides(pubs: list[dict], path: Path = OVERRIDE_FILE) -> list[dict]:
    """Patch fields of records listed in data/publications_overrides.yaml (INSPIRE typos, e.g. a wrong title)."""
    if not path.exists():
        return pubs
    entries = yaml.safe_load(path.read_text(encoding="utf-8")) or []
    fixes = {int(e["id"]): {k: v for k, v in e.items() if k != "id"} for e in entries if e.get("id")}
    return [{**p, **fixes.get(int(p["id"]), {})} for p in pubs]


def write_json(pubs: list[dict], path: Path) -> None:
    items = sorted(pubs, key=lambda p: p.get("date") or "", reverse=True)
    payload = {
        "fetched": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "count": len(items),
        "items": items,
    }
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def main(out: Path = Path("data/publications.json")) -> None:
    try:
        with requests.Session() as session:
            records = fetch_all(RECID, session)
        pubs = apply_overrides(apply_exclusions([normalize(r) for r in records]))
        existing = 0
        if out.exists():
            try:
                existing = int(json.loads(out.read_text(encoding="utf-8")).get("count", 0))
            except (ValueError, AttributeError):
                existing = 0
        if not pubs or (existing and len(pubs) < 0.9 * existing):
            raise RuntimeError(f"refusing to write {len(pubs)} records over an existing {existing}")
        write_json(pubs, out)
        print(f"wrote {len(pubs)} records to {out}")
    except Exception as exc:  # noqa: BLE001 - any failure must leave the file alone
        print(f"fetch_inspire failed: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=Path("data/publications.json"))
    main(out=ap.parse_args().out)
