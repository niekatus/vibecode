"""Kiem thu xuat bieu do PNG, khong mo cua so giao dien."""
from __future__ import annotations

import pytest

from ten_goi import ve_bieu_do
from ten_goi.lop_co_so import BangRongError


def test_ve_bieu_do_tao_tap_tin_png(bang_mau, tmp_path):
    cac_tep = ve_bieu_do(bang_mau, tmp_path / "hinh")
    assert len(cac_tep) >= 3
    assert all(tep.is_file() and tep.suffix == ".png" for tep in cac_tep)
    assert all(tep.stat().st_size > 0 for tep in cac_tep)


def test_ve_bieu_do_bang_rong_phat_loi(tmp_path):
    import pandas as pd
    with pytest.raises(BangRongError):
        ve_bieu_do(pd.DataFrame(), tmp_path)
