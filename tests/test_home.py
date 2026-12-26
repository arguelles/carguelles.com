from bs4 import BeautifulSoup


def test_hero(html):
    h = html("index.html")
    assert "Hunting new physics with neutrinos" in h.select_one(".hero h1").get_text()
    btns = [a.get_text(strip=True) for a in h.select(".hero .btn")]
    assert btns == ["Join our group", "Press & contact"]
    assert h.select_one(".hero .btn-primary")["href"].endswith("/group/join/")


def test_six_research_tiles(html):
    assert len(html("index.html").select(".research-tiles .topic")) == 6


def test_news_shows_latest_four(html):
    assert len(html("index.html").select(".news-list .row")) == 4


def test_press_band_outlets(html):
    assert "Quanta" in html("index.html").select_one(".press-band").get_text()


def test_all_images_have_alt(site):
    for p in site.rglob("*.html"):
        for img in BeautifulSoup(p.read_text(encoding="utf-8"), "html.parser").find_all("img"):
            assert img.get("alt"), f"{p}: img without alt"


def test_news_rows_have_titles(html):
    for row in html("index.html").select(".news-list .row"):
        assert row.select_one("h4 a").get_text(strip=True)
