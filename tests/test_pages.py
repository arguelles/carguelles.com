def test_cv_page_links_pdf(html):
    assert html("cv/index.html").select_one("a.btn-primary")["href"].endswith("/cv/ArguellesDelgado-CV.pdf")


def test_talks_grouped_by_year(html):
    years = [h.get_text(strip=True) for h in html("talks/index.html").select("h2.year")]
    assert years == sorted(years, reverse=True)
    assert years[0] == "2026"


def test_software_cards_show_stars(html):
    card = html("software/index.html").select_one(".software-card[data-repo='arguelles/nuSQuIDS']")
    assert card and card.select_one(".stars")


def test_about_lists_memberships(html):
    t = html("about/index.html").get_text()
    assert "IceCube" in t and "KM3NeT" in t and "TAMBO" in t
