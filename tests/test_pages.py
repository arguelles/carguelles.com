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


def test_about_carries_training_and_personal_notes_from_old_site(html):
    text = html("about/index.html").get_text(" ", strip=True)
    for phrase in ["Joachim Kopp and Marcela Carena", "IMPA", "Wisconsin IceCube Particle Astrophysics Center",
                   "Borges", "Peruvian food"]:
        assert phrase in text, phrase


REVIEWED = ["index.html", "about/index.html", "outreach/index.html", "group/index.html", "group/join/index.html",
            "research/oscillations/index.html", "research/astro-flavor/index.html", "research/dark-matter/index.html",
            "research/telescopes/index.html", "research/methods/index.html", "research/education/index.html"]


def test_reviewed_pages_carry_no_draft_badge(site):
    for page in REVIEWED:
        assert "draft-badge" not in (site / page).read_text(), page
