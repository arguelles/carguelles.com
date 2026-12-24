def test_publications_page(html):
    h = html("publications/index.html")
    assert h.select_one("#selected h3").get_text(strip=True) == "Most significant"
    assert "KM3-230213A" in h.select_one("#selected").get_text()
    assert "ultra-high-energy cosmic neutrino" in h.select_one("#selected").get_text().lower()
    years = [x.get_text(strip=True) for x in h.select("#all h3.year")]
    assert years[0] >= "2026"
    assert years == sorted(years, reverse=True)


def test_page_has_no_none(html, site):
    text = (site / "publications/index.html").read_text()
    assert '="None"' not in text and "<nil>" not in text
    for meta in html("publications/index.html").select(".pub-meta"):
        assert "None" not in meta.get_text()


def test_publications_page_size(site):
    assert (site / "publications/index.html").stat().st_size < 300_000


def test_proceedings_on_their_own_page(html, site):
    main = html("publications/index.html")
    assert not main.select('#all .pub[data-type="conference paper"]')
    proc = html("publications/proceedings/index.html")
    assert proc.select('#all .pub[data-type="conference paper"]')
    assert proc.select_one("a.pub-switch")["href"].endswith("/publications/")
