import pandas as pd
import pytest

from catalog import DataMissingError, build_catalog, load_catalog, unescape_description
from conftest import entry, fixture_frames


def test_fixture_rows_become_games_with_integer_ids(catalog):
    assert sorted(catalog) == [822, 30549]
    assert all(isinstance(i, int) for i in catalog)


def test_pandemic_facts(pandemic):
    assert pandemic.title == "Pandemic"
    assert (pandemic.minplayers, pandemic.maxplayers, pandemic.minage) == (2, 4, 8)
    assert pandemic.dur_max == 45
    assert "Cooperative Game" in pandemic.mechanics
    assert round(pandemic.bayes, 3) == 7.487
    assert round(pandemic.average, 2) == 7.59
    assert pandemic.users_rated == 108975
    assert pandemic.url == "https://boardgamegeek.com/boardgame/30549/pandemic"
    assert pandemic.thumbnail.startswith("https://cf.geekdo-images.com/")
    assert pandemic.description.strip()


def test_display_texts(pandemic, carcassonne):
    assert pandemic.players_text == "2–4 pemain"
    assert pandemic.duration_text == "45 menit"
    assert carcassonne.duration_text == "30–45 menit"
    assert carcassonne.year_text == "2000"


def test_labels_are_mechanics_and_categories(carcassonne):
    assert {"Tile Placement", "Medieval"} <= carcassonne.labels


def test_duplicate_id_raises_value_error():
    details, ratings = fixture_frames()
    with pytest.raises(ValueError, match="duplikat"):
        build_catalog(pd.concat([details, details.iloc[[0]]]), ratings)
    with pytest.raises(ValueError, match="duplikat"):
        build_catalog(details, pd.concat([ratings, ratings.iloc[[0]]]))


def test_na_mechanics_become_empty_list():
    details, ratings = fixture_frames()
    details.loc[0, "boardgamemechanic"] = "NA"
    details.loc[1, "boardgamemechanic"] = float("nan")
    cat = build_catalog(details, ratings)
    assert all(g.mechanics == () for g in cat.values())


def test_double_escaped_description():
    assert unescape_description("Baris satu&amp;#10;Baris dua") == "Baris satu\nBaris dua"
    assert unescape_description("Cook &amp;amp; Son") == "Cook & Son"
    assert unescape_description("Satu&#10;dua") == "Satu\ndua"


def test_zero_bayes_average_is_unknown():
    details, ratings = fixture_frames()
    ratings.loc[0, "bayes_average"] = 0
    cat = build_catalog(details, ratings)
    assert cat[int(ratings.loc[0, "id"])].bayes is None


def test_year_text(pandemic):
    assert entry(pandemic, 1, year=-2200).year_text == "2200 SM"
    assert entry(pandemic, 1, year=0).year_text == "Belum tersedia"


def test_inverted_duration_uses_largest_value(pandemic):
    g = entry(pandemic, 1, minplaytime=45, maxplaytime=30)
    assert (g.dur_min, g.dur_max) == (0, 45)
    assert g.duration_inverted
    assert g.duration_text == "45 menit"


def test_minimum_duration_only(pandemic):
    g = entry(pandemic, 1, minplaytime=20, maxplaytime=0)
    assert (g.dur_min, g.dur_max) == (20, 0)
    assert g.duration_text == "minimal 20 menit (maksimum belum tersedia)"
    assert entry(pandemic, 2, minplaytime=0, maxplaytime=0).duration_text == "Belum tersedia"


def test_single_player_bound_texts(pandemic):
    assert entry(pandemic, 1, minplayers=2, maxplayers=0).players_text == "minimal 2 pemain (maksimum belum tersedia)"
    assert entry(pandemic, 2, minplayers=0, maxplayers=6).players_text == "maksimal 6 pemain (minimum belum tersedia)"
    assert entry(pandemic, 3, minplayers=0, maxplayers=0).players_text == "Belum tersedia"
    assert entry(pandemic, 4, minplayers=2, maxplayers=2).players_text == "2 pemain"


def test_missing_data_dir_raises(tmp_path):
    with pytest.raises(DataMissingError, match="download_data.py"):
        load_catalog(tmp_path)
