"""Outreach page: videos with links, event photo, no view counts; Instagram in the footer."""
import re


def test_mafe_videos_listed_with_links(html):
    items = html("outreach/index.html").select(".outreach-item a")
    hrefs = {a["href"] for a in items}
    assert "https://www.youtube.com/watch?v=3b1W7fC4VzE" in hrefs
    assert "https://www.youtube.com/watch?v=8P08Urpdkbo" in hrefs
    es = {a["href"] for a in html("es/divulgacion/index.html").select(".outreach-item a")}
    assert "https://www.youtube.com/watch?v=3b1W7fC4VzE" in es


def test_no_view_counts_on_outreach(site):
    for p in ("outreach/index.html", "es/divulgacion/index.html"):
        t = (site / p).read_text().lower()
        assert not re.search(r"million|millones|views|visualizaciones", t), p


def test_outreach_event_photo_with_caption(html):
    for p in ("outreach/index.html", "es/divulgacion/index.html"):
        fig = html(p).select_one("figure.outreach-photo")
        assert fig and fig.select_one("img") and "astronomy-on-tap" in fig.select_one("img")["src"]
        assert "Astronomy on Tap" in fig.select_one("figcaption").get_text()


def test_instagram_in_footer_and_press(html):
    assert html("index.html").select_one("footer a[href='https://www.instagram.com/carguellesdel/']")
    assert html("press/index.html").select_one(".press-aside a[href='https://www.instagram.com/carguellesdel/']")
    assert not html("index.html").select_one("footer a[href*='bsky']")


def test_zaca_tv_videos_sit_under_one_entry(html):
    for page in ("outreach/index.html", "es/divulgacion/index.html"):
        h = html(page)
        rows = [li for li in h.select(".outreach-list > .outreach-item") if "Zaca TV" in li.get_text() or "Mafe" in li.get_text()]
        assert len(rows) == 1, page
        parts = rows[0].select(".outreach-parts li a")
        assert [a["href"] for a in parts] == ["https://www.youtube.com/watch?v=3b1W7fC4VzE", "https://www.youtube.com/watch?v=8P08Urpdkbo"], page
        assert "Somos lo que somos" in rows[0].select_one("b").get_text()


def test_congress_forum_uses_its_official_name(html):
    for page in ("outreach/index.html", "es/divulgacion/index.html"):
        text = html(page).get_text(" ", strip=True)
        assert "Foro Internacional Creación del Ministerio de Ciencia, Tecnología e Innovación" in text, page
        assert "international forum on the creation" not in text, page


def test_benassal_eclipse_event_listed(html):
    url = "https://www.uv.es/uvweb/fisica/es/noticias/gabriela-barenboim-oscar-vives-profesores-del-departamento-fisica-teorica-organizan-observacion-del-eclipse-del-dia-12-agosto-benassal-castello-1285923244418/Novetat.html?id=1286498823718"
    for page in ("outreach/index.html", "es/divulgacion/index.html"):
        h = html(page)
        row = next((li for li in h.select(".outreach-item") if "Benassal" in li.get_text()), None)
        assert row is not None, page
        assert row.select_one(f'a[href="{url}"]'), page
        text = row.get_text(" ", strip=True)
        assert "12 August 2026" in text and "Barenboim" in text and "Spain" in text


def test_noches_de_fisica_is_in_peru(html):
    for page in ("outreach/index.html", "es/divulgacion/index.html"):
        row = next(li for li in html(page).select(".outreach-item") if "Noches de Física" in li.get_text())
        assert "Peru" in row.get_text(), page
