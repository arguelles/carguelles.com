import gzip
import io
import tarfile

from scripts.fetch_arxiv_figures import detect_payload, figure_order_from_tex, find_figures


def test_detect_payload_kinds():
    assert detect_payload(b"%PDF-1.5 rest") == "pdf"
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as tf:
        info = tarfile.TarInfo("main.tex"); data = b"\\documentclass{article}"; info.size = len(data)
        tf.addfile(info, io.BytesIO(data))
    assert detect_payload(buf.getvalue()) == "targz"
    assert detect_payload(gzip.compress(b"\\documentclass{article}")) == "gz"


def test_figure_order_from_tex(tmp_path):
    (tmp_path / "main.tex").write_text(
        r"""\begin{figure}\includegraphics[width=\linewidth]{figs/second.pdf}\end{figure}
        \input{sec2}""")
    (tmp_path / "sec2.tex").write_text(r"\includegraphics{figs/third}")
    (tmp_path / "figs").mkdir()
    for n in ("first.png", "second.pdf", "third.pdf"):
        (tmp_path / "figs" / n).write_bytes(b"x")
    order = figure_order_from_tex(tmp_path)
    assert order[:2] == ["figs/second.pdf", "figs/third"]


def test_find_figures_prefers_tex_order_and_skips_non_figures(tmp_path):
    (tmp_path / "main.tex").write_text(r"\includegraphics{b.pdf}\includegraphics{a}")
    for n in ("a.png", "b.pdf", "c.jpg", "main.bbl", "style.sty"):
        (tmp_path / n).write_bytes(b"x")
    figs = [p.name for p in find_figures(tmp_path)]
    assert figs[:2] == ["b.pdf", "a.png"]
    assert "c.jpg" in figs and "main.bbl" not in figs and "style.sty" not in figs
