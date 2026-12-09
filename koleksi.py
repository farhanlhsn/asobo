"""Koleksi kafe dari ekspor koleksi BoardGameGeek (CSV).

Kolom yang dipakai: objectid, own, itemtype, comment (label rak buatan kafe).
"""
from __future__ import annotations

import collections
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Iterable, Optional, Tuple

import pandas as pd

BAWAAN = Path(__file__).resolve().parent / "koleksi" / "boardinthecity_collection_2026-12-06.csv"


@dataclass(frozen=True)
class Koleksi:
    ids: frozenset
    copies: Dict[int, int] = field(default_factory=dict)
    missing: Tuple[int, ...] = ()
    shelf: Dict[int, str] = field(default_factory=dict)
    source: Optional[str] = None

    @property
    def total_titles(self) -> int:
        return len(self.copies)

    @classmethod
    def from_ids(cls, ids: Iterable[int]) -> "Koleksi":
        ids = frozenset(int(i) for i in ids)
        return cls(ids=ids, copies={i: 1 for i in ids})


def load_koleksi(path, catalog) -> Koleksi:
    path = Path(path)
    df = pd.read_csv(path, dtype=str, keep_default_na=False, encoding="utf-8-sig")
    owned = df[(df["own"].str.strip() == "1") & (df["itemtype"].str.strip() == "standalone")]
    copies = collections.Counter(int(i) for i in owned["objectid"])
    shelf = {}
    for oid, comment in zip(owned["objectid"], owned["comment"]):
        label = comment.strip()
        if label:
            shelf.setdefault(int(oid), label)
    in_catalog = frozenset(i for i in copies if i in catalog)
    return Koleksi(
        ids=in_catalog,
        copies=dict(copies),
        missing=tuple(sorted(i for i in copies if i not in catalog)),
        shelf={i: s for i, s in shelf.items() if i in in_catalog},
        source=path.name,
    )
