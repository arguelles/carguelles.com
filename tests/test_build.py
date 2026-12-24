def test_home_builds(site):
    assert (site / "index.html").exists()


def test_home_has_title(html):
    assert "Carlos" in html("index.html").title.string
