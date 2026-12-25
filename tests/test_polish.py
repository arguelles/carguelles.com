"""Polish round: CI tests on pull requests, Spanish footer, skip link, no-script menu."""

import yaml


def test_pull_requests_run_the_test_suite(repo):
    wf = yaml.safe_load((repo / ".github" / "workflows" / "test.yml").read_text())
    triggers = wf.get("on", wf.get(True))  # PyYAML reads a bare `on:` key as True
    assert "pull_request" in triggers
    assert "push" in triggers
    steps = wf["jobs"]["test"]["steps"]
    assert "pixi run test" in " ".join(s.get("run", "") for s in steps)
    assert any(str(s.get("uses", "")).startswith("peaceiris/actions-hugo") for s in steps)


def test_footer_is_personal_not_departmental(html):
    """Not an official university site: the footer names only Carlos, in both languages."""
    for page in ("index.html", "es/index.html", "press/index.html"):
        foot = html(page).select_one("footer.site-footer").get_text(" ")
        assert "Carlos A. Argüelles" in foot and "Delgado" not in foot, page
        assert "Harvard" not in foot and "Physics" not in foot and "Física" not in foot, page


def test_spanish_press_page_has_no_english_address(html):
    assert "Department of Physics" not in html("es/prensa/index.html").get_text(" ")
    assert "Departamento de Física" in html("es/prensa/index.html").get_text(" ")


def test_skip_link_is_first_focusable_element(html):
    for page, label in (("index.html", "Skip to content"), ("es/index.html", "Saltar al contenido")):
        doc = html(page)
        first = doc.body.find(["a", "button", "input", "select", "textarea"])
        assert first.get("class") == ["skip-link"], page
        assert first["href"] == "#main"
        assert first.get_text(strip=True) == label
        assert doc.select_one("main#main") is not None


def test_menu_works_without_javascript(html):
    style = html("index.html").select_one("noscript style")
    assert style is not None
    css = style.get_text()
    assert ".nav-links" in css and ".menu-toggle" in css
