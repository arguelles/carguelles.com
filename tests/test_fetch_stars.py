import json

import pytest
import requests

from scripts.fetch_stars import fetch_stars, main


class _Resp:
    def __init__(self, stars):
        self._stars = stars

    def raise_for_status(self):
        pass

    def json(self):
        return {"stargazers_count": self._stars}


class _Session:
    def get(self, url, **kw):
        return _Resp(42)


def test_fetch_stars_reads_stargazers():
    assert fetch_stars(["owner/repo"], _Session()) == {"owner/repo": 42}


def test_fetch_stars_failure_leaves_file(tmp_path, monkeypatch):
    target = tmp_path / "stars.json"
    target.write_text("keep")

    def boom(*a, **k):
        raise requests.HTTPError("403")

    monkeypatch.setattr("scripts.fetch_stars.fetch_stars", boom)
    with pytest.raises(SystemExit):
        main(out=target)
    assert target.read_text() == "keep"


def test_main_writes_json(tmp_path, monkeypatch):
    target = tmp_path / "stars.json"
    monkeypatch.setattr("scripts.fetch_stars.fetch_stars", lambda repos, session: {r: 1 for r in repos})
    main(out=target, repos=["a/b"])
    assert json.loads(target.read_text()) == {"a/b": 1}
