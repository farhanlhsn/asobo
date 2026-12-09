import re

import pytest

from app import create_app
from conftest import FIXTURES, entry
from koleksi import Koleksi

S2 = "pemain=4&usia=10&menit=45&cara=lebih"  # skenario kedua


def client_for(catalog, koleksi=None):
    app = create_app(catalog=catalog, koleksi=koleksi)
    app.testing = True
    return app.test_client()


@pytest.fixture
def client(catalog):
    return client_for(catalog)


def text(resp):
    return resp.get_data(as_text=True)


def card_titles(html):
    return re.findall(r'class="card-title"><a [^>]*>([^<]+)</a>', html)


def test_home_without_params_shows_form_only(client):
    r = client.get("/")
    assert r.status_code == 200
    assert 'name="pemain"' in text(r)
    assert "card-title" not in text(r)


def test_scenario_two_ranks_pandemic_first(client):
    html = text(client.get(f"/?{S2}"))
    assert card_titles(html) == ["Pandemic", "Carcassonne"]
    assert "2 permainan cocok" in html
    assert "Diutamakan karena kooperatif (+0,3)." in html


def test_koleksi_fixture_gives_same_result(catalog):
    c = client_for(catalog, FIXTURES / "koleksi.csv")
    assert card_titles(text(c.get(f"/?{S2}"))) == ["Pandemic", "Carcassonne"]


def test_koleksi_filter(catalog):
    c = client_for(catalog, Koleksi.from_ids([822]))
    assert card_titles(text(c.get(f"/?{S2}"))) == ["Carcassonne"]


def test_mark_in_use(client):
    html = text(client.get(f"/?{S2}"))
    assert re.search(r'href="/\?[^"]*dipakai=30549[^"]*"[^>]*>Sedang dipakai', html)
    html = text(client.get(f"/?{S2}&dipakai=30549"))
    assert card_titles(html) == ["Carcassonne"]
    assert "Disembunyikan karena sedang dipakai" in html
    assert "Batalkan" in html and "Tampilkan semua" in html


def test_all_candidates_in_use_message(client):
    html = text(client.get("/?pemain=4&usia=10&menit=45&cara=wajib&dipakai=30549"))
    assert "1 permainan cocok tetapi sedang dipakai." in html
    assert "Ubah ke Lebih suka kooperatif" in html


def test_empty_result_suggestion_link(client):
    html = text(client.get("/?pemain=5&usia=10&menit=30&cara=bebas"))
    assert card_titles(html) == []
    m = re.search(r'<a href="(/\?[^"]+)"[^>]*>Naikkan waktu ke 45 menit</a>', html)
    assert m and "menit=45" in m.group(1) and "pemain=5" in m.group(1)
    assert "ubah jumlah pemain" not in html.lower()


def test_detail_with_search_params(client):
    html = text(client.get(f"/game/30549?{S2}"))
    assert "7,59/10" in html and "108.975 penilai" in html
    assert "Kecocokan dengan pencarianmu" in html
    assert "Cocok, peringkat ke-1 dari 2." in html
    m = re.search(r'<a href="(/\?[^"]+)"[^>]*>Kembali ke hasil', html)
    assert m and all(p in m.group(1).replace("&amp;", "&") for p in S2.split("&"))


def test_detail_without_params(client):
    html = text(client.get("/game/30549"))
    assert "Kembali ke hasil" not in html
    assert "Kecocokan dengan pencarianmu" not in html
    assert "Kalau sedang dipakai" not in html
    assert "Cari permainan" in html


def test_detail_with_invalid_params_has_no_error(client):
    r = client.get("/game/30549?pemain=abc")
    assert r.status_code == 200
    assert "Kembali ke hasil" not in text(r)


def test_detail_empty_metadata(catalog, pandemic):
    g = entry(pandemic, 1, thumbnail="", average=None, bayes=None, users_rated=None)
    c = client_for({**catalog, 1: g})
    html = text(c.get("/game/1"))
    assert "placeholder.svg" in html
    assert re.search(r"Rating</dt>\s*<dd>Belum tersedia", html)


def test_detail_not_in_collection(catalog):
    c = client_for(catalog, Koleksi.from_ids([822]))
    html = text(c.get(f"/game/30549?{S2}"))
    assert "Tidak ada di koleksi kafe" in html


@pytest.mark.parametrize("query", ["pemain=abc&usia=10&menit=45", "pemain=0&usia=10&menit=45",
                                   "pemain=4&usia=150&menit=45", "pemain=4&usia=10&menit=45&cara=xyz",
                                   "pemain=4&usia=10"])
def test_validation_errors(client, query):
    r = client.get(f"/?{query}")
    assert r.status_code == 400
    assert 'class="field-error"' in text(r)
    assert "card-title" not in text(r)


def test_validation_keeps_typed_value(client):
    html = text(client.get("/?pemain=abc&usia=10&menit=45"))
    assert 'value="abc"' in html
    assert 'aria-describedby="pemain-error"' in html


@pytest.mark.parametrize("dipakai", ["abc", ",".join(str(i) for i in range(1, 52))])
def test_invalid_dipakai(client, dipakai):
    assert client.get(f"/?{S2}&dipakai={dipakai}").status_code == 400


def test_unknown_dipakai_ignored(client):
    html = text(client.get(f"/?{S2}&dipakai=999999999"))
    assert card_titles(html) == ["Pandemic", "Carcassonne"]
    assert "999999999" not in html


@pytest.mark.parametrize("path", ["/game/999999999", "/game/abc", "/tidak-ada"])
def test_not_found(client, path):
    r = client.get(path)
    assert r.status_code == 404
    html = text(r)
    assert "<title>Tidak ditemukan — Asobō</title>" in html
    assert '<a class="btn btn-primary" href="/">Cari permainan</a>' in html
    assert 'action="/judul"' in html and "Atau langsung cari judulnya" in html


def test_missing_data_message(tmp_path):
    app = create_app(koleksi=None, data_dir=tmp_path)
    r = app.test_client().get("/")
    assert r.status_code == 503
    assert "python scripts/download_data.py" in text(r)


def test_empty_catalog_is_not_reloaded(tmp_path):
    app = create_app(catalog={}, koleksi=None, data_dir=tmp_path)
    assert app.test_client().get("/").status_code == 200


def test_title_search(client):
    html = text(client.get(f"/judul?q=pan&{S2}"))
    m = re.search(r'<a href="(/game/30549[^"]*)"', html)
    assert m and "pemain=4" in m.group(1)
    assert "Carcassonne" in text(client.get("/judul?q=CARC"))
    assert "minimal 2 huruf" in text(client.get("/judul?q=p"))
    assert "Tidak ada judul yang memuat" in text(client.get("/judul?q=zzz"))
    html = text(client.get("/judul?q=pan&pemain=abc"))
    assert re.search(r'<a href="/game/30549"', html)


def test_results_page_has_title_search_box(client):
    html = text(client.get(f"/?{S2}"))
    assert 'action="/judul"' in html
    assert "Kenapa game tertentu tidak muncul?" in html


def test_identity(client):
    html = text(client.get("/"))
    assert "Asobō" in html
    assert "Ratusan kotak di rak. Satu yang pas untuk mejamu." in html
    assert "Tidak berafiliasi dengan Board in the City atau BoardGameGeek" in html
    assert '<span lang="ja"' in html and "遊ぼう" in html
    assert "<title>Pandemic — Asobō</title>" in text(client.get("/game/30549"))


def test_about_data_counts_missing_titles(catalog):
    c = client_for(catalog, FIXTURES / "koleksi.csv")
    resp = c.get("/tentang")
    assert resp.status_code == 200
    html = text(resp)
    assert "<title>Tentang data — Asobō</title>" in html
    assert "1 judul koleksi belum ada di katalog 2022" in html
    assert "TidyTuesday" in html and "https://boardgamegeek.com" in html
    assert "berarti 'ayo main' dalam bahasa Jepang" in html


def test_footer_links_about_page_on_every_page(client):
    for url in ("/", f"/?{S2}", "/game/30549", "/judul?q=pan", "/tentang"):
        html = text(client.get(url))
        assert 'href="/tentang"' in html, url
        assert "Tidak berafiliasi dengan Board in the City atau BoardGameGeek" in html, url
    assert 'href="/tentang" aria-current="page"' in text(client.get("/tentang"))


def critique_catalog(catalog, pandemic):
    a = entry(pandemic, 1, mechanics=("Cooperative Game", "Hand Management"), categories=(),
              minplaytime=30, maxplaytime=30)
    b = entry(pandemic, 2, mechanics=("Cooperative Game", "Hand Management"), categories=())
    return {**catalog, 1: a, 2: b}


def test_critique_on_detail(catalog, pandemic):
    c = client_for(critique_catalog(catalog, pandemic))
    html = text(c.get(f"/game/30549?{S2}"))
    assert "Mirip Pandemic, tetapi…" in html
    assert re.search(r'href="/game/30549\?[^"]*kritik=singkat[^"]*"', html)
    assert "kritik=koop" not in html
    html = text(c.get(f"/game/30549?{S2}&kritik=singkat"))
    assert "30 menit (Pandemic 45 menit)" in html
    links = re.findall(r'href="(/game/1\?[^"]*)"', html)
    assert links and all("kritik" not in l for l in links)


def test_unknown_critique_ignored(catalog, pandemic):
    c = client_for(critique_catalog(catalog, pandemic))
    r = c.get(f"/game/30549?{S2}&kritik=xyz")
    assert r.status_code == 200
    assert "Hasil kritik" not in text(r)
