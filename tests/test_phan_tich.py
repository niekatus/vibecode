"""Kiem thu tong hop va tra loi cau hoi phan tich."""
from __future__ import annotations

import pandas as pd
import pytest

from ten_goi import tong_hop, tra_loi_cau_hoi
from ten_goi.lop_co_so import BangRongError, ThieuCotError


def test_tong_hop_nhom_va_thong_ke_so(bang_mau):
    ket_qua = tong_hop(bang_mau, ["league"])
    assert set(ket_qua["league"]) == {"LCK", "LEC"}
    assert ket_qua["so_dong"].sum() == len(bang_mau)
    assert "year_mean" in ket_qua.columns


def test_tong_hop_thieu_cot_nhom_phat_loi(bang_mau):
    with pytest.raises(ThieuCotError):
        tong_hop(bang_mau, ["khong_co"])


def test_tong_hop_bang_rong_phat_loi():
    with pytest.raises(BangRongError):
        tong_hop(pd.DataFrame(), ["league"])


def test_tra_loi_cau_hoi_tao_du_bang_ket_qua(bang_mau):
    ket_qua = tra_loi_cau_hoi(bang_mau)
    assert ket_qua["tong_so_tran"] == 2
    assert ket_qua["ty_trong_pick_theo_lop"]
    assert ket_qua["ty_trong_ban_theo_lop"]
    assert ket_qua["win_rate_theo_vi_tri_va_lop"]
    assert ket_qua["giai_lech_nhat"]["league"] in {"LCK", "LEC"}


def test_tra_loi_cau_hoi_bang_rong_phat_loi():
    with pytest.raises(BangRongError):
        tra_loi_cau_hoi(pd.DataFrame())


def test_tra_loi_cau_hoi_thieu_cot_phan_tich_phat_loi(bang_mau):
    with pytest.raises(ThieuCotError):
        tra_loi_cau_hoi(bang_mau.drop(columns=["tag_1"]))
