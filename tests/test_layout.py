def test_nav_order(html):
    labels = [a.get_text(strip=True) for a in html("index.html").select("nav a.nav-link")]
    assert labels == ["Home", "Research", "Group", "Publications", "Talks", "Outreach", "Press", "ES"]


def test_cv_button(html):
    assert html("index.html").select_one("nav a.cv-button")["href"].endswith("/cv/")


def test_fonts_are_local(site):
    text = (site / "index.html").read_text()
    assert "fonts.googleapis.com" not in text and "fonts.gstatic.com" not in text
    css = next((site / "css").glob("main.*.css")).read_text()
    assert "/fonts/" in css and "Source Serif 4" in css


def test_footer_links(html):
    hrefs = " ".join(a["href"] for a in html("index.html").select("footer a"))
    assert "inspirehep.net/authors/1074902" in hrefs and "orcid.org/0000-0003-4186-4182" in hrefs
