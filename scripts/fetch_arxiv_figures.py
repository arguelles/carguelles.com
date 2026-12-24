"""Download arXiv e-print sources, extract their figures, and build a contact sheet per paper.

Usage:
  python scripts/fetch_arxiv_figures.py --out DIR [--ids 2507.08070 2405.08070 ...]
  (without --ids, the arXiv ids are read from the `selected:` lists in content/research/*.md)

Layout under DIR (kept outside the repo, e.g. the Dropbox assets-src/arxiv folder):
  DIR/<id>/eprint          raw download
  DIR/<id>/src/            extracted source
  DIR/<id>/renders/NN.png  each figure rendered to PNG, in order of appearance in the TeX
  DIR/sheets/<id>.png      contact sheet of the renders
Requires `pdftoppm` (poppler) and `gs` on PATH for PDF/EPS figures. arXiv asks for ~3 s between requests.
"""

from __future__ import annotations

import argparse
import gzip
import io
import re
import shutil
import subprocess
import sys
import tarfile
import time
from pathlib import Path

import requests
from PIL import Image, ImageDraw

FIG_EXT = {".pdf", ".png", ".jpg", ".jpeg", ".eps", ".ps"}
INCLUDE_RE = re.compile(r"\\(?:includegraphics|includesvg|plotone|epsfig)\s*(?:\[[^\]]*\])?\s*\{([^}]+)\}")
INPUT_RE = re.compile(r"\\(?:input|include|subfile)\s*\{([^}]+)\}")
USER_AGENT = "carguelles.com-figure-fetcher/1 (contact: see site)"


def detect_payload(data: bytes) -> str:
    if data[:4] == b"%PDF":
        return "pdf"
    if data[:2] == b"\x1f\x8b":
        try:
            with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz"):
                return "targz"
        except tarfile.TarError:
            return "gz"
    return "unknown"


def extract(data: bytes, src: Path) -> str:
    src.mkdir(parents=True, exist_ok=True)
    kind = detect_payload(data)
    if kind == "targz":
        with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tf:
            tf.extractall(src, filter="data")
    elif kind == "gz":
        (src / "main.tex").write_bytes(gzip.decompress(data))
    elif kind == "pdf":
        (src / "paper.pdf").write_bytes(data)
    return kind


def _tex_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def figure_order_from_tex(src: Path) -> list[str]:
    """Figure paths in the order they are included, following \\input across files."""
    tex_files = sorted(src.rglob("*.tex"))
    if not tex_files:
        return []
    # start from the file(s) with \documentclass; fall back to all
    roots = [t for t in tex_files if "\\documentclass" in _tex_text(t)] or tex_files
    seen_files: set[Path] = set()
    order: list[str] = []

    def walk(path: Path):
        if path in seen_files or not path.exists():
            return
        seen_files.add(path)
        text = _tex_text(path)
        text = re.sub(r"(?<!\\)%.*", "", text)  # strip comments
        for m in re.finditer(r"\\(includegraphics|includesvg|plotone|epsfig|input|include|subfile)\s*(?:\[[^\]]*\])?\s*\{([^}]+)\}", text):
            cmd, arg = m.group(1), m.group(2).strip()
            if cmd in ("input", "include", "subfile"):
                cand = path.parent / arg
                for c in (cand, cand.with_suffix(".tex"), src / arg, (src / arg).with_suffix(".tex")):
                    if c.exists() and c.is_file():
                        walk(c)
                        break
            else:
                if arg not in order:
                    order.append(arg)

    for r in roots:
        walk(r)
    return order


def _resolve(src: Path, ref: str) -> Path | None:
    ref = ref.split(",")[0].strip()
    cands = [src / ref] + [src / f"{ref}{ext}" for ext in (".pdf", ".png", ".jpg", ".jpeg", ".eps", ".ps")]
    for c in cands:
        if c.is_file():
            return c
    # some sources include graphics without directory
    name = Path(ref).name
    for p in src.rglob("*"):
        if p.is_file() and (p.name == name or p.stem == Path(name).stem) and p.suffix.lower() in FIG_EXT:
            return p
    return None


def find_figures(src: Path) -> list[Path]:
    ordered: list[Path] = []
    for ref in figure_order_from_tex(src):
        p = _resolve(src, ref)
        if p and p not in ordered:
            ordered.append(p)
    rest = sorted(p for p in src.rglob("*") if p.is_file() and p.suffix.lower() in FIG_EXT and p not in ordered and p.name != "paper.pdf")
    return ordered + rest


def render(path: Path, out_png: Path, width: int = 900) -> bool:
    out_png.parent.mkdir(parents=True, exist_ok=True)
    suf = path.suffix.lower()
    try:
        if suf in (".pdf", ".eps", ".ps"):
            pdf = path
            if suf != ".pdf":
                pdf = out_png.with_suffix(".tmp.pdf")
                subprocess.run(["gs", "-q", "-dNOPAUSE", "-dBATCH", "-dEPSCrop", "-sDEVICE=pdfwrite", f"-sOutputFile={pdf}", str(path)], check=True, capture_output=True, timeout=120)
            subprocess.run(["pdftoppm", "-png", "-r", "110", "-f", "1", "-l", "1", "-singlefile", str(pdf), str(out_png.with_suffix(""))], check=True, capture_output=True, timeout=120)
            if pdf != path:
                pdf.unlink(missing_ok=True)
            im = Image.open(out_png).convert("RGB")
        else:
            im = Image.open(path).convert("RGB")
        im.thumbnail((width, width * 2))
        bg = Image.new("RGB", im.size, "white"); bg.paste(im); bg.save(out_png, "PNG", optimize=True)
        return True
    except Exception as exc:  # noqa: BLE001 - report and continue with the next figure
        print(f"  render failed for {path.name}: {exc}", file=sys.stderr)
        return False


def contact_sheet(arxiv_id: str, renders: list[Path], out: Path, cols: int = 4, cell: int = 300) -> None:
    rows = max(1, (len(renders) + cols - 1) // cols)
    sheet = Image.new("RGB", (cols * cell, rows * (cell + 24) + 28), "white")
    d = ImageDraw.Draw(sheet)
    d.text((6, 6), f"{arxiv_id}: {len(renders)} figures", fill="black")
    for i, r in enumerate(renders):
        im = Image.open(r).convert("RGB"); im.thumbnail((cell - 8, cell - 8))
        x, y = (i % cols) * cell + 4, 28 + (i // cols) * (cell + 24)
        sheet.paste(im, (x, y))
        d.text((x, y + cell - 6), f"{i:02d} {r.stem}"[:40], fill="black")
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out, "PNG", optimize=True)


def ids_from_research(content_dir: Path = Path("content/research")) -> list[str]:
    ids: list[str] = []
    for md in sorted(content_dir.glob("*.md")):
        for m in re.finditer(r'^\s*-\s*"?(\d{4}\.\d{4,5})"?\s*$', md.read_text(encoding="utf-8"), re.M):
            if m.group(1) not in ids:
                ids.append(m.group(1))
    return ids


def process(arxiv_id: str, out: Path, session: requests.Session, delay: float = 3.0) -> int:
    d = out / arxiv_id
    raw = d / "eprint"
    if not raw.exists():
        d.mkdir(parents=True, exist_ok=True)
        resp = session.get(f"https://arxiv.org/e-print/{arxiv_id}", headers={"User-Agent": USER_AGENT}, timeout=120)
        resp.raise_for_status()
        raw.write_bytes(resp.content)
        time.sleep(delay)
    src = d / "src"
    if not src.exists():
        kind = extract(raw.read_bytes(), src)
        print(f"{arxiv_id}: {kind}")
    figs = find_figures(src)
    renders_dir = d / "renders"
    if renders_dir.exists():
        shutil.rmtree(renders_dir)
    renders: list[Path] = []
    for i, f in enumerate(figs[:24]):
        png = renders_dir / f"{i:02d}_{f.stem}.png"
        if render(f, png):
            renders.append(png)
    if renders:
        contact_sheet(arxiv_id, renders, out / "sheets" / f"{arxiv_id}.png")
    print(f"{arxiv_id}: {len(figs)} figure files, {len(renders)} rendered")
    return len(renders)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--ids", nargs="*")
    args = ap.parse_args()
    ids = args.ids or ids_from_research()
    with requests.Session() as session:
        for i in ids:
            try:
                process(i, args.out, session)
            except Exception as exc:  # noqa: BLE001
                print(f"{i}: FAILED {exc}", file=sys.stderr)


if __name__ == "__main__":
    main()
