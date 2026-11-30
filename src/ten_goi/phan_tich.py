"""Tong hop va tra loi cac cau hoi ve pick, ban, win rate va giai dau."""
from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from .lop_co_so import BangRongError, ThieuCotError

NHAN_LOP = ["tag_1", "tag_2"]
COT_TRAN = ["gameid", "year", "position", "league", "champion", "result"]
COT_BAN = ["gameid", "patch", "position", "league"]


class PhanTichThiDau:
    """Tao bang su kien pick/ban va tinh cac chi so theo lop tuong."""

    def __init__(self, df: pd.DataFrame) -> None:
        """Khoi tao bo phan tich tu bang da lam sach va ghep Data Dragon."""
        if df.empty:
            raise BangRongError("phan_tich: bang du lieu rong")
        thieu = [c for c in COT_TRAN + NHAN_LOP if c not in df.columns]
        if thieu:
            raise ThieuCotError(f"phan_tich: thieu cot {thieu}")
        self.df = df.copy()
        self.nguoi_choi = self.df.loc[
            self.df["position"].astype("string").str.lower().ne("team")
            & self.df["champion"].notna()
        ].copy()
        self.nguoi_choi["result"] = pd.to_numeric(self.nguoi_choi["result"], errors="coerce")
        self._nhan = self._tao_bang_nhan()

    def __len__(self) -> int:
        """Tra ve so tran duy nhat co trong bang phan tich."""
        return int(self.nguoi_choi["gameid"].nunique())

    def __repr__(self) -> str:
        """Bieu dien ngan gon bo phan tich va so tran dang xu ly."""
        return f"PhanTichThiDau(so_tran={len(self)})"

    def _tao_bang_nhan(self) -> pd.DataFrame:
        """Lay mot cap nhan lop duy nhat cho moi ten tuong va patch."""
        cot = ["champion", "patch", *NHAN_LOP]
        bang = self.nguoi_choi[cot].dropna(subset=["champion"]).drop_duplicates()
        return bang.drop_duplicates(["champion", "patch"])

    @staticmethod
    def _bung_nhan(bang: pd.DataFrame) -> pd.DataFrame:
        """Chuyen hai cot tag thanh mot dong cho moi lop cua tuong."""
        phan = []
        for cot in NHAN_LOP:
            if cot in bang.columns:
                muc = bang.dropna(subset=[cot]).copy()
                muc = muc.rename(columns={cot: "lop_tuong"})
                phan.append(muc)
        if not phan:
            return pd.DataFrame(columns=[*bang.columns, "lop_tuong"])
        ket_qua = pd.concat(phan, ignore_index=True)
        ket_qua["lop_tuong"] = ket_qua["lop_tuong"].astype(str).str.strip()
        return ket_qua.loc[ket_qua["lop_tuong"].ne("")]

    def bang_pick(self) -> pd.DataFrame:
        """Tra ve su kien pick tu 10 nguoi choi cua moi tran."""
        cot = ["gameid", "patch", "league", "position", "champion", "result"]
        return self._bung_nhan(self.nguoi_choi[cot + NHAN_LOP].copy())

    def bang_ban(self) -> pd.DataFrame:
        """Tra ve su kien ban tu cac cot ban1-den-ban5 tren dong doi."""
        if "participantid" in self.df.columns:
            doi = self.df.loc[self.df["position"].astype("string").str.lower().eq("team")].copy()
        else:
            doi = self.df.iloc[0:0].copy()
        cot_ban = [f"ban{i}" for i in range(1, 6)]
        thieu = [c for c in cot_ban if c not in doi.columns]
        if thieu:
            raise ThieuCotError(f"phan_tich: thieu cot ban {thieu}")
        if doi.empty:
            return pd.DataFrame(columns=["gameid", "league", "champion", "lop_tuong"])
        long = doi[["gameid", "patch", "league", *cot_ban]].melt(
            id_vars=["gameid", "patch", "league"], value_vars=cot_ban,
            value_name="ten_tuong").dropna(subset=["ten_tuong"])
        long = long.rename(columns={"ten_tuong": "champion"})
        long["champion"] = long["champion"].astype(str).str.strip()
        long = long.merge(self._nhan, on=["champion", "patch"], how="left", validate="many_to_one")
        return self._bung_nhan(long)

    @staticmethod
    def _phan_tram(bang: pd.DataFrame, cot_nhom: str) -> pd.DataFrame:
        """Tinh so luot va ty trong theo nhom lop tuong."""
        if bang.empty:
            return pd.DataFrame(columns=[cot_nhom, "so_luot", "ty_trong_pct"])
        dem = bang.groupby(cot_nhom, dropna=True).size().rename("so_luot").reset_index()
        tong = int(dem["so_luot"].sum())
        dem["ty_trong_pct"] = dem["so_luot"] / tong * 100 if tong else 0.0
        return dem.sort_values("so_luot", ascending=False).reset_index(drop=True)

    def bang_win_rate(self) -> pd.DataFrame:
        """Tinh so tran va ty le thang cua tung lop o moi vi tri."""
        pick = self.bang_pick()
        pick = pick.loc[pick["result"].isin([0, 1])].copy()
        if pick.empty:
            return pd.DataFrame(columns=["position", "lop_tuong", "so_tran", "so_thang", "win_rate_pct"])
        ket_qua = pick.groupby(["position", "lop_tuong"], dropna=True).agg(
            so_tran=("result", "size"), so_thang=("result", "sum")
        ).reset_index()
        ket_qua["win_rate_pct"] = ket_qua["so_thang"] / ket_qua["so_tran"] * 100
        return ket_qua.sort_values(["position", "win_rate_pct"], ascending=[True, False]).reset_index(drop=True)

    def bang_lech_giai(self) -> pd.DataFrame:
        """Tinh do lech total-variation giua co cau pick cua giai va muc chung."""
        pick = self.bang_pick()
        if pick.empty:
            return pd.DataFrame(columns=["league", "do_lech_pct"])
        chung = pick["lop_tuong"].value_counts(normalize=True)
        theo_giai = pick.groupby(["league", "lop_tuong"]).size().unstack(fill_value=0)
        theo_giai = theo_giai.reindex(columns=chung.index, fill_value=0)
        ti_le = theo_giai.div(theo_giai.sum(axis=1), axis=0)
        lech = (ti_le.sub(chung, axis=1).abs().sum(axis=1) / 2 * 100)
        return lech.rename("do_lech_pct").reset_index().sort_values(
            "do_lech_pct", ascending=False).reset_index(drop=True)


def tong_hop(df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
    """Tong hop so lieu theo cac cot duoc chi dinh.

    Tham so:
        df: bang du lieu da lam sach.
        theo: danh sach ten cot dung de nhom.

    Tra ve:
        Bang moi, moi dong la mot nhom, kem so dong va thong ke cac cot so.

    Ngoai le:
        BangRongError: khi df rong.
        ThieuCotError: khi mot ten cot trong `theo` khong co trong df.
    """
    if df.empty:
        raise BangRongError("tong_hop: bang du lieu rong")
    thieu = [cot for cot in theo if cot not in df.columns]
    if thieu:
        raise ThieuCotError(f"tong_hop: thieu cot {thieu}")
    if not theo:
        raise ThieuCotError("tong_hop: can it nhat mot cot nhom")
    so = df.select_dtypes(include="number").columns.difference(theo).tolist()
    ket_qua = df.groupby(theo, dropna=False).size().rename("so_dong").to_frame()
    if so:
        thong_ke = df.groupby(theo, dropna=False)[so].agg(["mean", "median", "min", "max"])
        thong_ke.columns = [f"{cot}_{thong_ke}" for cot, thong_ke in thong_ke.columns]
        ket_qua = ket_qua.join(thong_ke)
    return ket_qua.reset_index()


def tra_loi_cau_hoi(df: pd.DataFrame) -> dict[str, object]:
    """Tinh ty trong pick/ban, win rate theo vi tri va giai lech nhat.

    Tham so:
        df: bang du lieu da lam sach va ghep nhan lop tuong Data Dragon.

    Tra ve:
        Tu dien gom bang ty trong pick/ban, win rate tung vi tri, lop cao/thap
        nhat va giai dau co co cau pick lech xa muc chung nhat.

    Ngoai le:
        BangRongError: khi df rong.
        ThieuCotError: khi thieu cot phuc vu phan tich.
    """
    pt = PhanTichThiDau(df)
    pick = pt._phan_tram(pt.bang_pick(), "lop_tuong")
    ban = pt._phan_tram(pt.bang_ban(), "lop_tuong")
    win = pt.bang_win_rate()
    lech = pt.bang_lech_giai()
    cao_thap: dict[str, dict[str, dict[str, object]]] = {}
    for vi_tri, nhom in win.groupby("position"):
        cao = nhom.loc[nhom["win_rate_pct"].idxmax()]
        thap = nhom.loc[nhom["win_rate_pct"].idxmin()]
        cao_thap[str(vi_tri)] = {
            "cao_nhat": {"lop_tuong": str(cao["lop_tuong"]), "win_rate_pct": float(cao["win_rate_pct"])},
            "thap_nhat": {"lop_tuong": str(thap["lop_tuong"]), "win_rate_pct": float(thap["win_rate_pct"])},
        }
    giai_cao_nhat: dict[str, object] = {}
    if not lech.empty:
        dong = lech.iloc[0]
        giai_cao_nhat = {"league": str(dong["league"]), "do_lech_pct": float(dong["do_lech_pct"])}
    return {
        "tong_so_tran": len(pt),
        "ty_trong_pick_theo_lop": pick.to_dict(orient="records"),
        "ty_trong_ban_theo_lop": ban.to_dict(orient="records"),
        "win_rate_theo_vi_tri_va_lop": win.to_dict(orient="records"),
        "lop_win_rate_cao_thap_theo_vi_tri": cao_thap,
        "do_lech_co_cau_pick_theo_giai": lech.to_dict(orient="records"),
        "giai_lech_nhat": giai_cao_nhat,
        "ghi_chu": "Tuong co hai tag duoc tinh vao ca hai lop; ty trong cac lop khong cong thanh 100%. Do lech la total variation distance (0-100%).",
    }
