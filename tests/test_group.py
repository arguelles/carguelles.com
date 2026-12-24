def test_members_rendered(html):
    cards = html("group/index.html").select(".person-card")
    assert cards and cards[0].select_one("h3").get_text(strip=True).startswith("Carlos")


def test_person_without_photo(html):
    cards = [c for c in html("group/index.html").select(".person-card") if c.get("data-placeholder")]
    assert cards and "person-placeholder" in cards[0].select_one("img")["src"]


def test_alumni_next_optional(html):
    rows = html("group/index.html").select(".alumni li")
    assert any("→" in r.get_text() for r in rows)
    assert any("→" not in r.get_text() for r in rows)


def test_join_sections(html):
    heads = [h.get_text(strip=True) for h in html("group/join/index.html").select("h2")]
    assert heads == ["PhD students", "Postdocs", "Undergraduates", "Visitors"]
