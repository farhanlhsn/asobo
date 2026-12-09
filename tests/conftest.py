from dataclasses import replace
from pathlib import Path

import pandas as pd
import pytest

from catalog import build_catalog

FIXTURES = Path(__file__).parent / "fixtures"


def fixture_frames():
    details = pd.read_csv(FIXTURES / "details.csv")
    ratings = pd.read_csv(FIXTURES / "ratings.csv")
    return details, ratings


@pytest.fixture
def catalog():
    return build_catalog(*fixture_frames())


@pytest.fixture
def pandemic(catalog):
    return catalog[30549]


@pytest.fixture
def carcassonne(catalog):
    return catalog[822]


def entry(base, new_id, **changes):
    """Salinan game asli dengan ID baru dan atribut yang diubah (entri buatan untuk tes)."""
    return replace(base, id=new_id, title=changes.pop("title", f"Entri {new_id}"), **changes)
