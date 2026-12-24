def test_press_contact_not_plain_mailto(site, html):
    t = (site / "press/index.html").read_text()
    assert "mailto:carguelles@fas.harvard.edu" not in t
    link = html("press/index.html").select_one("a.contact-link")
    assert link["data-user"] == "carguelles" and link["data-domain"] == "fas.harvard.edu"


def test_press_has_photo_and_bio(html):
    h = html("press/index.html")
    assert h.select_one("a[href$='/press/bio-short.txt']")
    assert h.select_one(".press-photo img")


def test_press_coverage_list(html):
    items = html("press/index.html").select(".coverage li")
    assert len(items) >= 20
    assert "Quanta" in " ".join(i.get_text() for i in items)


def test_outreach_spanish_items_marked(html):
    assert html("outreach/index.html").select(".outreach-item[data-lang='es']")


def test_outreach_groups(html):
    heads = [h.get_text(strip=True) for h in html("outreach/index.html").select("h2")]
    assert "Videos" in heads and "Public talks" in heads
