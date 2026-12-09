import pytest

from conftest import entry
from recommender import (
    Needs,
    alternatives,
    available_critiques,
    empty_cause,
    explain,
    recommend,
    relax,
)


def ids(result):
    return [m.game.id for m in result.matches]


@pytest.fixture
def pool(pandemic, carcassonne):
    return [pandemic, carcassonne]


def needs(pemain=4, usia=10, menit=45, cara="bebas", suasana="bebas", dipakai=()):
    return Needs(pemain=pemain, usia=usia, menit=menit, cara=cara, suasana=suasana, dipakai=tuple(dipakai))


# --- Skenario utama -------------------------------------------------------------------------

def test_wajib_kooperatif_only_pandemic(pool):
    assert ids(recommend(pool, needs(cara="wajib"))) == [30549]


def test_lebih_suka_kooperatif_ranks_pandemic_first_with_bonus(pool):
    res = recommend(pool, needs(cara="lebih"))
    assert ids(res) == [30549, 822]
    assert round(res.matches[0].score, 3) == 7.787
    assert round(res.matches[1].score, 3) == 7.309


def test_capacity_change_only_carcassonne(pool):
    assert ids(recommend(pool, needs(pemain=5, cara="lebih"))) == [822]


def test_time_too_short_suggests_45_minutes_only(pool):
    n = needs(pemain=5, menit=30)
    assert ids(recommend(pool, n)) == []
    sug = relax(pool, n)
    assert [(s.text, s.count) for s in sug] == [("Naikkan waktu ke 45 menit", 1)]
    assert sug[0].changes == {"menit": 45}


def test_marked_in_use_hides_game(pool):
    res = recommend(pool, needs(cara="lebih", dipakai=[30549]))
    assert ids(res) == [822]


def test_reason_text_for_pandemic(pool):
    res = recommend(pool, needs(cara="lebih"))
    assert res.matches[0].reason == (
        "Muat untuk 4 pemain (2–4), usia minimum 8 tahun, estimasi 45 menit, dan memiliki mekanik "
        "kooperatif. Diutamakan karena kooperatif (+0,3)."
    )
    assert res.matches[1].reason == "Muat untuk 4 pemain (2–5), usia minimum 7 tahun, dan estimasi 30–45 menit."


# --- Syarat dan tiga keadaan ----------------------------------------------------------------

def test_age_below_minimum(pool):
    assert ids(recommend(pool, needs(usia=7))) == [822]


def test_player_bounds_inclusive(carcassonne):
    assert ids(recommend([carcassonne], needs(pemain=2))) == [822]
    assert ids(recommend([carcassonne], needs(pemain=5))) == [822]
    assert ids(recommend([carcassonne], needs(pemain=6))) == []


def test_unknown_max_duration_never_matches(pandemic):
    g = entry(pandemic, 1, minplaytime=0, maxplaytime=0)
    res = recommend([g], needs(menit=600))
    assert ids(res) == [] and res.maybe_count == 1


def test_unknown_min_age_never_matches(pandemic):
    g = entry(pandemic, 1, minage=0)
    for usia in (1, 10, 99):
        assert ids(recommend([g], needs(usia=usia))) == []


def test_only_min_players_known(pandemic):
    g = entry(pandemic, 1, minplayers=2, maxplayers=0)
    assert ids(recommend([g], needs(pemain=2))) == [1]
    r1, r3 = recommend([g], needs(pemain=1)), recommend([g], needs(pemain=3))
    assert (ids(r1), r1.maybe_count) == ([], 0)
    assert (ids(r3), r3.maybe_count) == ([], 1)


def test_only_max_players_known(pandemic):
    g = entry(pandemic, 1, minplayers=0, maxplayers=4)
    assert ids(recommend([g], needs(pemain=4))) == [1]
    assert recommend([g], needs(pemain=5)).maybe_count == 0
    assert recommend([g], needs(pemain=2)).maybe_count == 1


def test_single_bound_reason(pandemic):
    g = entry(pandemic, 1, minplayers=2, maxplayers=0)
    reason = recommend([g], needs(pemain=2)).matches[0].reason
    assert reason.startswith("Muat untuk 2 pemain (jumlah minimum; maksimum belum tersedia)")


def test_inverted_duration(pandemic):
    g = entry(pandemic, 1, minplaytime=45, maxplaytime=30)
    assert ids(recommend([g], needs(menit=30))) == []
    assert ids(recommend([g], needs(menit=45))) == [1]


def test_minimum_duration_only(pandemic):
    g = entry(pandemic, 1, minplaytime=20, maxplaytime=0)
    r600, r15 = recommend([g], needs(menit=600)), recommend([g], needs(menit=15))
    assert (ids(r600), r600.maybe_count) == ([], 1)
    assert (ids(r15), r15.maybe_count) == ([], 0)


def test_incomplete_data_note(pool, pandemic):
    g = entry(pandemic, 1, minage=0)
    res = recommend(pool + [g], needs(cara="lebih"))
    assert len(res.matches) == 2 and res.maybe_count == 1


def test_semi_cooperative_is_not_cooperative(pandemic):
    mech = tuple(m for m in pandemic.mechanics if m != "Cooperative Game") + ("Semi-Cooperative Game",)
    g = entry(pandemic, 1, mechanics=mech)
    assert ids(recommend([g], needs(cara="wajib"))) == []


def test_utility_bonus_is_a_preference_not_a_filter(pandemic, carcassonne):
    non_coop_79 = entry(carcassonne, 1, bayes=7.9)
    coop_75 = entry(pandemic, 2, bayes=7.5)
    coop_77 = entry(pandemic, 3, bayes=7.7)
    assert ids(recommend([coop_75, non_coop_79], needs(cara="lebih"))) == [1, 2]
    assert ids(recommend([non_coop_79, coop_77], needs(cara="lebih"))) == [3, 1]


def test_unknown_rating_sorts_last(pool, pandemic):
    g = entry(pandemic, 1, bayes=None)
    assert ids(recommend(pool + [g], needs()))[-1] == 1


def test_suasana_mapping(carcassonne):
    bluff = entry(carcassonne, 1, categories=carcassonne.categories + ("Bluffing",))
    assert ids(recommend([bluff, carcassonne], needs(suasana="tebak"))) == [1]


# --- Pelonggaran minimal dan kalimat penyebab -----------------------------------------------

def test_no_suggestion_when_players_limit(pool):
    n = needs(pemain=7)
    res = recommend(pool, n)
    assert relax(pool, n) == []
    code, text = empty_cause(res, [], n, "koleksi")
    assert code == "pembatas"
    assert "7 pemain" in text and "10 tahun" in text and "600 menit" in text
    assert "berapa pun" not in text


def test_two_constraint_combination(pool):
    n = needs(pemain=5, menit=30, cara="wajib")
    sug = relax(pool, n)
    assert [(s.text, s.count) for s in sug] == [("Ubah ke Lebih suka kooperatif dan naikkan waktu ke 45 menit", 1)]
    assert sug[0].changes == {"cara": "lebih", "menit": 45}
    assert empty_cause(recommend(pool, n), sug, n, "koleksi")[0] == "umum"


def test_three_constraint_combination(pool):
    sug = relax(pool, needs(pemain=5, menit=30, cara="wajib", suasana="tebak"))
    assert [(s.text, s.count) for s in sug] == [
        ("Ubah ke Lebih suka kooperatif, ubah suasana ke Bebas, dan naikkan waktu ke 45 menit", 1)
    ]


def test_minimality_skips_supersets(pool):
    sug = relax(pool, needs(pemain=4, menit=30, cara="wajib", suasana="tebak"))
    assert [(s.text, s.count) for s in sug] == [("Ubah suasana ke Bebas dan naikkan waktu ke 45 menit", 1)]


def test_exact_time_suggestion(pool, pandemic):
    short = entry(pandemic, 1, minplaytime=10, maxplaytime=10)
    sug = relax(pool + [short], needs(menit=5))
    assert [(s.text, s.count) for s in sug] == [("Naikkan waktu ke 10 menit", 1)]
    long_ = entry(pandemic, 2, minplaytime=360, maxplaytime=360)
    assert relax([long_], needs(menit=300))[0].changes == {"menit": 360}


def test_no_time_suggestion_beyond_600(pandemic):
    g = entry(pandemic, 1, minplaytime=700, maxplaytime=700)
    n = needs(menit=300)
    assert relax([g], n) == []
    assert empty_cause(recommend([g], n), [], n, "koleksi")[0] == "pembatas"


def test_all_candidates_in_use(pool):
    n = needs(cara="wajib", dipakai=[30549])
    res = recommend(pool, n)
    assert ids(res) == [] and [g.id for g in res.used] == [30549]
    sug = relax(pool, n)
    assert [(s.text, s.count) for s in sug] == [("Ubah ke Lebih suka kooperatif", 1)]
    code, text = empty_cause(res, sug, n, "koleksi")
    assert (code, text) == ("dipakai", "1 permainan cocok tetapi sedang dipakai.")


def test_suggestions_ordered_waktu_cara_suasana(pandemic, carcassonne):
    coop_party_60 = entry(pandemic, 1, categories=("Party Game",), minplaytime=60, maxplaytime=60)
    party_30 = entry(carcassonne, 2, categories=("Party Game",), minplaytime=30, maxplaytime=30)
    coop_30 = entry(pandemic, 3, minplaytime=30, maxplaytime=30)
    sug = relax([coop_party_60, party_30, coop_30], needs(menit=30, cara="wajib", suasana="party"))
    assert [(s.text, s.count) for s in sug] == [
        ("Naikkan waktu ke 60 menit", 1),
        ("Ubah ke Lebih suka kooperatif", 1),
        ("Ubah suasana ke Bebas", 1),
    ]


# --- Alternatif serupa dan kritik ------------------------------------------------------------

def test_no_alternative_when_similarity_zero(pool, pandemic):
    assert alternatives(pool, pandemic, needs(cara="lebih")) == []


def test_alternative_with_shared_labels(pool, pandemic):
    twin = entry(pandemic, 1, mechanics=("Cooperative Game", "Hand Management"), categories=())
    alts = alternatives(pool + [twin], pandemic, needs(cara="lebih"))
    assert [a.game.id for a in alts] == [1]
    assert alts[0].shared == ("Cooperative Game", "Hand Management")
    assert alternatives(pool + [twin], pandemic, needs(cara="lebih", dipakai=[1])) == []


def critique_pool(pandemic):
    a = entry(pandemic, 1, mechanics=("Cooperative Game", "Hand Management"), categories=(),
              minplaytime=30, maxplaytime=30)
    b = entry(pandemic, 2, mechanics=("Cooperative Game", "Hand Management"), categories=())
    return [pandemic, a, b]


def test_critique_shorter(pandemic):
    pool = critique_pool(pandemic)
    n = needs(cara="lebih")
    assert sorted(a.game.id for a in alternatives(pool, pandemic, n)) == [1, 2]
    alts = alternatives(pool, pandemic, n, kritik="singkat")
    assert [a.game.id for a in alts] == [1]
    assert alts[0].comparison == "30 menit (Pandemic 45 menit)"


def test_available_critiques(pandemic):
    pool = critique_pool(pandemic)
    keys = [k for k, _ in available_critiques(pool, pandemic, needs(cara="lebih"))]
    assert "singkat" in keys
    assert "koop" not in keys  # Pandemic sudah kooperatif
    keys_used = [k for k, _ in available_critiques(pool, pandemic, needs(cara="lebih", dipakai=[1]))]
    assert "singkat" not in keys_used


def test_unknown_critique_is_ignored(pandemic):
    pool = critique_pool(pandemic)
    n = needs(cara="lebih")
    assert alternatives(pool, pandemic, n, kritik="xyz") == alternatives(pool, pandemic, n)


# --- Penjelasan per game ---------------------------------------------------------------------

def test_explain_violation(pool, pandemic):
    ex = explain(pool, pandemic, needs(pemain=5, cara="lebih"), "koleksi kafe")
    assert ex.conclusion.startswith("Tidak muncul karena jumlah pemain")
    assert "2–4" in ex.conclusion and "5" in ex.conclusion


def test_explain_match_rank(pool, carcassonne):
    ex = explain(pool, carcassonne, needs(pemain=5, cara="lebih"), "koleksi kafe")
    assert ex.conclusion == "Cocok, peringkat ke-1 dari 1."


def test_explain_in_use(pool, carcassonne):
    ex = explain(pool, carcassonne, needs(pemain=5, cara="lebih", dipakai=[822]), "koleksi kafe")
    assert ex.conclusion == "Cocok, tetapi ditandai sedang dipakai."


def test_explain_unknown(pool, pandemic):
    g = entry(pandemic, 1, minage=0, minplayers=2, maxplayers=5)
    ex = explain(pool + [g], g, needs(pemain=5, cara="lebih"), "koleksi kafe")
    assert ex.conclusion == "Mungkin cocok, tetapi data usia belum tersedia."


def test_explain_not_in_collection(carcassonne, pandemic):
    ex = explain([carcassonne], pandemic, needs(pemain=5, cara="lebih"), "koleksi kafe")
    assert ex.conclusion == "Tidak ada di koleksi kafe."


def test_explain_rows_have_written_states(pool, pandemic):
    ex = explain(pool, pandemic, needs(pemain=5, cara="wajib"), "koleksi kafe")
    states = {r.syarat: r.status for r in ex.rows}
    assert states["Jumlah pemain"] == "Tidak terpenuhi"
    assert states["Usia pemain termuda"] == "Terpenuhi"
    assert states["Cara bermain"] == "Terpenuhi"
