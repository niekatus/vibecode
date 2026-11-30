"""Kiem thu nap CSV, Data Dragon va phep ghep theo champion + patch."""
from __future__ import annotations

import json

import pandas as pd
import pytest

from ten_goi.lop_co_so import (BangRongError, KhongTimThayNguonError,
                              ThieuCotError)
from ten_goi.nap import nap_du_lieu
from ten_goi.nap_json import NapJson


def test_nap_du_lieu_ghep_hai_nguon(du_lieu_nap):
    bang = nap_du_lieu(du_lieu_nap)
    assert len(bang) == 2
    assert bang.loc[0, "tag_1"] == "Fighter"
    assert bang.loc[0, "champion_id"] == "Aatrox"
    assert bang["phien_ban"].notna().sum() == 1


def test_nap_du_lieu_thieu_nguon_phat_loi(du_lieu_nap):
    (du_lieu_nap / "data" / "raw" / "matches.csv").unlink()
    with pytest.raises(KhongTimThayNguonError):
        nap_du_lieu(du_lieu_nap)


def test_nap_json_doc_va_lam_phang(du_lieu_nap):
    bang = NapJson(du_lieu_nap / "data" / "external" / "champion").doc()
    aatrox = bang.loc[bang["champion"].eq("Aatrox")].iloc[0]
    assert len(bang) == 2
    assert aatrox["tag_2"] == "Tank"
    assert aatrox["info_attack"] == 8


def test_nap_json_thieu_khoa_data_phat_loi(du_lieu_nap):
    tep = du_lieu_nap / "data" / "external" / "champion" / "16.1.1.json"
    tep.write_text(json.dumps({"version": "16.1.1"}), encoding="utf-8")
    with pytest.raises(ThieuCotError):
        NapJson(tep.parent).doc()


def test_nap_json_thu_muc_rong_phat_loi(tmp_path):
    with pytest.raises(KhongTimThayNguonError):
        NapJson(tmp_path).doc()
