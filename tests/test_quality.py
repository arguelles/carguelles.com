import subprocess
import sys


def test_page_sizes(site):
    for p in site.rglob("*.html"):
        assert p.stat().st_size < 300_000, p


def test_og_tags(html):
    h = html("index.html")
    assert h.select_one("meta[property='og:title']")
    assert h.select_one("meta[property='og:image']")["content"].startswith("http")


def test_favicon_exists(site, html):
    assert (site / "favicon.svg").exists()
    assert html("index.html").select_one("link[rel='icon']")["href"].endswith("favicon.svg")


def test_check_release_fails_on_drafts(repo, tmp_path):
    public = tmp_path / "public"
    (public / "p").mkdir(parents=True)
    (public / "p" / "index.html").write_text('<h1>T<span class="draft-badge">draft</span></h1>')
    r = subprocess.run([sys.executable, "scripts/check_release.py", str(public)], capture_output=True, text=True, cwd=repo)
    assert r.returncode == 1
    assert "draft-badge" in r.stdout


def test_check_release_allow_drafts_passes(site, repo):
    r = subprocess.run([sys.executable, "scripts/check_release.py", str(site), "--allow-drafts"], capture_output=True, text=True, cwd=repo)
    assert r.returncode == 0


def test_images_are_webp_with_srcset(html):
    img = html("research/index.html").select_one(".research-tiles img")
    src = img.get("src", "")
    if src.endswith(".svg"):
        return  # placeholders pass through unprocessed; real raster images get srcset
    assert "srcset" in img.attrs and ".webp" in img["srcset"]


def test_group_photo_is_processed_raster(html):
    img = html("group/index.html").select_one(".group-photo img")
    assert ".webp" in img["srcset"] and "480w" in img["srcset"] and img["loading"] == "lazy"
    assert img["width"] and img["height"]


def test_hero_is_real_illustration(html):
    img = html("index.html").select_one(".hero img")
    assert "srcset" in img.attrs and "tambo" in img["src"]
    assert img["loading"] == "eager"


def test_topic_tiles_use_raster_where_available(html):
    srcs = [i["src"] for i in html("research/index.html").select(".research-tiles img")]
    assert sum(1 for s in srcs if ".webp" in s) >= 4


def test_mobile_has_no_fixed_width_grid_tracks(repo):
    """Every single-column mobile grid must use minmax(0, 1fr) so wide images cannot widen the page."""
    css = (repo / "assets/css/main.css").read_text()
    mobile = css[css.index("@media (max-width: 900px)"):]
    assert "grid-template-columns: 1fr;" not in mobile


def test_portrait_and_press_photo_are_real(html):
    home = html("index.html").select_one(".intro .portrait img")
    press = html("press/index.html").select_one(".press-photo img")
    assert "carlos-portrait" in home["src"] and "srcset" in home.attrs
    assert "carlos-press" in press["src"] and "srcset" in press.attrs
    assert html("press/index.html").select_one("a[href$='/press/ArguellesDelgado-press-photo.jpg']")


def test_site_refers_to_carlos_as_they(site):
    """Carlos uses they/them. No he/him/his anywhere on the site, in any language version."""
    import re
    bad = []
    for p in list(site.rglob("*.html")) + list(site.rglob("*.txt")):
        text = re.sub(r"<[^>]+>", " ", p.read_text(errors="ignore"))
        for m in re.finditer(r"\b(He|he|Him|him|His|his|Himself|himself)\b", text):
            if re.search(r"[A-Z]\.\s*$", text[max(0, m.start()-3):m.start()]):
                continue  # a co-author surname such as "X. He"
            bad.append((str(p.relative_to(site)), text[max(0, m.start()-40):m.end()+40].replace("\n", " ")))
    assert not bad, bad[:10]


def test_english_pages_use_us_spelling(site):
    """Carlos wants US English throughout: no flavour, centre, kilometre, -ise, honour, colour."""
    import re
    british = re.compile(r"\b(flavours?|flavoured|colours?|centres?|kilometres?|metres?|organis(e|es|ed|ing)|finalis(e|es|ed|ing)|optimis(e|es|ed|ing|ation)|"
                         r"analys(e|ed|ing)|honours?|behaviours?|neighbours?|programmes?|modelling|modelled|catalogue|grey|whilst|amongst)\b", re.I)
    bad = []
    for p in site.rglob("*.html"):
        if p.relative_to(site).parts[0] == "es":
            continue
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(p.read_text(errors="ignore"), "html.parser")
        for el in soup.select(".pub-list, .pub, .pub-title"):
            el.decompose()  # paper titles are quoted as published
        text = soup.get_text(" ")
        text = re.sub(r"\b[A-Z][a-z]+ Centre\b", "", text)  # proper names such as a "… Centre" institution
        for m in british.finditer(text):
            bad.append((str(p.relative_to(site)), text[max(0, m.start()-30):m.end()+30].replace("\n", " ")))
    assert not bad, bad[:12]


def test_english_prose_uses_the_oxford_comma(site):
    """Carlos wants the serial comma everywhere: every three-item series in English prose carries ", and" / ", or"."""
    import re
    checks = {
        "group/index.html": ["undergraduates, graduate students, and postdocs", "IceCube, KM3NeT, and TAMBO"],
        "index.html": ["IceCube, KM3NeT, and TAMBO collaborations"],
        "press/index.html": ["densest, most distant, and most violent"],
        "research/oscillations/index.html": ["Super-Kamiokande, IceCube, and KM3NeT/ORCA", "non-standard interactions, and quantum gravity"],
        "research/telescopes/index.html": ["good angular resolution, and unambiguous flavor identification"],
        "group/join/index.html": ["postdoc, undergraduate, or visitor"],
    }
    for page, phrases in checks.items():
        text = re.sub(r"\s+", " ", (site / page).read_text())  # raw: some series sit in meta descriptions
        for phrase in phrases:
            assert phrase in text, (page, phrase)


def test_release_check_passes_on_the_site(site, repo):
    """Go-live gate: no draft badge or placeholder anywhere; missing press links are only a warning."""
    r = subprocess.run([sys.executable, "scripts/check_release.py", str(site)], capture_output=True, text=True, cwd=repo)
    assert r.returncode == 0, r.stdout
    assert "draft-badge" not in r.stdout


def test_release_check_warns_on_press_without_url(repo, tmp_path):
    public = tmp_path / "public"
    public.mkdir()
    (public / "index.html").write_text("<h1>ok</h1>")
    r = subprocess.run([sys.executable, "scripts/check_release.py", str(public)], capture_output=True, text=True, cwd=repo)
    assert r.returncode == 0
    assert "warning: data/press.yaml" in r.stdout


def test_no_claim_that_tambo_is_being_built_in_peru(site, repo):
    """TAMBO has candidate sites in the Colca valley; the site must never say it is being built or located there."""
    import re
    bad_patterns = [
        r"(?<!prototype for )TAMBO[^.]{0,80}being built", r"TAMBO[^.]{0,80}que se construye", r"observatorio que se construye",
        r"TAMBO[^.]{0,60}(observatory|observatorio)[^.,]{0,20} (in|en) (the |el )?(Peru|Perú|Colca)",
        r"TAMBO neutrino observatory in Peru", r"TAMBO observatory in Peru", r"observatorio TAMBO en el valle",
        r"being built in (a canyon|the Colca)", r"se construye en (un cañón|el valle del Colca)",
        r"crosses the Colca canyon wall", r"TAMBO Phase 1 construction grant",
    ]
    texts = {p.relative_to(site).as_posix(): p.read_text() for p in site.rglob("*.html")}
    for f in ("static/press/bio-short.txt", "static/press/bio-corta.txt"):
        texts[f] = (repo / f).read_text()
    hits = []
    for name, t in texts.items():
        t = re.sub(r"\s+", " ", t)
        for pat in bad_patterns:
            for m in re.finditer(pat, t):
                hits.append((name, m.group(0)[:90]))
    assert not hits, sorted(set(hits))[:15]
    about = re.sub(r"\s+", " ", texts["about/index.html"])
    assert "whose candidate sites are in the Colca valley in Peru" in about
