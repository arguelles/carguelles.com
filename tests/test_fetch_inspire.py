import json
from pathlib import Path

import pytest
import requests

from scripts.fetch_inspire import clean_title, main, normalize, write_json

FIXTURE = Path(__file__).parent / "fixtures" / "inspire_page.json"


@pytest.fixture
def fixture_records():
    return json.loads(FIXTURE.read_text())["hits"]["hits"]


def test_normalize_collab_paper(fixture_records):
    rec = next(r for r in fixture_records if len(r["metadata"]["authors"]) > 100)
    pub = normalize(rec)
    assert pub["collaboration"] == "IceCube"
    assert len(pub["authors"]) == 3
    assert pub["n_authors"] > 100


def test_normalize_minimal_record():
    pub = normalize({"metadata": {"control_number": 1, "titles": [{"title": "T"}],
                                  "authors": [{"full_name": "Doe, Jane"}], "earliest_date": "2015-03"}})
    assert pub["arxiv"] is None and pub["doi"] is None and pub["journal"] is None
    assert pub["year"] == 2015
    assert pub["authors"] == ["J. Doe"]


def test_author_truncation():
    rec = {"metadata": {"control_number": 2, "titles": [{"title": "T"}],
                        "authors": [{"full_name": f"A{i}, B"} for i in range(11)], "earliest_date": "2020-01-01"}}
    assert len(normalize(rec)["authors"]) == 3


def test_fetch_failure_leaves_file(tmp_path, monkeypatch):
    target = tmp_path / "publications.json"
    target.write_text("keep")

    def boom(*a, **k):
        raise requests.HTTPError("503")

    monkeypatch.setattr("scripts.fetch_inspire.fetch_all", boom)
    with pytest.raises(SystemExit):
        main(out=target)
    assert target.read_text() == "keep"


def test_write_json_sorted(tmp_path):
    write_json([{"date": "2020-01-01"}, {"date": "2024-05-05"}], tmp_path / "p.json")
    data = json.loads((tmp_path / "p.json").read_text())
    assert data["items"][0]["date"] == "2024-05-05"
    assert data["count"] == 2


def test_clean_title_strips_mathml():
    raw = 'When <math display="inline"><mi>C</mi><mi>P</mi><mi>T</mi></math> violation hides'
    assert clean_title(raw) == "When CPT violation hides"


def test_excluded_ids_are_dropped(tmp_path, monkeypatch):
    from scripts.fetch_inspire import apply_exclusions
    pubs = [{"id": 1, "title": "mine"}, {"id": 2992729, "title": "not mine"}]
    excl = tmp_path / "publications_exclude.yaml"
    excl.write_text("- id: 2992729\n  reason: different author\n")
    kept = apply_exclusions(pubs, excl)
    assert [p["id"] for p in kept] == [1]


def test_clean_title_renders_latex_math():
    assert clean_title(r"Strong Constraints from TeV-Scale $\nu_\mu$ Disappearance") == "Strong Constraints from TeV-Scale νμ Disappearance"
    assert clean_title(r"Search for $\nu_e$ and $\bar{\nu}_\mu$ at $E > 1$ TeV") == "Search for νe and ν̄μ at E > 1 TeV"


def test_collaboration_name_is_cleaned():
    rec = {"metadata": {"control_number": 3, "titles": [{"title": "T"}], "authors": [{"full_name": "A, B"}],
                        "collaborations": [{"value": "(IceCube Collaboration)ι"}], "earliest_date": "2024-01-01"}}
    assert normalize(rec)["collaboration"] == "IceCube"


def test_collaboration_variants_are_normalized():
    from scripts.fetch_inspire import clean_collaboration
    assert clean_collaboration("ICECUBE") == "IceCube"
    assert clean_collaboration("IceCube collaboration2") == "IceCube"
    assert clean_collaboration("IceCube-Gen2") == "IceCube-Gen2"


def test_overrides_fix_inspire_title_typos(tmp_path):
    from scripts.fetch_inspire import apply_overrides
    ov = tmp_path / "ov.yaml"
    ov.write_text("- id: 7\n  title: Right title\n")
    pubs = [{"id": 7, "title": "Wrong tilte"}, {"id": 8, "title": "Kept"}]
    out = apply_overrides(pubs, ov)
    assert out[0]["title"] == "Right title" and out[1]["title"] == "Kept"
