def test_members_rendered(html):
    cards = html("group/index.html").select(".person-card")
    assert cards and cards[0].select_one("h3").get_text(strip=True) == "William Thompson"


def test_person_without_photo_shows_initials(html):
    cards = html("group/index.html").select(".person-card")
    card = next(c for c in cards if c.select_one("h3").get_text(strip=True) == "Nicholas Kamp")
    assert card.select_one(".initials span").get_text(strip=True) == "NK"
    card = next(c for c in cards if c.select_one("h3").get_text(strip=True).startswith("Miaochen"))
    assert card.select_one(".initials span").get_text(strip=True) == "MJ"


def test_alumni_next_optional(html):
    rows = html("group/index.html").select(".alumni li")
    assert any("→" in r.get_text() for r in rows)
    assert any("→" not in r.get_text() for r in rows)


def test_join_sections(html):
    heads = [h.get_text(strip=True) for h in html("group/join/index.html").select("h2")]
    assert heads == ["PhD students", "Postdocs", "Undergraduates", "Visitors"]


def test_group_photo_is_cropped_to_the_people(repo):
    """The 2026 retreat photo is trimmed of the empty grass and trees: wide, roughly 16:9."""
    from PIL import Image

    w, h = Image.open(repo / "assets" / "img" / "group" / "group-2026.jpg").size
    assert 1.7 <= w / h <= 1.85, (w, h)
