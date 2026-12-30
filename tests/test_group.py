import pytest
def test_members_rendered(html):
    cards = html("group/index.html").select(".person-card")
    assert cards and cards[0].select_one("h3").get_text(strip=True) == "William Thompson"


def test_person_without_photo_shows_initials(html):
    cards = html("group/index.html").select(".person-card")
    card = next(c for c in cards if c.select_one("h3").get_text(strip=True) == "Hannah Murphy")
    assert card.select_one(".initials span").get_text(strip=True) == "HM"
    card = next(c for c in cards if c.select_one("h3").get_text(strip=True) == "Luke Lelli")
    assert card.select_one(".initials span").get_text(strip=True) == "LL"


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


LPPC_PHOTO_MEMBERS = [
    "William Thompson", "Nicholas Kamp", "Gonzalo Herrera", "Miaochen (Andy) Jin", "Pavel Zhelnin",
    "Felix Yu", "Kiara Carloni", "Alex Wen", "Tanvi Krishnan", "Miller MacDonald", "Luc Bojorquez-Lopez",
]


def test_members_with_lppc_photos_show_a_photo(html, repo):
    """Each current member whose photo came from the LPPC site has a real image on the card, not initials."""
    from PIL import Image

    cards = {c.h3.get_text(strip=True): c for c in html("group/index.html").select(".person-card")}
    for name in LPPC_PHOTO_MEMBERS:
        assert name in cards, name
        img = cards[name].select_one(".ph img")
        assert img is not None, f"{name} still shows initials"
        assert img["alt"] == name
    for f in (repo / "assets" / "img" / "people").glob("*.jpg"):
        w, h = Image.open(f).size
        assert abs(w / h - 0.8) < 0.02, (f.name, w, h)  # 4:5 like the card


@pytest.mark.parametrize("name,slug", [("Shefali", "shefali"), ("Eliot Genton", "genton"), ("Philip Weigel", "weigel"), ("Alba Burgos-Mondéjar", "burgos-mondejar"), ("Benjamin Charette", "charette"), ("Shane Komeiji", "komeiji"), ("Gandab Mammadova", "mammadova"), ("Ruby Holt", "holt"), ("Roman Kemper", "kemper"), ("Jorge Prado", "prado"), ("Jakia Tanjur Chowdhury", "chowdhury"), ("Steven Eulig", "eulig")])
def test_card_shows_photo_sent_by_carlos(html, name, slug):
    card = next(c for c in html("group/index.html").select(".person-card") if name in c.get_text())
    img = card.select_one(".ph img")
    assert img is not None and slug in img["src"]


def test_group_intro_follows_review(html):
    text = html("group/index.html").get_text(" ", strip=True)
    assert "Our group is based in Cambridge, MA" in text
    assert "notably for TAMBO in Peru" in text
    assert "twice a year we go on group retreats to the mountains or the beaches of the Northeast" in text
    assert "Students meet with me weekly, in person or on Zoom depending on availability" in text
    assert "We meet weekly" not in text
    assert "Part of our group is in Cambridge" not in text


def test_join_intro_follows_review(html):
    text = html("group/join/index.html").get_text(" ", strip=True)
    for phrase in [
        "Our group takes new undergraduate students every year and, in most years, graduate students",
        "whether positions are available or opening soon",
        "a broad interest in physics, data analysis, phenomenology, and instrumentation",
        "prior experience with neutrino telescopes is helpful",
        "smart and enthusiastic scientists from all backgrounds",
        "Undergraduate projects can be broad, including computational work, data analysis, or instrumentation",
    ]:
        assert phrase in text, phrase
    assert "willingness to write code" not in text
    assert "Most undergraduate projects are computational" not in text
