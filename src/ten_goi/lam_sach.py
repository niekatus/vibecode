"""Lam sach bang tran dau va thong ke cac thay doi du lieu."""
from __future__ import annotations

import pandas as pd

from .lop_co_so import BangRongError, CotToanThieuError, ThieuCotError

COT_BAT_BUOC = ["gameid", "year", "date", "patch", "position", "league", "result"]


class LamSach:
    """Loc mua giai, chuan hoa kieu du lieu va loai ban ghi trung lap."""

    def __init__(self, nam: int = 2026, chi_lay_complete: bool = True) -> None:
        """Khoi tao bo lam sach.

        Tham so:
            nam: nam thi dau can phan tich.
            chi_lay_complete: chi giu cac ban ghi co datacompleteness='complete'.
        """
        self.nam = nam
        self.chi_lay_complete = chi_lay_complete
        self._thong_ke = {"gia_tri_thieu": 0, "ban_ghi_trung": 0,
                          "kieu_sai": 0, "danh_muc_chuan_hoa": 0}

    @property
    def thong_ke(self) -> dict[str, int]:
        """Tra ve ban sao thong ke cua lan lam sach gan nhat."""
        return dict(self._thong_ke)

    @staticmethod
    def _kiem_tra(df: pd.DataFrame) -> None:
        if df.empty:
            raise BangRongError("lam_sach: bang du lieu rong")
        thieu = [cot for cot in COT_BAT_BUOC if cot not in df.columns]
        if thieu:
            raise ThieuCotError(f"lam_sach: thieu cot bat buoc {thieu}")
        cot_rong = [cot for cot in ("gameid", "year", "date", "position", "league")
                    if df[cot].isna().all()]
        if cot_rong:
            raise CotToanThieuError(f"lam_sach: cot bat buoc toan gia tri thieu {cot_rong}")

    def chay(self, df: pd.DataFrame) -> pd.DataFrame:
        """Lam sach va tra ve bang moi, khong thay doi bang dau vao."""
        self._kiem_tra(df)
        ket_qua = df.copy(deep=True)
        thong_ke = {"gia_tri_thieu": int(ket_qua.isna().sum().sum()),
                    "ban_ghi_trung": 0, "kieu_sai": 0,
                    "danh_muc_chuan_hoa": 0}

        nam_goc = ket_qua["year"].copy()
        nam_so = pd.to_numeric(nam_goc, errors="coerce")
        thong_ke["kieu_sai"] += int((nam_goc.notna() & nam_so.isna()).sum())
        ket_qua["year"] = nam_so.astype("Int64")
        ngay_goc = ket_qua["date"].copy()
        ngay_moi = pd.to_datetime(ngay_goc, errors="coerce")
        thong_ke["kieu_sai"] += int((ngay_goc.notna() & ngay_moi.isna()).sum())
        ket_qua["date"] = ngay_moi
        ket_qua["result"] = pd.to_numeric(ket_qua["result"], errors="coerce")

        for cot in ("position", "league", "patch", "champion", "tag_1", "tag_2"):
            if cot in ket_qua.columns:
                truoc = ket_qua[cot].copy()
                moi = truoc.astype("string").str.strip()
                moi = moi.mask(moi.eq(""))
                thong_ke["danh_muc_chuan_hoa"] += int((truoc.notna() & (truoc.astype(str) != moi.astype(str))).sum())
                ket_qua[cot] = moi
        ket_qua["position"] = ket_qua["position"].str.lower()
        ket_qua["league"] = ket_qua["league"].str.upper()

        truoc_loc = len(ket_qua)
        ket_qua = ket_qua.loc[ket_qua["year"].eq(self.nam)].copy()
        if self.chi_lay_complete and "datacompleteness" in ket_qua.columns:
            ket_qua = ket_qua.loc[ket_qua["datacompleteness"].eq("complete")].copy()
        thong_ke["ban_ghi_trung"] = int(ket_qua.duplicated().sum())
        ket_qua = ket_qua.drop_duplicates().reset_index(drop=True)
        if ket_qua.empty:
            raise BangRongError(f"Khong con du lieu sau khi loc nam {self.nam}")
        self._thong_ke = thong_ke
        return ket_qua


def lam_sach(df: pd.DataFrame) -> pd.DataFrame:
    """Lam sach du lieu thi dau, mac dinh chi lay nam 2026.

    Tham so:
        df: bang du lieu tho da nap va ghep hai nguon.

    Tra ve:
        Ban sao da loc nam 2026, chuan hoa danh muc va loai dong trung.

    Ngoai le:
        BangRongError: khi bang rong hoac khong con du lieu nam 2026.
        ThieuCotError: khi thieu cot bat buoc.
        CotToanThieuError: khi cot bat buoc toan gia tri thieu.
    """
    return LamSach().chay(df)


def thong_ke_lam_sach(truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
    """Thong ke cac khuyet tat quan sat duoc trong bang dau vao.

    Tham so:
        truoc: bang truoc khi lam sach.
        sau: bang sau khi lam sach, dung de kiem tra tinh nhat quan ve schema.

    Tra ve:
        Tu dien co dung bon khoa theo yeu cau de bai, moi gia tri la so nguyen.

    Ngoai le:
        ThieuCotError: khi hai bang khong co cung tap cot.
    """
    if set(truoc.columns) != set(sau.columns):
        raise ThieuCotError("thong_ke_lam_sach: hai bang khong co cung tap cot")
    gia_tri_thieu = int(truoc.isna().sum().sum())
    ban_ghi_trung = int(truoc.duplicated().sum())
    kieu_sai = 0
    for cot in ("year", "date", "result"):
        if cot in truoc.columns:
            goc = truoc[cot]
            chuyen = (pd.to_datetime(goc, errors="coerce") if cot == "date"
                      else pd.to_numeric(goc, errors="coerce"))
            kieu_sai += int((goc.notna() & chuyen.isna()).sum())
    danh_muc_chuan_hoa = 0
    for cot in ("position", "league", "patch", "champion", "tag_1", "tag_2"):
        if cot in truoc.columns:
            goc = truoc[cot].astype("string")
            danh_muc_chuan_hoa += int((goc.notna() & goc.ne(goc.str.strip())).sum())
    return {"gia_tri_thieu": gia_tri_thieu,
            "ban_ghi_trung": ban_ghi_trung,
            "kieu_sai": kieu_sai,
            "danh_muc_chuan_hoa": danh_muc_chuan_hoa}
