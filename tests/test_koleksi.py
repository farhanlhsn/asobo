from conftest import FIXTURES
from koleksi import Koleksi, load_koleksi


def test_reads_owned_standalone_games_in_catalog(catalog):
    kol = load_koleksi(FIXTURES / "koleksi.csv", catalog)
    assert kol.ids == frozenset({30549, 822})


def test_duplicate_rows_are_merged_with_copy_count(catalog):
    kol = load_koleksi(FIXTURES / "koleksi.csv", catalog)
    assert kol.copies[822] == 2
    assert kol.copies[30549] == 1


def test_ids_missing_from_catalog_are_recorded_not_fatal(catalog):
    kol = load_koleksi(FIXTURES / "koleksi.csv", catalog)
    assert kol.missing == (378040,)
    assert kol.total_titles == 3


def test_expansion_and_not_owned_rows_are_ignored(catalog):
    kol = load_koleksi(FIXTURES / "koleksi.csv", catalog)
    assert 245932 not in kol.copies  # ekspansi
    assert 148494 not in kol.copies  # own = 0


def test_shelf_label_from_comment(catalog):
    kol = load_koleksi(FIXTURES / "koleksi.csv", catalog)
    assert kol.shelf == {822: "C"}


def test_from_ids():
    kol = Koleksi.from_ids([822])
    assert kol.ids == frozenset({822})
    assert kol.missing == ()
