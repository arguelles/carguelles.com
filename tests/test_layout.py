def test_nav_order(html):
    labels = [a.get_text(strip=True) for a in html("index.html").select("nav a.nav-link")]
    assert labels == ["Home", "Research", "Group", "Publications", "Talks", "Outreach", "Press", "ES"]


def test_cv_button(html):
    assert html("index.html").select_one("nav a.cv-button")["href"].endswith("/cv/")


def test_fonts_are_local(site):
    text = (site / "index.html").read_text()
    assert "fonts.googleapis.com" not in text and "fonts.gstatic.com" not in text
    css = next((site / "css").glob("main.*.css")).read_text()
    assert "/fonts/" in css and "Charter" in css


def test_footer_links(html):
    hrefs = " ".join(a["href"] for a in html("index.html").select("footer a"))
    assert "inspirehep.net/authors/1074902" in hrefs and "orcid.org/0000-0003-4186-4182" in hrefs


def _css(site):
    return next((site / "css").glob("main.*.css")).read_text()


def test_only_charter_is_loaded(site):
    import re
    css = _css(site)
    for old in ("Inter", "Source Serif", "IBM Plex"):
        assert old not in css, old
    faces = re.findall(r"@font-face\s*{([^}]*)}", css)
    assert len(faces) == 4
    combos = set()
    for f in faces:
        assert "charter" in f.lower()
        weight = re.search(r"font-weight:\s*(\d+)", f).group(1)
        style = re.search(r"font-style:\s*(\w+)", f).group(1)
        combos.add((weight, style))
    assert combos == {("400", "normal"), ("400", "italic"), ("700", "normal"), ("700", "italic")}


def test_font_files_exist(site):
    import re
    from urllib.parse import urljoin
    css_path = next((site / "css").glob("main.*.css"))
    urls = re.findall(r"url\([\"']?([^)\"']+)[\"']?\)", css_path.read_text())
    fonts = [u for u in urls if u.endswith(".woff2")]
    assert len(fonts) == 4
    for u in fonts:
        target = (css_path.parent / u).resolve()
        assert target.is_file(), u
    for page in ("index.html", "es/index.html"):
        text = (site / page).read_text()
        assert "fonts/charter_regular.woff2" in text and "preload" in text, page


def test_no_uppercase_labels(site):
    assert "uppercase" not in _css(site)


def test_kicker_is_crimson_italic(site):
    import re
    rule = re.search(r"\.kicker\{([^}]*)\}", _css(site)).group(1)
    assert "font-style:italic" in rule and "var(--crimson)" in rule
    assert "letter-spacing" not in rule


def test_home_hero_has_no_kicker(html):
    for page in ("index.html", "es/index.html"):
        doc = html(page)
        h1 = doc.select_one("h1")
        assert h1.find_previous(class_="kicker") is None, page
        text = doc.get_text(" ", strip=True)
        assert "Neutrino physics · IceCube" not in text and "Física de neutrinos · IceCube" not in text, page
