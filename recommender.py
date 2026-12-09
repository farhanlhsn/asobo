"""Mesin rekomendasi: syarat, skor utilitas, alasan, pelonggaran minimal, alternatif, kritik, penjelasan.

`pool` selalu berupa daftar game yang boleh direkomendasikan (koleksi kafe, atau seluruh katalog).
"""
from __future__ import annotations

import itertools
from dataclasses import dataclass, field, replace
from typing import Dict, List, Optional, Sequence, Tuple

import knowledge as K

TERPENUHI = "Terpenuhi"
TIDAK = "Tidak terpenuhi"
TIDAK_TAHU = "Belum diketahui"


@dataclass(frozen=True)
class Needs:
    pemain: int
    usia: int
    menit: int
    cara: str = "bebas"
    suasana: str = "bebas"
    dipakai: Tuple[int, ...] = ()

    def with_(self, **changes) -> "Needs":
        return replace(self, **changes)


# --- Format angka dan kalimat ---------------------------------------------------------------

def angka(x, desimal=0) -> str:
    """Format angka Indonesia: titik ribuan, koma desimal."""
    s = f"{x:,.{desimal}f}"
    return s.replace(",", "\x00").replace(".", ",").replace("\x00", ".")


def gabung(items: Sequence[str], kata="dan") -> str:
    items = list(items)
    if len(items) <= 1:
        return "".join(items)
    if len(items) == 2:
        return f"{items[0]} {kata} {items[1]}"
    return ", ".join(items[:-1]) + f", {kata} {items[-1]}"


def kapital(s: str) -> str:
    return s[:1].upper() + s[1:]


# --- Syarat dan tiga keadaan ----------------------------------------------------------------

def is_coop(game) -> bool:
    return K.LABEL_KOOPERATIF in game.mechanics


def players_state(game, n: int) -> str:
    mn, mx = game.minplayers, game.maxplayers
    if mn > 0 and mx > 0:
        return TERPENUHI if mn <= n <= mx else TIDAK
    if mn > 0:
        return TIDAK if n < mn else (TERPENUHI if n == mn else TIDAK_TAHU)
    if mx > 0:
        return TIDAK if n > mx else (TERPENUHI if n == mx else TIDAK_TAHU)
    return TIDAK_TAHU


def age_state(game, usia: int) -> str:
    if game.minage <= 0:
        return TIDAK_TAHU
    return TERPENUHI if game.minage <= usia else TIDAK


def duration_state(game, menit: int) -> str:
    if game.dur_max > 0:
        return TERPENUHI if game.dur_max <= menit else TIDAK
    if game.minplaytime > menit:
        return TIDAK
    return TIDAK_TAHU


def suasana_match(game, suasana: str) -> frozenset:
    return K.SUASANA[suasana]["kategori"] & game.labels


def status(game, needs: Needs) -> Optional[bool]:
    """True = cocok, False = gugur, None = tidak melanggar tetapi ada data yang belum diketahui.

    Tidak memperhitungkan koleksi dan `dipakai`; keduanya ditangani oleh pemanggil.
    """
    if needs.cara == "wajib" and not is_coop(game):
        return False
    if K.SUASANA[needs.suasana]["kategori"] and not suasana_match(game, needs.suasana):
        return False
    states = (players_state(game, needs.pemain), age_state(game, needs.usia), duration_state(game, needs.menit))
    if TIDAK in states:
        return False
    return None if TIDAK_TAHU in states else True


# --- Rekomendasi ----------------------------------------------------------------------------

def score(game, needs: Needs) -> Optional[float]:
    if game.bayes is None:
        return None
    bonus = K.BONUS_KOOPERATIF if needs.cara == "lebih" and is_coop(game) else 0.0
    return game.bayes + bonus


def rank_key(game, needs: Needs):
    s = score(game, needs)
    return (s is None, -(s or 0.0), -(game.bayes or 0.0), game.title, game.id)


def reason(game, needs: Needs) -> str:
    n, mn, mx = needs.pemain, game.minplayers, game.maxplayers
    if mn > 0 and mx > 0:
        rentang = f"{mn}–{mx}" if mn != mx else f"tepat {mn}"
        parts = [f"Muat untuk {n} pemain ({rentang})"]
    elif mn > 0:
        parts = [f"Muat untuk {n} pemain (jumlah minimum; maksimum belum tersedia)"]
    else:
        parts = [f"Muat untuk {n} pemain (jumlah maksimum; minimum belum tersedia)"]
    parts.append(f"usia minimum {game.minage} tahun")
    parts.append(f"estimasi {game.duration_text}")
    if needs.cara in ("wajib", "lebih") and is_coop(game):
        parts.append("memiliki mekanik kooperatif")
    cocok = sorted(suasana_match(game, needs.suasana))
    if cocok:
        parts.append(f"berkategori {gabung(cocok)}")
    text = gabung(parts) + "."
    if needs.cara == "lebih" and is_coop(game):
        text += f" Diutamakan karena kooperatif (+{angka(K.BONUS_KOOPERATIF, 1)})."
    return text


@dataclass
class Match:
    game: object
    score: Optional[float]
    reason: str


@dataclass
class Result:
    matches: List[Match]
    maybe_count: int
    used: List[object] = field(default_factory=list)


def candidates(pool, needs: Needs) -> list:
    dipakai = set(needs.dipakai)
    return sorted((g for g in pool if g.id not in dipakai and status(g, needs) is True),
                  key=lambda g: rank_key(g, needs))


def recommend(pool, needs: Needs) -> Result:
    dipakai = set(needs.dipakai)
    matches, used, maybe = [], [], 0
    for g in pool:
        st = status(g, needs)
        if g.id in dipakai:
            if st is True:
                used.append(g)
            continue
        if st is True:
            matches.append(g)
        elif st is None:
            maybe += 1
    matches.sort(key=lambda g: rank_key(g, needs))
    used.sort(key=lambda g: rank_key(g, needs))
    return Result(
        matches=[Match(g, score(g, needs), reason(g, needs)) for g in matches],
        maybe_count=maybe,
        used=used,
    )


# --- Pelonggaran minimal --------------------------------------------------------------------

@dataclass
class Suggestion:
    changes: Dict[str, object]
    count: int
    text: str


def _min_time(pool, needs: Needs) -> Optional[int]:
    """Durasi terkecil yang cukup untuk minimal satu game yang memenuhi semua syarat lain."""
    dipakai = set(needs.dipakai)
    loose = needs.with_(menit=K.BATAS_MENIT)
    ds = [g.dur_max for g in pool
          if g.id not in dipakai and needs.menit < g.dur_max <= K.BATAS_MENIT and status(g, loose) is True]
    return min(ds) if ds else None


def _suggestion_text(changes: Dict[str, object]) -> str:
    parts = []
    if "cara" in changes:
        parts.append(f"ubah ke {K.CARA[changes['cara']]}")
    if "suasana" in changes:
        parts.append(f"ubah suasana ke {K.SUASANA[changes['suasana']]['label']}")
    if "menit" in changes:
        parts.append(f"naikkan waktu ke {changes['menit']} menit")
    return kapital(gabung(parts))


def _flexible(needs: Needs) -> List[str]:
    out = []
    if needs.menit < K.BATAS_MENIT:
        out.append("menit")
    if needs.cara == "wajib":
        out.append("cara")
    if needs.suasana != "bebas":
        out.append("suasana")
    return out


def relax(pool, needs: Needs) -> List[Suggestion]:
    """Semua pelonggaran minimal (kombinasi terkecil syarat fleksibel yang memberi hasil)."""
    pool = list(pool)
    flex = _flexible(needs)
    found: List[Tuple[Tuple[str, ...], Suggestion]] = []
    for size in range(1, len(flex) + 1):
        for subset in itertools.combinations(flex, size):
            if any(set(s) <= set(subset) for s, _ in found):
                continue
            changes: Dict[str, object] = {}
            trial = needs
            if "cara" in subset:
                changes["cara"] = "lebih"
            if "suasana" in subset:
                changes["suasana"] = "bebas"
            trial = needs.with_(**changes)
            if "menit" in subset:
                t = _min_time(pool, trial)
                if t is None:
                    continue
                changes["menit"] = t
                trial = trial.with_(menit=t)
            count = len(candidates(pool, trial))
            if count:
                ordered = {k: changes[k] for k in K.SYARAT_FLEKSIBEL if k in changes}
                found.append((subset, Suggestion(ordered, count, _suggestion_text(ordered))))
    return [s for _, s in found]


def empty_cause(result: Result, suggestions: List[Suggestion], needs: Needs, scope: str) -> Tuple[str, str]:
    """Kalimat penyebab hasil kosong. Hanya menyebut hal yang sudah diuji."""
    if result.used:
        return "dipakai", f"{len(result.used)} permainan cocok tetapi sedang dipakai."
    if not suggestions:
        return "pembatas", (
            f"Belum ditemukan permainan di {scope} yang tersedia dan terkonfirmasi cocok untuk "
            f"{needs.pemain} pemain dengan usia termuda {needs.usia} tahun dalam batas {K.BATAS_MENIT} menit, "
            "termasuk setelah cara bermain dan suasana dilonggarkan."
        )
    return "umum", "Belum ada permainan yang cocok dengan semua syarat."


# --- Alternatif serupa dan kritik -----------------------------------------------------------

def jaccard(a: frozenset, b: frozenset) -> float:
    union = a | b
    return len(a & b) / len(union) if union else 0.0


@dataclass
class Alternative:
    game: object
    similarity: float
    shared: Tuple[str, ...]
    comparison: Optional[str] = None


def _critique_ok(kritik: str, ref, g) -> bool:
    spec = K.KRITIK[kritik]
    if spec["atribut"] is None:
        return is_coop(g) and not is_coop(ref)
    a_ref, a_g = getattr(ref, spec["atribut"]), getattr(g, spec["atribut"])
    if a_ref <= 0 or a_g <= 0:
        return False
    return a_g < a_ref if spec["arah"] == "lebih kecil" else a_g > a_ref


def _comparison(kritik: str, ref, g) -> str:
    if kritik == "singkat":
        return f"{g.duration_text} ({ref.title} {ref.duration_text})"
    if kritik == "pemain":
        return f"sampai {g.maxplayers} pemain ({ref.title} sampai {ref.maxplayers})"
    if kritik == "usia":
        return f"usia {g.minage}+ ({ref.title} {ref.minage}+)"
    return "memiliki mekanik kooperatif"


def alternatives(pool, ref, needs: Needs, kritik: Optional[str] = None) -> List[Alternative]:
    if kritik not in K.KRITIK:
        kritik = None
    out = []
    for g in candidates(pool, needs):
        if g.id == ref.id:
            continue
        sim = jaccard(ref.labels, g.labels)
        if sim <= 0 or (kritik and not _critique_ok(kritik, ref, g)):
            continue
        shared = tuple(sorted(ref.labels & g.labels))[:K.JUMLAH_LABEL_ALASAN]
        out.append(Alternative(g, sim, shared, _comparison(kritik, ref, g) if kritik else None))
    out.sort(key=lambda a: (-a.similarity, -(a.game.bayes or 0.0), a.game.title, a.game.id))
    return out[:K.JUMLAH_ALTERNATIF]


def available_critiques(pool, ref, needs: Needs) -> List[Tuple[str, str]]:
    pool = list(pool)
    return [(k, spec["label"]) for k, spec in K.KRITIK.items() if alternatives(pool, ref, needs, kritik=k)]


# --- Penjelasan per game --------------------------------------------------------------------

@dataclass
class Row:
    syarat: str
    nilai_game: str
    nilai_cari: str
    status: str


@dataclass
class Explanation:
    rows: List[Row]
    conclusion: str


def _players_range(game) -> str:
    return game.players_text.replace(" pemain", "")


def explain(pool, game, needs: Needs, scope: str, in_scope: Optional[bool] = None) -> Explanation:
    pool = list(pool)
    if in_scope is None:
        in_scope = any(g.id == game.id for g in pool)
    rows: List[Row] = []
    violations, unknown = [], []
    if scope != "katalog":
        rows.append(Row("Koleksi kafe", "Ada" if in_scope else "Tidak ada", "Harus ada",
                        TERPENUHI if in_scope else TIDAK))

    ps = players_state(game, needs.pemain)
    rows.append(Row("Jumlah pemain", game.players_text, f"{needs.pemain} pemain", ps))
    if ps == TIDAK:
        violations.append(f"jumlah pemain {_players_range(game)}, sedangkan kalian {needs.pemain} orang")
    elif ps == TIDAK_TAHU:
        unknown.append("jumlah pemain")

    st = age_state(game, needs.usia)
    rows.append(Row("Usia pemain termuda", game.age_text, f"{needs.usia} tahun", st))
    if st == TIDAK:
        violations.append(f"usia minimum {game.minage} tahun, sedangkan pemain termuda {needs.usia} tahun")
    elif st == TIDAK_TAHU:
        unknown.append("usia")

    ds = duration_state(game, needs.menit)
    rows.append(Row("Waktu", game.duration_text, f"{needs.menit} menit", ds))
    if ds == TIDAK:
        dur = game.duration_text if game.dur_max > 0 else f"minimal {game.minplaytime} menit"
        violations.append(f"durasi {dur} melebihi waktu kalian {needs.menit} menit")
    elif ds == TIDAK_TAHU:
        unknown.append("durasi")

    coop = is_coop(game)
    if needs.cara == "wajib":
        rows.append(Row("Cara bermain", "Kooperatif" if coop else "Tidak kooperatif", K.CARA["wajib"],
                        TERPENUHI if coop else TIDAK))
        if not coop:
            violations.append("tidak memiliki mekanik kooperatif")
    elif needs.cara == "lebih":
        rows.append(Row("Cara bermain", "Kooperatif" if coop else "Tidak kooperatif", K.CARA["lebih"],
                        f"Bonus +{angka(K.BONUS_KOOPERATIF, 1)}" if coop else "Tanpa bonus"))

    if needs.suasana != "bebas":
        spec = K.SUASANA[needs.suasana]
        cocok = sorted(suasana_match(game, needs.suasana))
        rows.append(Row("Suasana", gabung(cocok) if cocok else "Tidak ada label yang cocok", spec["label"],
                        TERPENUHI if cocok else TIDAK))
        if not cocok:
            violations.append(f"tidak berkategori {gabung(sorted(spec['kategori']), 'atau')}")

    used = game.id in set(needs.dipakai)
    if used:
        rows.append(Row("Sedang dipakai", "Ditandai sedang dipakai", "Tidak sedang dipakai", TIDAK))

    if not in_scope:
        conclusion = f"Tidak ada di {scope}."
    elif violations:
        conclusion = f"Tidak muncul karena {gabung(violations)}."
    elif unknown:
        conclusion = f"Mungkin cocok, tetapi data {gabung(unknown)} belum tersedia."
    elif used:
        conclusion = "Cocok, tetapi ditandai sedang dipakai."
    else:
        ranked = candidates(pool, needs)
        pos = next(i for i, g in enumerate(ranked, 1) if g.id == game.id)
        conclusion = f"Cocok, peringkat ke-{pos} dari {len(ranked)}."
    return Explanation(rows, conclusion)
