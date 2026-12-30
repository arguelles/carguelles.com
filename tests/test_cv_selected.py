"""The selected-publications categories come from Carlos's CV via scripts/cv_selected.py."""
import yaml

FIXTURE = """
Selected Publications in Particle Physics
Probing the Origin of Neutrino Mass with Intense Muon Beams, Preprint arXiv:2611.40455,
Carlos A. Argüelles, Gonzalo Herrera.
Contribution: Guided junior researchers.
Sterile neutrinos, Lorentz violation and more, Phys. Rev. D 100 (2019) 1, A. Author, Preprint
arXiv:1906.00045.
Contribution: Did things.
Atmospheric neutrinos, Encyclopedia of Particle Physics, 1st edition (Elsevier, 2026),
Carlos A. Argüelles, Invited chapter.
Limiting the Parameter Space for Unstable eV-scale Neutrinos Using IceCube Data, Preprint
arXiv:2510.00209, IceCube Collaboration.
Contribution: Worked on the analysis tools.
Selected Publications in Physics and Society
The humanities can help make physics greener, Nature Reviews Physics 6 (2024) 404–405,
Jaco de Swart, Ann C. Thresher, and Carlos A. Argüelles, DOI: 10.1038/s42254-024-00734-z.
Contribution: Co-authored the essay in equal parts.
"""


def test_parser_splits_categories_and_entries():
    from scripts.cv_selected import parse_cv_text
    cats = parse_cv_text(FIXTURE)
    assert [c["category"] for c in cats] == ["Particle physics", "Physics & society"]
    assert [e["arxiv"] for e in cats[0]["entries"]] == ["2611.40455", "1906.00045", None, "2510.00209"]
    assert cats[0]["entries"][2]["title"] == "Atmospheric neutrinos"
    assert cats[0]["entries"][1]["title"].startswith("Sterile neutrinos, Lorentz violation and more")
    assert cats[1]["entries"][0]["arxiv"] is None
    assert cats[1]["entries"][0]["doi"] == "10.1038/s42254-024-00734-z"


def test_generated_categories_match_the_cv(repo):
    cats = yaml.safe_load((repo / "data" / "cv_selected.yaml").read_text())
    names = [c["category"] for c in cats]
    assert names == ["Particle physics", "Astrophysics & astroparticle physics",
                     "Statistics, computing & experimental methods", "Physics education", "Physics & society"]
    counts = [len(c["items"]) for c in cats]
    assert counts[0] >= 60 and counts[1] >= 30 and counts[2] >= 20 and counts[3] == 2 and counts[4] == 1
    inline = [i for c in cats for i in c["items"] if "title" in i]
    assert {i.get("doi") for i in inline} >= {"10.1080/0047231X.2026.2620442", "10.1038/s42254-024-00734-z"}
    assert any(i.get("arxiv") == "1408.2536" for i in inline)  # Icarus paper, not on INSPIRE
    chapter = [i for i in cats[0]["items"] if i.get("doi") == "10.1016/B978-0-443-26598-3.00115-2"]
    assert chapter and chapter[0]["title"] == "Atmospheric neutrinos"
