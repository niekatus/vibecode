"""Nap du lieu Oracle's Elixir va Data Dragon, sau do ghep theo ten va patch."""
from __future__ import annotations

import logging
from pathlib import Path

import pandas as pd

from .cau_hinh import QuanLyCauHinh
from .lop_co_so import CauHinhError, KhongTimThayNguonError
from .nap_json import BoNapGhep, NapCsv, NapJson, NguonDuLieu

nhat_ky = logging.getLogger(__name__)


def nap_du_lieu(duong_dan: str | Path) -> pd.DataFrame:
    """Nap va ghep du lieu tran dau voi danh muc tuong theo patch.

    Tham so:
        duong_dan: thu muc goc du an hoac duong dan toi cau_hinh.yaml.

    Tra ve:
        Bang Oracle's Elixir duoc bo sung ten va nhan lop tuong Data Dragon.

    Ngoai le:
        CauHinhError: khi cau hinh thieu hoac khong hop le.
        KhongTimThayNguonError: khi khong tim thay mot trong hai nguon.
    """
    dau_vao = Path(duong_dan)
    goc = dau_vao.parent if dau_vao.is_file() else dau_vao
    quan_ly = QuanLyCauHinh(goc / "cau_hinh.yaml")
    nap = quan_ly.lay("nap")
    if not isinstance(nap, dict):
        raise CauHinhError("Thieu muc cau hinh 'nap'")
    for khoa in ("csv", "json", "ghep"):
        if khoa not in nap or not isinstance(nap[khoa], dict):
            raise CauHinhError(f"Thieu muc cau hinh nap.{khoa}")

    csv_cfg, json_cfg, ghep_cfg = nap["csv"], nap["json"], nap["ghep"]
    tep_tran = goc / csv_cfg.get("thu_muc", "")
    tep_tuong = goc / json_cfg.get("thu_muc", "")
    if not tep_tran.exists():
        raise KhongTimThayNguonError(f"Khong tim thay du lieu tran dau: {tep_tran}")
    if not tep_tuong.exists():
        raise KhongTimThayNguonError(f"Khong tim thay du lieu Data Dragon: {tep_tuong}")

    cot_bat_buoc = csv_cfg.get("cot_bat_buoc", ["gameid", "year", "date", "patch",
        "position", "champion", "league", "result"])
    nguon_tran = NapCsv(tep_tran, cot_bat_buoc, csv_cfg.get("cot_chuoi", ["patch"]))
    nguon_tuong = NapJson(tep_tuong)
    ket_qua = BoNapGhep(
        nguon_tran, nguon_tuong,
        ghep_cfg.get("cot_patch", "patch"),
        ghep_cfg.get("cot_ten", "champion"),
    ).ghep()
    nhat_ky.info("nap hoan tat: %d dong, %d cot", len(ket_qua), len(ket_qua.columns))
    return ket_qua


__all__ = ["NguonDuLieu", "NapCsv", "NapJson", "BoNapGhep", "nap_du_lieu"]
