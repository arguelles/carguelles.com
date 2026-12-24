def test_news_archive_lists_all(html, site):
    n = len(list((site / "news").glob("*/index.html")))
    assert n >= 4
    assert len(html("news/index.html").select(".news-list .row")) == n


def test_news_without_link(html):
    rows = html("news/index.html").select(".news-list .row")
    internal = [r for r in rows if r.select_one("h4 a")["href"].startswith("/news/")]
    external = [r for r in rows if r.select_one("h4 a")["href"].startswith("http")]
    assert internal and external


def test_news_single_page(html):
    h = html("news/2026-12-tambo-nature-astronomy/index.html")
    assert "Nature Astronomy" in h.select_one("h1").get_text()
    assert h.select_one("a.btn")["href"].startswith("https://doi.org/")


def test_rss_exists(site):
    assert (site / "index.xml").exists()
    assert b"<item>" in (site / "index.xml").read_bytes()


def test_result_items_show_figure(html):
    rows = html("news/index.html").select(".news-list .row.is-result")
    assert len(rows) >= 4
    assert all(r.select_one(".news-fig img") for r in rows)
    assert html("index.html").select_one(".news-list .row.is-result .news-fig img")
