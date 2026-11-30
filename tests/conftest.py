"""Cau hinh pytest va du lieu dung chung cho cac ca kiem thu."""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))


@pytest.fixture
def bang_mau() -> pd.DataFrame:
    """Bang da ghep gia lap: hai tran, hai nguoi choi va hai dong doi."""
    return pd.DataFrame([
        {"gameid": "G1", "year": 2026, "date": "2026-02-01", "patch": "16.1.1",
         "position": "top", "league": "LCK", "champion": "Aatrox", "result": 1,
         "tag_1": "Fighter", "tag_2": "Tank", "participantid": 1,
         "ban1": None, "ban2": None, "ban3": None, "ban4": None, "ban5": None},
        {"gameid": "G1", "year": 2026, "date": "2026-02-01", "patch": "16.1.1",
         "position": "team", "league": "LCK", "champion": None, "result": 1,
         "tag_1": None, "tag_2": None, "participantid": 100,
         "ban1": "Ahri", "ban2": None, "ban3": None, "ban4": None, "ban5": None},
        {"gameid": "G2", "year": 2026, "date": "2026-02-02", "patch": "16.1.1",
         "position": "top", "league": "LEC", "champion": "Ahri", "result": 0,
         "tag_1": "Mage", "tag_2": "Support", "participantid": 2,
         "ban1": None, "ban2": None, "ban3": None, "ban4": None, "ban5": None},
        {"gameid": "G2", "year": 2026, "date": "2026-02-02", "patch": "16.1.1",
         "position": "team", "league": "LEC", "champion": None, "result": 0,
         "tag_1": None, "tag_2": None, "participantid": 200,
         "ban1": "Aatrox", "ban2": None, "ban3": None, "ban4": None, "ban5": None},
    ])


@pytest.fixture
def du_lieu_nap(tmp_path: Path) -> Path:
    """Sao chep bo du lieu mau nho vao thu muc tam de kiem thu doc/ghi."""
    import shutil

    mau = Path(__file__).parent / "du_lieu_mau" / "project_mau"
    root = tmp_path / "project_mau"
    shutil.copytree(mau, root)
    return root
