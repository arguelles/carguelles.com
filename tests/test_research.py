import shutil
import subprocess


def test_six_topic_pages(site):
    assert len(list((site / "research").glob("*/index.html"))) == 6


def test_topic_lists_selected_papers(html):
    h = html("research/oscillations/index.html")
    assert len(h.select(".selected-papers .pub")) >= 3


def test_missing_selected_id_warns(repo, tmp_path):
    copy = tmp_path / "repo"
    shutil.copytree(repo, copy, ignore=shutil.ignore_patterns(".pixi", "public", ".git", ".superpowers", "resources"))
    topic = copy / "content/research/oscillations.md"
    topic.write_text(topic.read_text().replace("selected:\n", "selected:\n  - 9999.99999\n", 1))
    out = tmp_path / "out"
    result = subprocess.run(["hugo", "--destination", str(out)], cwd=copy, capture_output=True, text=True)
    assert result.returncode == 0
    assert "selected id not found: 9999.99999" in result.stdout + result.stderr
    assert (out / "research/oscillations/index.html").exists()


def test_draft_badge(html):
    assert html("research/oscillations/index.html").select_one(".draft-badge")


def test_research_overview_has_tiles(html):
    assert len(html("research/index.html").select(".research-tiles .topic")) == 6


def test_selected_papers_show_figures(html):
    h = html("research/telescopes/index.html")
    figs = h.select(".selected-papers .pub .pub-fig img")
    assert len(figs) >= 3
    assert all(f.get("alt") for f in figs)
    assert h.select_one(".selected-papers .pub.has-fig .pub-fig-credit")


def test_publications_selected_show_figures(html):
    assert len(html("publications/index.html").select("#selected .pub .pub-fig img")) >= 10


def test_education_topic_uses_practicum_photo(html):
    tile = next(t for t in html("index.html").select(".topic") if "education" in t.get_text().lower())
    img = tile.select_one(".img img")
    assert img and "education" in img["src"] and img["src"].endswith(".webp") and "srcset" in img.attrs
    aside = html("research/education/index.html").select_one(".topic-aside img")
    assert aside and "education" in aside["src"] and aside["src"].endswith(".webp")
