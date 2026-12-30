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


def test_selected_block_has_highlights_then_five_cv_categories(html):
    h = html("publications/index.html")
    cats = [next(c.strings).strip() for c in h.select("#selected .pub-category")]  # heading text without the count badge
    assert cats[0] == "Most significant"
    assert cats[1:] == ["Particle physics", "Astrophysics & astroparticle physics",
                        "Statistics, computing & experimental methods", "Physics education", "Physics & society"]
    jump = [a.get_text(strip=True) for a in h.select("#selected .pub-jump a")]
    assert jump == cats[1:]
    for a in h.select("#selected .pub-jump a"):
        assert h.find(id=a["href"][1:]) is not None, a["href"]


def test_long_categories_open_with_six_papers(html):
    h = html("publications/index.html")
    for cat in h.select("#selected .pub-cv-category"):
        pubs = cat.select(".pub")
        more = cat.select(".pub.pub-more")
        btn = cat.select_one("button.pub-show-all")
        if len(pubs) > 6:
            assert len(more) == len(pubs) - 6 and btn is not None
            assert str(len(pubs)) in btn.get_text()
        else:
            assert not more and btn is None
    pp = h.find(id="cat-particle-physics")
    assert pp and len(pp.select(".pub")) >= 60


def test_cv_categories_render_papers_absent_from_inspire(html):
    h = html("publications/index.html")
    titles = [t.get_text() for t in h.select("#selected .pub-cv-category .pub-title")]
    assert any("Two-Stage Final Exams" in t for t in titles)
    assert any("humanities can help make physics greener" in t for t in titles)
    assert any("Saturn" in t for t in titles)


def test_km3net_nature_paper_has_its_event_display(html):
    """The Nature paper has no arXiv id; its figure is matched by INSPIRE record number."""
    h = html("publications/index.html")
    entry = next(p for p in h.select("#selected .pub") if "Observation of an ultra-high-energy cosmic neutrino" in p.get_text())
    img = entry.select_one(".pub-fig img")
    assert img and img.get("alt") and "km3net-230213a" in img["src"]
    assert entry.select_one(".pub-fig-credit")


def test_cv_categories_offer_a_sort_by_date_or_citations(html):
    h = html("publications/index.html")
    sort = h.select_one("#selected .pub-sort")
    assert sort is not None
    labels = [b.get_text(strip=True) for b in sort.select("button")]
    assert labels == ["Newest first", "Most cited"]
    assert sort.select_one('button[aria-pressed="true"]').get_text(strip=True) == "Newest first"
    for p in h.select("#selected .pub-cv-category .pub"):
        assert p.get("data-date") and p.get("data-cites") is not None
    # the curated highlights above keep their own order and carry no sort control
    first_cat = h.select_one("#selected .pub-category")
    assert first_cat.get_text(strip=True).startswith("Most significant")
    assert sort.find_previous(class_="pub-category") is first_cat or sort.find_previous(class_="pub-jump") is not None
