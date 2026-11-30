"""Kiem thu lam sach, tinh bat bien va cac truong hop du lieu loi."""
from __future__ import annotations

import pandas as pd
import pytest

from ten_goi import lam_sach, thong_ke_lam_sach
from ten_goi.lop_co_so import BangRongError, CotToanThieuError, ThieuCotError


def _bang_co_ban():
    return pd.DataFrame([
        {"gameid": "G1", "year": "2026", "date": "2026-01-01", "patch": " 16.1.1 ",
         "position": " TOP ", "league": " lck ", "result": "1", "champion": "Aatrox"},
        {"gameid": "G1", "year": "2026", "date": "2026-01-01", "patch": " 16.1.1 ",
         "position": " TOP ", "league": " lck ", "result": "1", "champion": "Aatrox"},
        {"gameid": "G2", "year": "bad-year", "date": "not-a-date", "patch": "16.1.1",
         "position": "jng", "league": "lck", "result": "x", "champion": None},
    ])


def test_lam_sach_loc_nam_chuan_hoa_va_khong_sua_dau_vao():
    df = _bang_co_ban()
    ban_dau = df.copy(deep=True)
    sach = lam_sach(df)
    pd.testing.assert_frame_equal(df, ban_dau)
    assert len(sach) == 1
    assert sach.iloc[0]["position"] == "top"
    assert sach.iloc[0]["league"] == "LCK"
    assert str(sach.iloc[0]["date"].date()) == "2026-01-01"


def test_lam_sach_bang_rong_phat_loi():
    with pytest.raises(BangRongError):
        lam_sach(pd.DataFrame())


def test_lam_sach_thieu_cot_bat_buoc_phat_loi():
    df = _bang_co_ban().drop(columns=["gameid"])
    with pytest.raises(ThieuCotError):
        lam_sach(df)


def test_lam_sach_cot_bat_buoc_toan_thieu_phat_loi():
    df = _bang_co_ban()
    df["gameid"] = pd.NA
    with pytest.raises(CotToanThieuError):
        lam_sach(df)


def test_thong_ke_lam_sach_bat_bien_so_lieu_tinh_tay():
    truoc = _bang_co_ban()
    sau = truoc.iloc[[0]].copy()
    ket_qua = thong_ke_lam_sach(truoc, sau)
    assert ket_qua == {
        "gia_tri_thieu": 1,
        "ban_ghi_trung": 1,
        "kieu_sai": 3,
        "danh_muc_chuan_hoa": 6,
    }
    assert set(ket_qua) == {
        "gia_tri_thieu", "ban_ghi_trung", "kieu_sai", "danh_muc_chuan_hoa"
    }
    assert all(type(v) is int for v in ket_qua.values())


def test_thong_ke_lam_sach_khac_schema_phat_loi():
    with pytest.raises(ThieuCotError):
        thong_ke_lam_sach(pd.DataFrame({"a": [1]}), pd.DataFrame({"b": [1]}))
