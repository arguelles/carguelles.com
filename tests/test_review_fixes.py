"""Tests added in the final review fix pass. Each reproduces a reviewer finding."""

import json
import subprocess
from pathlib import Path

import pytest
import yaml
from bs4 import BeautifulSoup

from scripts.fetch_inspire import main as inspire_main


@pytest.fixture(scope="session")
def subpath_site(tmp_path_factory, repo) -> Path:
    out = tmp_path_factory.mktemp("subpath")
    subprocess.run(["hugo", "--minify", "--destination", str(out), "--baseURL", "https://example.org/sub/"],
                   check=True, cwd=repo, capture_output=True, text=True)
    return out


def _internal_urls(site: Path):
    for page in site.rglob("*.html"):
        soup = BeautifulSoup(page.read_text(encoding="utf-8"), "html.parser")
        for tag in soup.find_all(["a", "link", "script", "img", "source"]):
            for attr in ("href", "src"):
                v = tag.get(attr)
                if v and v.startswith("/"):
                    yield page.relative_to(site), v
            for v in (tag.get("srcset") or "").split(","):
                v = v.strip().split(" ")[0]
                if v.startswith("/"):
                    yield page.relative_to(site), v


def test_subpath_build_has_no_root_absolute_urls(subpath_site):
    bad = [(p, u) for p, u in _internal_urls(subpath_site) if not u.startswith("/sub/")]
    assert not bad, bad[:10]


def test_subpath_css_fonts_are_relative(subpath_site):
    css = next((subpath_site / "css").glob("main.*.css")).read_text()
    assert "url(/fonts" not in css and "url(../fonts/" in css


def test_every_internal_link_resolves(site):
    missing = set()
    for page, url in _internal_urls(site):
        path = url.split("#")[0].split("?")[0]
        target = site / path.lstrip("/")
        if path.endswith("/"):
            target = target / "index.html"
        if not target.exists():
            missing.add((str(page), url))
    assert not missing, sorted(missing)[:10]


def test_footer_email_links_to_press_contact(html):
    a = html("research/index.html").select_one("footer a.contact-link")
    assert a["href"].endswith("/press/#contact")


def test_press_contact_readable_without_js(html):
    a = html("press/index.html").select_one(".contact a.contact-link")
    assert "carguelles [at] fas.harvard.edu" in a.get_text()


def test_contact_script_on_every_page(html):
    assert any("contact" in (s.get("src") or "") for s in html("talks/index.html").select("script"))


def test_deploy_runs_after_inspire_refresh(repo):
    wf = yaml.safe_load((repo / ".github/workflows/deploy.yml").read_text())
    on = wf.get("on") or wf.get(True)
    assert "workflow_run" in on
    assert "Refresh publications from INSPIRE" in on["workflow_run"]["workflows"]


def test_fetch_refuses_empty_result(tmp_path, monkeypatch):
    target = tmp_path / "publications.json"
    target.write_text(json.dumps({"count": 600, "items": [{"id": 1}] * 600}))
    monkeypatch.setattr("scripts.fetch_inspire.fetch_all", lambda *a, **k: [])
    with pytest.raises(SystemExit):
        inspire_main(out=target)
    assert json.loads(target.read_text())["count"] == 600


def test_fetch_refuses_large_shrink(tmp_path, monkeypatch):
    target = tmp_path / "publications.json"
    target.write_text(json.dumps({"count": 600, "items": [{"id": 1}] * 600}))
    rec = {"metadata": {"control_number": 1, "titles": [{"title": "T"}], "authors": [], "earliest_date": "2020-01-01"}}
    monkeypatch.setattr("scripts.fetch_inspire.fetch_all", lambda *a, **k: [rec] * 100)
    with pytest.raises(SystemExit):
        inspire_main(out=target)
    assert json.loads(target.read_text())["count"] == 600


def test_sun_is_not_used_for_text(repo):
    css = (repo / "assets/css/main.css").read_text()
    assert "--sun-text:" in css
    assert "color: var(--sun);" not in css


def test_language_toggle_points_to_translation(html):
    en = html("press/index.html").select_one("nav a.nav-link.lang")
    assert en["href"].endswith("/es/prensa/")
    es = html("es/prensa/index.html").select_one("nav a.nav-link.lang")
    assert es["href"].endswith("/press/")


def test_hreflang_alternates(html):
    links = html("press/index.html").select("link[rel='alternate'][hreflang]")
    langs = {l["hreflang"]: l["href"] for l in links}
    assert "es" in langs and "en" in langs and "x-default" in langs


def test_spanish_cv_button_points_to_english_cv(html):
    assert html("es/index.html").select_one("nav a.cv-button")["href"] == "/cv/"


def test_home_copy_after_first_review(html):
    """Carlos's first review round: hero says 'the Andes', bio names him spokesperson,
    TAMBITO is mentioned, and the Nature World View (not his) is gone."""
    home = html("index.html")
    text = home.get_text(" ")
    assert "to the Andes." in text and "Peruvian Andes" not in text
    assert "spokesperson of the TAMBO" in text
    assert "TAMBITO" in text
    assert "neutrino phenomenologist" in text
    assert "World View" not in text
    research = html("research/index.html").get_text(" ")
    assert "atmospheric and astrophysical neutrinos" in research
    assert "Annihilation, decay, and scattering signatures from the Galaxy and the Sun." in research
    news = html("news/index.html").get_text(" ")
    assert "humanities can help make physics greener" in news
    assert "evidence for the normal ordering" in news
    assert "prefers the normal ordering" not in news
