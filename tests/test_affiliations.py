"""Affiliations & funding strip, leadership block, and the real group roster."""


def test_home_has_affiliations_strip_with_logos(html):
    strip = html("index.html").select_one("section.affiliations")
    assert strip, "home page needs an affiliations/funding strip"
    logos = strip.select(".logo-wall a img")
    assert len(logos) >= 10
    assert all(i.get("alt") for i in logos)
    heads = [h.get_text(strip=True) for h in strip.select("h2, h3")]
    assert any("Supported by" in h for h in heads)
    assert any("Affiliations" in h for h in heads)


def test_affiliation_links_go_to_the_institution(html):
    strip = html("index.html").select_one("section.affiliations")
    hrefs = [a["href"] for a in strip.select(".logo-wall a")]
    assert any("nsf.gov" in h for h in hrefs) and any("iaifi.org" in h for h in hrefs)


def test_about_lists_funding_with_grant_titles(html):
    sec = html("about/index.html").select_one("#funding")
    assert sec and "Packard" in sec.get_text() and "CAREER" in sec.get_text()
    assert "USD" not in sec.get_text()  # no dollar amounts on the site


def test_about_has_leadership_section(html):
    sec = html("about/index.html").select_one("#leadership")
    assert sec
    t = sec.get_text()
    assert "TAMBO" in t and "Global Neutrino Network" in t and "Peruvian Congress" in t


def test_group_members_are_real(html):
    cards = html("group/index.html").select(".person-card")
    names = [c.select_one("h3").get_text(strip=True) for c in cards]
    assert not any(c.get("data-placeholder") for c in cards)
    assert "Nicholas Kamp" in names and "Kiara Carloni" in names
    assert len(cards) >= 15


def test_group_sections_in_order(html):
    heads = [h.get_text(strip=True) for h in html("group/index.html").select("h2")]
    assert heads[:4] == ["Postdocs", "Graduate students", "Undergraduates", "Visitors"]
    assert "Alumni" in heads


def test_alumni_grouped_with_destinations(html):
    page = html("group/index.html")
    groups = [h.get_text(strip=True) for h in page.select(".alumni-group h3")]
    assert groups[:2] == ["Postdocs", "PhD students"]
    t = page.select_one(".alumni-group").get_text()
    assert "Universidad Autónoma de Madrid" in t
