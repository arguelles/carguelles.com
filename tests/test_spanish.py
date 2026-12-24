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
