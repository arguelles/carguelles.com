"""Regenerate data/cv_selected.yaml from Carlos's CV PDF.

The CV's "Selected Publications in ..." sections list the papers where Carlos
made significant and essential contributions, by topic. This script reads
those sections and writes the categories for the publications page.

Usage: pixi run cv-selected /path/to/CV.pdf
       python scripts/cv_selected.py CV.pdf [--out data/cv_selected.yaml]

Each paper is resolved against data/publications.json by arXiv id, or by
title when the CV gives no id (or a wrong one, which is reported). A paper
that is not on INSPIRE must be described once in data/cv_selected_extra.yaml
(matched by arXiv id or DOI); the script refuses to write if any paper is
unresolved, so the page never silently loses an entry.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
CATEGORY_NAMES = {
    "Particle Physics": "Particle physics",
    "Astrophysics and Astroparticle Physics": "Astrophysics & astroparticle physics",
    "Statistics, Computing, and Experimental Methods": "Statistics, computing & experimental methods",
    "Physics Education": "Physics education",
    "Physics and Society": "Physics & society",
}
HEADING = re.compile(r"^\s*Selected Publications in ([A-Za-z, ]+?)\s*$", re.M)
ARXIV = re.compile(r"(?:arXiv:|Preprint)\s*(\d{4}\.\d{4,5}|[a-z-]+/\d{7})")
DOI = re.compile(r"DOI:\s*(10\.\d{4,9}/\S+?)\.?(?:\s|$)")
TITLE_END = re.compile(
    r", (?=Preprint|Phys\.|Physical|J\.|Journal|JHEP|JCAP|Nature|Icarus|Eur\.|Comput|Astropart|Astrophys|"
    r"Mon\.|Astron|Science|Rev\.|Proc\.|PoS|Nucl\.|Ann\.|Universe|Symmetry|SciPost|Front\.|Mach\.|Class\.|Encyclopedia)"
)
PAGE_NUMBER = re.compile(r"^\s*\d+/\d+\s*$")


def _entries_from_chunk(raw: str) -> list[dict]:
    """One chunk of CV text (up to a "Contribution:" line) may hold several papers when a paper
    has no contribution line of its own; cut it at each arXiv id so no paper is lost."""
    ids = list(ARXIV.finditer(raw))
    if len(ids) <= 1:
        arxiv = ids[0].group(1) if ids else None
        doi = DOI.search(raw)
        return [{"title": TITLE_END.split(raw, maxsplit=1)[0].strip(), "arxiv": arxiv,
                 "doi": doi.group(1) if doi else None, "raw": raw}]
    out, start = [], 0
    for m in ids:
        seg = raw[start:m.end()]
        out.append({"title": TITLE_END.split(seg, maxsplit=1)[0].strip(), "arxiv": m.group(1), "doi": None, "raw": seg})
        start = m.end()
    return out


def parse_cv_text(text: str) -> list[dict]:
    """Split the CV text into categories, each a list of entries {title, arxiv, doi, raw}."""
    lines = [l for l in text.splitlines() if not PAGE_NUMBER.match(l)]
    text = "\n".join(lines)
    heads = list(HEADING.finditer(text))
    cats = []
    for i, h in enumerate(heads):
        name = CATEGORY_NAMES.get(h.group(1).strip(), h.group(1).strip())
        body = text[h.end(): heads[i + 1].start() if i + 1 < len(heads) else len(text)]
        entries = []
        for chunk in re.split(r"^\s*Contribution:.*$", body, flags=re.M)[:-1]:
            raw = re.sub(r"\s+", " ", chunk).strip()
            if raw and raw[0].islower() and ". " in raw:  # tail of a wrapped "Contribution:" line?
                first, rest = raw.split(". ", 1)
                if not (ARXIV.search(first) or TITLE_END.search(first)):  # a title would carry a marker
                    raw = rest.strip()
            for piece in re.split(r"(?<=[Cc]hapter\.) (?=[A-Z])", raw):  # "…, Invited chapter." then the next paper
                if piece.strip():
                    entries.extend(_entries_from_chunk(piece.strip()))
        cats.append({"category": name, "entries": entries})
    return cats


LIGATURES = str.maketrans({"\ufb00": "ff", "\ufb01": "fi", "\ufb02": "fl", "\ufb03": "ffi", "\ufb04": "ffl"})


def pdf_text(path: Path) -> str:
    from pypdf import PdfReader
    text = "\n".join((p.extract_text() or "") for p in PdfReader(str(path)).pages)
    return text.translate(LIGATURES)


def _norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]", "", s.lower())


def _same_title(a: str, b: str) -> bool:
    """Titles agree when their normalized forms are close (journal and arXiv titles differ in small words)."""
    import difflib
    a_raw, b_raw = a, b
    a, b = _norm(a), _norm(b)
    if not a or not b:
        return False
    if difflib.SequenceMatcher(None, a, b).ratio() >= 0.75:
        return True
    if (a[:30] in b or b[:30] in a) and min(len(a), len(b)) / max(len(a), len(b)) >= 0.6:
        return True
    ta, tb = _tokens(a_raw), _tokens(b_raw)
    return len(ta & tb) / max(1, len(ta | tb)) >= 0.6


def _plausible(inspire_title: str, cv_title: str) -> bool:
    """The CV's arXiv id is trusted when the INSPIRE title shares three significant words with the
    CV title (titles change between preprint and journal); a wrong id shares one or none."""
    return _same_title(inspire_title, cv_title) or len(_tokens(inspire_title) & _tokens(cv_title)) >= 3


def _tokens(s: str) -> set[str]:
    stop = {"a", "an", "the", "of", "for", "in", "with", "and", "on", "at", "to", "from", "using", "its"}
    return {w.rstrip("s") for w in re.findall(r"[a-z0-9]+", s.lower()) if w not in stop and len(w) > 2}


def resolve(entry: dict, pubs: list[dict], extra: list[dict]) -> tuple[dict | None, str | None]:
    """Return (item, warning). Items are {arxiv}, {inspire} or an inline description from extra."""
    by_arxiv = {p["arxiv"]: p for p in pubs if p.get("arxiv")}
    warning = None
    rec = by_arxiv.get(entry["arxiv"]) if entry["arxiv"] else None
    if rec is not None and not (_plausible(rec["title"], entry["title"]) or _norm(rec["title"])[:30] in _norm(entry["raw"])):
        warning = f"CV lists arXiv {entry['arxiv']} for \"{entry['title'][:60]}\" but INSPIRE has that id as \"{rec['title'][:60]}\""
        rec = None
    if rec is None:
        hits = [p for p in pubs if _same_title(p["title"], entry["title"])]
        if hits:
            year_hits = [p for p in hits if p.get("year") and str(p["year"]) in entry["raw"]]
            hits = year_hits or hits
            rec = next((p for p in hits if p.get("arxiv")), hits[0])
    if rec is not None:
        return ({"arxiv": rec["arxiv"]} if rec.get("arxiv") else {"inspire": rec["id"]}), warning
    for x in extra:
        if (entry["arxiv"] and x.get("arxiv") == entry["arxiv"]) or (entry["doi"] and x.get("doi") == entry["doi"]) \
                or _same_title(x.get("title", ""), entry["title"]):
            return dict(x), warning
    return None, warning


def build(cats: list[dict], pubs: list[dict], extra: list[dict]) -> tuple[list[dict], list[str], list[str]]:
    out, unresolved, warnings = [], [], []
    for c in cats:
        items, seen = [], set()
        for e in c["entries"]:
            item, warning = resolve(e, pubs, extra)
            if warning:
                warnings.append(warning)
            if item is None:
                unresolved.append(f"{c['category']}: {e['title'][:90]} (arXiv {e['arxiv']}, DOI {e['doi']})")
                continue
            key = item.get("arxiv") or item.get("inspire") or item.get("doi") or item.get("title")
            if key in seen:
                continue
            seen.add(key)
            items.append(item)
        out.append({"category": c["category"], "items": items})
    return out, unresolved, warnings


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("cv", type=Path, help="the CV PDF")
    ap.add_argument("--out", type=Path, default=ROOT / "data" / "cv_selected.yaml")
    args = ap.parse_args(argv)

    cats = parse_cv_text(pdf_text(args.cv))
    if len(cats) != len(CATEGORY_NAMES):
        print(f"expected {len(CATEGORY_NAMES)} categories, found {[c['category'] for c in cats]}", file=sys.stderr)
        return 1
    pubs = json.loads((ROOT / "data" / "publications.json").read_text())["items"]
    extra_path = ROOT / "data" / "cv_selected_extra.yaml"
    extra = yaml.safe_load(extra_path.read_text()) if extra_path.exists() else []
    out, unresolved, warnings = build(cats, pubs, extra or [])
    for w in warnings:
        print("warning:", w, file=sys.stderr)
    if unresolved:
        print("Papers not on INSPIRE and not in data/cv_selected_extra.yaml:", file=sys.stderr)
        for u in unresolved:
            print("  -", u, file=sys.stderr)
        return 1
    header = (
        "# Generated by scripts/cv_selected.py from Carlos's CV (\"Selected Publications in ...\").\n"
        "# Do not edit by hand: rerun `pixi run cv-selected <CV.pdf>` after a CV update.\n"
        "# Papers absent from INSPIRE are described in data/cv_selected_extra.yaml.\n"
    )
    args.out.write_text(header + yaml.safe_dump(out, allow_unicode=True, sort_keys=False, width=1000))
    print(f"wrote {args.out}: " + ", ".join(f"{c['category']} {len(c['items'])}" for c in out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
