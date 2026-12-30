def test_spanish_pages_exist(site):
    for p in ["es/index.html", "es/divulgacion/index.html", "es/prensa/index.html"]:
        assert (site / p).exists(), p


def test_spanish_nav(html):
    labels = [a.get_text(strip=True) for a in html("es/index.html").select("nav a.nav-link")]
    assert labels == ["Inicio", "Divulgación", "Prensa", "EN"]


def test_html_lang(html):
    assert html("es/index.html").html["lang"] == "es"
    assert html("index.html").html["lang"] == "en"


def test_spanish_outreach_only_spanish_items(html):
    items = html("es/divulgacion/index.html").select(".outreach-item")
    assert items and all(i["data-lang"] == "es" for i in items)


def test_spanish_press_has_bio_and_contact(html):
    h = html("es/prensa/index.html")
    assert h.select_one("a[href$='/press/bio-corta.txt']")
    assert h.select_one("a.contact-link")


def test_spanish_home_follows_review(html):
    text = html("es/index.html").get_text(" ", strip=True)
    assert "con Francis Halzen" in text
    assert "en el grupo de la profesora Janet Conrad" in text
    assert "ciencia de frontera se haga desde más partes del mundo" in text
    assert "también se haga desde los Andes" not in text


def test_divulgacion_invites_talks_anywhere_and_links_spanish_press(html):
    h = html("es/divulgacion/index.html")
    text = h.select_one(".page-head, header").get_text(" ", strip=True) + " " + h.get_text(" ", strip=True)
    assert "en España" in text and "otras partes del mundo" in text
    prose_links = [a["href"] for a in h.select(".prose a[href]")]
    assert any(href.endswith("/es/prensa/") for href in prose_links), prose_links


def test_spanish_press_coverage_heading_and_note(html):
    h = html("es/prensa/index.html")
    heads = [x.get_text(strip=True) for x in h.select("h2")]
    assert "Cobertura seleccionada en español" in heads
    note = h.select_one(".coverage-note")
    assert note and "inglés" in note.get_text()
    assert note.select_one('a[href$="/press/#coverage"]')
    assert html("press/index.html").find(id="coverage") is not None
