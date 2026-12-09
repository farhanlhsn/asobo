"""Katalog BoardGameGeek (TidyTuesday, 25 Januari 2022): pembacaan, penggabungan, dan normalisasi.

Nilai 0 berarti belum diketahui dan tidak diimputasi. Satu-satunya normalisasi nilai adalah durasi
terbalik (maxplaytime < minplaytime): durasi maksimum efektif memakai nilai terbesar.
"""
from __future__ import annotations

import ast
import html
import math
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Optional, Tuple

import pandas as pd

BGG = "https://boardgamegeek.com"


class DataMissingError(Exception):
    pass


@dataclass(frozen=True)
class Game:
    id: int
    title: str
    description: str
    year: int
    minplayers: int
    maxplayers: int
    minplaytime: int
    maxplaytime: int
    minage: int
    categories: Tuple[str, ...]
    mechanics: Tuple[str, ...]
    designers: Tuple[str, ...]
    publishers: Tuple[str, ...]
    average: Optional[float]
    bayes: Optional[float]
    users_rated: Optional[int]
    thumbnail: str
    url: str

    @property
    def labels(self) -> frozenset:
        return frozenset(self.mechanics) | frozenset(self.categories)

    @property
    def dur_max(self) -> int:
        """Durasi maksimum efektif. 0 jika maxplaytime tidak diketahui."""
        if self.maxplaytime > 0:
            return max(self.minplaytime, self.maxplaytime)
        return 0

    @property
    def duration_inverted(self) -> bool:
        return 0 < self.maxplaytime < self.minplaytime

    @property
    def dur_min(self) -> int:
        """Durasi minimum yang dipercaya. 0 jika tidak diketahui atau tercatat terbalik."""
        return 0 if self.duration_inverted else self.minplaytime

    @property
    def players_text(self) -> str:
        mn, mx = self.minplayers, self.maxplayers
        if mn > 0 and mx > 0:
            return f"{mn} pemain" if mn == mx else f"{mn}–{mx} pemain"
        if mn > 0:
            return f"minimal {mn} pemain (maksimum belum tersedia)"
        if mx > 0:
            return f"maksimal {mx} pemain (minimum belum tersedia)"
        return "Belum tersedia"

    @property
    def duration_text(self) -> str:
        if self.dur_max > 0:
            if 0 < self.dur_min < self.dur_max:
                return f"{self.dur_min}–{self.dur_max} menit"
            return f"{self.dur_max} menit"
        if self.minplaytime > 0:
            return f"minimal {self.minplaytime} menit (maksimum belum tersedia)"
        return "Belum tersedia"

    @property
    def age_text(self) -> str:
        return f"{self.minage}+ tahun" if self.minage > 0 else "Belum tersedia"

    @property
    def year_text(self) -> str:
        if self.year > 0:
            return str(self.year)
        if self.year < 0:
            return f"{-self.year} SM"
        return "Belum tersedia"


Catalog = Dict[int, Game]


def unescape_description(text: str) -> str:
    """html.unescape sampai stabil, maksimal dua kali (3 deskripsi di-escape ganda)."""
    for _ in range(2):
        new = html.unescape(text)
        if new == text:
            break
        text = new
    return text


def _missing(value) -> bool:
    return value is None or (isinstance(value, float) and math.isnan(value))


def _int(value) -> int:
    if _missing(value):
        return 0
    try:
        return int(float(value))
    except (TypeError, ValueError):
        return 0


def _float(value) -> Optional[float]:
    if _missing(value):
        return None
    try:
        v = float(value)
    except (TypeError, ValueError):
        return None
    return None if math.isnan(v) or v == 0 else v


def _text(value) -> str:
    return "" if _missing(value) else str(value)


def _list(value) -> Tuple[str, ...]:
    if _missing(value):
        return ()
    s = str(value).strip()
    if s in ("", "NA"):
        return ()
    return tuple(str(x) for x in ast.literal_eval(s))


def _check_unique(df: pd.DataFrame, name: str) -> None:
    dup = df["id"][df["id"].duplicated()]
    if len(dup):
        raise ValueError(f"ID duplikat di {name}: {sorted(set(int(i) for i in dup))[:10]}")


def build_catalog(details: pd.DataFrame, ratings: pd.DataFrame) -> Catalog:
    _check_unique(details, "details.csv")
    _check_unique(ratings, "ratings.csv")
    cols = ["id", "average", "bayes_average", "users_rated", "thumbnail", "url"]
    merged = details.merge(ratings[cols], on="id", how="left", validate="one_to_one")
    games: Catalog = {}
    for row in merged.to_dict("records"):
        gid = int(row["id"])
        users = _int(row["users_rated"])
        url = _text(row["url"])
        games[gid] = Game(
            id=gid,
            title=_text(row["primary"]),
            description=unescape_description(_text(row["description"])),
            year=_int(row["yearpublished"]),
            minplayers=_int(row["minplayers"]),
            maxplayers=_int(row["maxplayers"]),
            minplaytime=_int(row["minplaytime"]),
            maxplaytime=_int(row["maxplaytime"]),
            minage=_int(row["minage"]),
            categories=_list(row["boardgamecategory"]),
            mechanics=_list(row["boardgamemechanic"]),
            designers=_list(row["boardgamedesigner"]),
            publishers=_list(row["boardgamepublisher"]),
            average=_float(row["average"]),
            bayes=_float(row["bayes_average"]),
            users_rated=users or None,
            thumbnail=_text(row["thumbnail"]),
            url=BGG + url if url.startswith("/") else url,
        )
    return games


def load_catalog(data_dir) -> Catalog:
    data_dir = Path(data_dir)
    paths = [data_dir / "details.csv", data_dir / "ratings.csv"]
    missing = [p.name for p in paths if not p.exists()]
    if missing:
        raise DataMissingError(
            f"File data belum ada di {data_dir}: {', '.join(missing)}. "
            "Jalankan: python scripts/download_data.py"
        )
    return build_catalog(pd.read_csv(paths[0]), pd.read_csv(paths[1]))
