import shutil
import subprocess


def test_six_topic_pages(site):
    assert len(list((site / "research").glob("*/index.html"))) == 6


def test_topic_lists_selected_papers(html):
    h = html("research/oscillations/index.html")
    assert len(h.select(".selected-papers .pub")) >= 3


def test_missing_selected_id_warns(repo, tmp_path):
    copy = tmp_path / "repo"
    shutil.copytree(repo, copy, ignore=shutil.ignore_patterns(".pixi", "public", ".git", ".superpowers", "resources"))
    topic = copy / "content/research/oscillations.md"
    topic.write_text(topic.read_text().replace("selected:\n", "selected:\n  - 9999.99999\n", 1))
    out = tmp_path / "out"
    result = subprocess.run(["hugo", "--destination", str(out)], cwd=copy, capture_output=True, text=True)
    assert result.returncode == 0
    assert "selected id not found: 9999.99999" in result.stdout + result.stderr
    assert (out / "research/oscillations/index.html").exists()


def test_draft_badge(repo, tmp_path):
    """A page flagged draft_review shows the badge (checked on a copy, so it holds once all pages are approved)."""
    copy = tmp_path / "repo"
    shutil.copytree(repo, copy, ignore=shutil.ignore_patterns(".pixi", "public", ".git", ".superpowers", "resources"))
    topic = copy / "content/research/oscillations.md"
    topic.write_text(topic.read_text().replace("tag: oscillations\n", "tag: oscillations\ndraft_review: true\n", 1))
    out = tmp_path / "out"
    subprocess.run(["hugo", "--destination", str(out)], cwd=copy, check=True, capture_output=True)
    assert 'class="draft-badge"' in (out / "research/oscillations/index.html").read_text()


def test_research_overview_has_tiles(html):
    assert len(html("research/index.html").select(".research-tiles .topic")) == 6


def test_selected_papers_show_figures(html):
    h = html("research/telescopes/index.html")
    figs = h.select(".selected-papers .pub .pub-fig img")
    assert len(figs) >= 3
    assert all(f.get("alt") for f in figs)
    assert h.select_one(".selected-papers .pub.has-fig .pub-fig-credit")


def test_publications_selected_show_figures(html):
    assert len(html("publications/index.html").select("#selected .pub .pub-fig img")) >= 10


def test_education_topic_uses_practicum_photo(html):
    tile = next(t for t in html("index.html").select(".topic") if "education" in t.get_text().lower())
    img = tile.select_one(".img img")
    assert img and "education" in img["src"] and img["src"].endswith(".webp") and "srcset" in img.attrs
    aside = html("research/education/index.html").select_one(".topic-aside img")
    assert aside and "education" in aside["src"] and aside["src"].endswith(".webp")


def test_home_bio_names_phd_and_postdoc_advisors(html):
    text = html("index.html").select_one(".intro-text").get_text(" ")
    assert "under the supervision of Francis Halzen" in text
    assert "Prof. Janet Conrad" in text and "Conrad’s group" in text


def test_oscillations_text_follows_review(html):
    page = html("research/oscillations/index.html")
    prose = page.select_one(".prose")
    text = prose.get_text(" ")
    assert "could reveal effects near the Planck scale" in text
    assert "analysis group I lead" not in text and "Prof. Janet Conrad" in text and "MIT" in text
    assert "work with theorists" in text
    assert "strong evidence" in text and "3.3" in text
    hrefs = {a["href"] for a in prose.select("a")}
    assert "https://arxiv.org/abs/2610.12208" in hrefs      # normal-ordering combination
    assert "https://arxiv.org/abs/2211.02666" in hrefs      # a million atmospheric neutrinos
    assert "https://arxiv.org/abs/2308.00105" in hrefs      # decoherence, Nature Physics


def test_topic_nav_points_forward_and_back_to_overview(html):
    first = html("research/oscillations/index.html").select_one("nav.topic-nav")
    assert "←" not in first.get_text()
    assert first.select_one("a.all")["href"].rstrip("/").endswith("/research")
    nxt = first.select_one("a.next")
    assert nxt["href"].rstrip("/").endswith("/research/astro-flavor") and "Next" in nxt.get_text()
    assert "01" in first.select_one(".count").get_text() and "06" in first.select_one(".count").get_text()
    last = html("research/education/index.html").select_one("nav.topic-nav")
    assert last.select_one("a.next")["href"].rstrip("/").endswith("/research/oscillations")


def test_oscillations_people_list(html):
    names = [li.get_text(strip=True) for li in html("research/oscillations/index.html").select(".topic-people li")]
    joined = " ".join(names)
    for who in ("Nicholas Kamp", "Miaochen (Andy) Jin", "Alex Wen", "Tanvi Krishnan"):
        assert who in joined, who
    assert "Luc Bojorquez-Lopez" not in joined


def test_oscillations_alumni_on_topic(html):
    page = html("research/oscillations/index.html")
    alumni = page.select_one(".topic-alumni")
    assert alumni is not None
    text = alumni.get_text(" ")
    assert "Barbara Skrzypek" in text and "Alfonso Garc" in text
    assert "Nicholas Kamp" not in text


def test_astro_flavor_covers_solar_galactic_and_sources(html):
    page = html("research/astro-flavor/index.html")
    text = page.select_one(".prose").get_text(" ")
    for phrase in ("solar atmosphere", "Galactic", "sources"):
        assert phrase in text, phrase
    hrefs = {a["href"] for a in page.select(".prose a")}
    assert "https://arxiv.org/abs/2507.04193" in hrefs      # Milky Way as a laboratory (MacDonald, Carloni)
    assert "https://arxiv.org/abs/2604.06509" in hrefs      # source-informed selection (Lazar)
    people = " ".join(li.get_text(" ") for li in page.select(".topic-people:not(.topic-alumni) li"))
    for who in ("Kiara Carloni", "Luc Bojorquez-Lopez", "Miller MacDonald", "Felix Yu"):
        assert who in people, who
    alumni = page.select_one(".topic-alumni").get_text(" ")
    assert "Ibrahim Safa" in alumni and "Jeffrey Lazar" in alumni


def test_astro_flavor_text_follows_second_review(html):
    text = html("research/astro-flavor/index.html").get_text(" ", strip=True)
    for phrase in [
        "is a sign of new physics",
        "inferred from the morphology",
        "Among the three flavors, tau neutrinos",
        "one of the cleanest and most sensitive probes of Planck-scale physics",
        "current and next-generation telescopes",
        "put in context within the global landscape by incorporating observations from IceCube and Auger",
        "Together with my former student Jeff Lazar and my graduate student Pavel Zhelnin",
        "undergraduate student Luc Bojorquez-Lopez",
        "Graduate student Kiara Carloni",
        "The Galaxy as an ultra-long-baseline interferometer.",
        "The Sun as a neutrino source.",
        "former student Jeff Lazar searched for evidence of neutrino emission",
        "current PhD student Felix Yu",
        "LZ",
    ]:
        assert phrase in text, phrase
    for gone in ["As a faculty member", "placed in the global neutrino landscape",
                 "Ibrahim Safa searched", "The Galaxy as a baseline", "Tau neutrinos are the key"]:
        assert gone not in text, gone


def test_research_pages_label_named_students_with_their_role(html):
    osc = html("research/oscillations/index.html").get_text(" ", strip=True)
    assert "led by PhD student Miaochen Jin" in osc


def test_dark_matter_people_follow_review(html):
    page = html("research/dark-matter/index.html")
    people = " ".join(b.get_text(" ", strip=True) for b in page.select(".topic-people:not(.topic-alumni)"))
    alumni = " ".join(b.get_text(" ", strip=True) for b in page.select(".topic-alumni"))
    assert "Nicholas Kamp" in people
    assert "Diyaselis Delgado" in alumni and "Barbara Skrzypek" in alumni
    text = page.get_text(" ", strip=True)
    assert "my former student Diyaselis Delgado" in text
    assert "Postdoctoral fellow Nick Kamp" in text
    hrefs = {a["href"] for a in page.select("a[href]")}
    assert "https://arxiv.org/abs/2205.03416" in hrefs   # Skrzypek & Chianese, decaying dark matter
    assert "https://arxiv.org/abs/2502.09454" in hrefs   # HNL search in DeepCore


def test_dark_matter_lists_genton_and_lazar_with_their_papers(html):
    page = html("research/dark-matter/index.html")
    people = " ".join(b.get_text(" ", strip=True) for b in page.select(".topic-people:not(.topic-alumni)"))
    alumni = " ".join(b.get_text(" ", strip=True) for b in page.select(".topic-alumni"))
    assert "Eliot Genton" in people and "Jeffrey Lazar" in alumni
    hrefs = {a["href"] for a in page.select("a[href]")}
    for a in ("2507.08457", "2507.14943", "2605.06600"):
        assert f"https://arxiv.org/abs/{a}" in hrefs, a
    text = page.get_text(" ", strip=True)
    assert "former student Jeff Lazar" in text and "PhD student Eliot Genton" in text


def test_telescopes_text_follows_review(html):
    h = html("research/telescopes/index.html")
    text = h.get_text(" ", strip=True)
    assert "Our group works on four telescopes" in text
    assert "candidate site" in text and "Colca valley" in text
    assert "will yield new insight into ultra-high-energy astrophysical sources" in text
    assert "confirm the existence of the cosmogenic neutrino flux" in text
    assert "would already reveal" not in text
    em = h.select_one(".topic-body em, .prose em, article em")
    assert em is not None and "Nature Astronomy" in em.get_text()
    assert "experiment concept paper" in text and "design paper" not in text
    assert h.select_one('a[href*="10.1038/s41550-026-02916-4"]')
    people = [li.get_text(" ", strip=True) for li in h.select(".topic-people:not(.topic-alumni) li")]
    for name in ["Nicholas Kamp", "Kiara Carloni", "Tanvi Krishnan", "Shefali Shefali", "Pavel Zhelnin"]:
        assert any(name in p for p in people), name
    assert not any("Alex Wen" in p for p in people)


def test_site_prose_says_our_group_not_the_group(site):
    import re
    bad = []
    for page in ["index.html", "research/telescopes/index.html", "research/astro-flavor/index.html",
                 "research/methods/index.html", "group/index.html", "group/join/index.html", "about/index.html"]:
        text = (site / page).read_text()
        text = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", text, flags=re.S)
        text = re.sub(r"<[^>]+>", " ", text)
        for m in re.finditer(r"\b[Tt]he group\b(?!\s+(page|photo))", text):
            bad.append((page, text[max(0, m.start()-30):m.end()+30].replace("\n", " ")))
    assert not bad, bad


def test_telescopes_gen2_funding_and_synergies(html):
    h = html("research/telescopes/index.html")
    text = h.get_text(" ", strip=True)
    assert "Mid-scale Research Infrastructure" in text and "Harvard among them" in text
    assert h.select_one('a[href*="icecube.wisc.edu/news/awards/2026/12"]')
    assert "SINE and UNDINE" in text and "gravitational-wave detectors" in text
    assert "postdoctoral fellow Nick Kamp" in text
    for arxiv in ["2501.08278", "2605.14279"]:
        in_prose = [a for a in h.select(f'a[href*="{arxiv}"]') if not a.find_parent(class_="selected-papers")]
        assert in_prose, arxiv
    paras = [p.get_text(" ", strip=True) for p in h.select(".prose p")]
    assert paras and paras[-1].startswith("Our group also looks for ways")


def test_education_text_follows_review(html):
    h = html("research/education/index.html")
    text = h.get_text(" ", strip=True)
    assert "We organize the Cosmic Neutrino Practicum" in text and "I organize" not in text
    assert "I teach the introductory electricity and magnetism course" in text
    assert "Prof. Louis Deslauriers" in text and "physics education researcher" in text
    assert "AI" in text and "classroom" in text
    assert [a for a in h.select('a[href*="2611.13583"]') if not a.find_parent(class_="selected-papers")]
    assert [a for a in h.select('a[href*="10.1080/0047231X.2026.2620442"]') if not a.find_parent(class_="selected-papers")]
    pubs = h.select(".selected-papers .pub")
    assert len(pubs) >= 3
    assert not h.select_one('.selected-papers a[href*="2107.12176"]')
    titles = [p.select_one(".pub-title") for p in pubs]
    two_stage = [t for t in titles if "Two-Stage Final Exams" in t.get_text()]
    assert two_stage and "10.1080/0047231X.2026.2620442" in two_stage[0]["href"]
    people = [li.get_text(" ", strip=True) for li in h.select(".topic-people:not(.topic-alumni) li")]
    for name in ["William Thompson", "Nicholas Kamp", "Gonzalo Herrera"]:
        assert any(name in p for p in people), name


def test_methods_text_follows_review(html):
    h = html("research/methods/index.html")
    text = h.get_text(" ", strip=True)
    assert "instrumentation" in h.select_one("h1").get_text().lower()
    for phrase in [
        "neutrino oscillations and the propagation of high-energy neutrinos",
        "Hyper-K, and DUNE",
        "MINERvA, DUNE, and even an eventual muon collider",
        "first open-source neutrino simulation",
        "GraphNeT collaboration to assess machine-learning",
        "statistical methods for telescopes",
        "of which we are a member group",
        "Reina Maruyama", "Spencer Axani", "CosmicWatch", "DM-Ice",
        "installed in the IceCube Upgrade", "in-situ", "water tank", "IceCube-Gen2",
    ]:
        assert phrase in text, phrase
    assert "TauRunner" not in text and "SQuIDS complete the set" not in text
    for arxiv in ["2506.04491", "2406.01745", "2304.14526"]:
        assert [a for a in h.select(f'a[href*="{arxiv}"]') if not a.find_parent(class_="selected-papers")], arxiv
    assert h.select_one('a[href*="iaifi.org"]')
    people = [li.get_text(" ", strip=True) for li in h.select(".topic-people:not(.topic-alumni) li")]
    for name in ["Alex Wen", "Kiara Carloni", "Nicholas Kamp"]:
        assert any(name in p for p in people), name


def test_education_page_is_education_and_outreach(html):
    h = html("research/education/index.html")
    text = h.get_text(" ", strip=True)
    assert "Physics education & outreach" in h.select_one("h1").get_text()
    for phrase in ["sharing the joy of physics", "greater Boston area", "social scientists",
                   "physics education researchers", "Jaco de Swart", "Nature Reviews Physics"]:
        assert phrase in text, phrase
    prose = h.select_one(".prose")
    assert prose.select_one('a[href$="/outreach/"]')
    assert prose.select_one('a[href*="10.1038/s42254-024-00734-z"]')
    titles = [t.get_text() for t in h.select(".selected-papers .pub .pub-title")]
    assert any("humanities can help make physics greener" in t for t in titles)
    tile = next(t for t in html("research/index.html").select(".research-tiles .topic") if "education" in t.get_text().lower())
    assert "outreach" in tile.get_text().lower()
