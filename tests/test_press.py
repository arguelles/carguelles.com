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


def test_press_photo_has_credit_and_two_downloads(html):
    h = html("press/index.html")
    credit = h.select_one(".press-photo .credit")
    assert credit and "Abrar Sajjad" in credit.get_text()
    assert h.select_one("a[href$='/press/ArguellesDelgado-press-photo.jpg']")
    assert h.select_one("a[href$='/press/ArguellesDelgado-press-photo-studio.jpg']")
    es = html("es/prensa/index.html")
    assert "Abrar Sajjad" in es.select_one(".press-photo .credit").get_text()


def test_about_portrait_differs_from_home_portrait(html):
    home = html("index.html").select_one(".intro .portrait img")["src"]
    about = html("about/index.html").select_one(".about-aside img")["src"]
    assert "carlos-portrait" in home and "carlos-about" in about


def test_press_items_link_to_their_articles(html):
    h = html("press/index.html")
    hrefs = {a["href"] for a in h.select("a[href]")}
    for url in [
        "https://www.newscientist.com/article/2517730-why-a-peruvian-mountain-is-becoming-an-impossible-particle-detector/",
        "https://gizmodo.com/antarcticas-ghost-hunters-inside-the-worlds-biggest-neutrino-detector-2000641949",
        "https://www.popsci.com/science/brilliant-10-2023/",
        "https://www.sciencenews.org/article/carlos-arguelles-physics-sn-10-scientists-to-watch",
        "https://www.bbc.com/mundo/noticias-52800007",
        "https://communities.springernature.com/posts/beyond-einstein-with-neutrinos",
    ]:
        assert url in hrefs, url
