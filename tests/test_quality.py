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


def test_check_release_fails_on_drafts(site, repo):
    r = subprocess.run([sys.executable, "scripts/check_release.py", str(site)], capture_output=True, text=True, cwd=repo)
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
