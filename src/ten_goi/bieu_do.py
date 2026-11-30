"""Ve va luu cac bieu do phuc vu cau hoi phan tich League of Legends."""
from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from .lop_co_so import BangRongError, ThieuCotError
from .phan_tich import PhanTichThiDau


class BoVeBieuDo:
    """Quan ly viec tao va xuat cac bieu do thong ke ra PNG."""

    def __init__(self, df: pd.DataFrame, thu_muc_ra: str | Path) -> None:
        """Khoi tao bo ve tu bang da lam sach va thu muc dich."""
        if df.empty:
            raise BangRongError("ve_bieu_do: bang du lieu rong")
        self.df = df.copy()
        self.thu_muc_ra = Path(thu_muc_ra)
        self.phan_tich = PhanTichThiDau(self.df)

    @staticmethod
    def _luu(fig: plt.Figure, tep: Path) -> Path:
        """Luu hinh voi do phan giai 180 dpi va dong figure."""
        fig.tight_layout()
        fig.savefig(tep, dpi=180, bbox_inches="tight")
        plt.close(fig)
        return tep

    def ve(self) -> list[Path]:
        """Tao cac bieu do pick, ban, win rate va do lech giai dau."""
        self.thu_muc_ra.mkdir(parents=True, exist_ok=True)
        tep_da_tao: list[Path] = []

        pick = self.phan_tich._phan_tram(self.phan_tich.bang_pick(), "lop_tuong")
        if not pick.empty:
            fig, ax = plt.subplots(figsize=(9, 5))
            ax.bar(pick["lop_tuong"], pick["ty_trong_pct"])
            ax.set(title="Ty trong luot Pick theo lop tuong", xlabel="Lop tuong",
                   ylabel="Ty trong (%)")
            ax.tick_params(axis="x", rotation=25)
            tep_da_tao.append(self._luu(fig, self.thu_muc_ra / "h1_ty_trong_pick.png"))

        ban = self.phan_tich._phan_tram(self.phan_tich.bang_ban(), "lop_tuong")
        if not ban.empty:
            fig, ax = plt.subplots(figsize=(9, 5))
            ax.bar(ban["lop_tuong"], ban["ty_trong_pct"])
            ax.set(title="Ty trong luot Ban theo lop tuong", xlabel="Lop tuong",
                   ylabel="Ty trong (%)")
            ax.tick_params(axis="x", rotation=25)
            tep_da_tao.append(self._luu(fig, self.thu_muc_ra / "h2_ty_trong_ban.png"))

        win = self.phan_tich.bang_win_rate()
        if not win.empty:
            pivot = win.pivot(index="position", columns="lop_tuong", values="win_rate_pct")
            fig, ax = plt.subplots(figsize=(11, 6))
            pivot.plot(kind="bar", ax=ax)
            ax.set(title="Win rate theo vi tri va lop tuong", xlabel="Vi tri",
                   ylabel="Win rate (%)")
            ax.legend(title="Lop tuong", bbox_to_anchor=(1.02, 1), loc="upper left")
            ax.tick_params(axis="x", rotation=0)
            tep_da_tao.append(self._luu(fig, self.thu_muc_ra / "h3_win_rate_vi_tri_lop.png"))

        lech = self.phan_tich.bang_lech_giai().head(15).sort_values("do_lech_pct")
        if not lech.empty:
            fig, ax = plt.subplots(figsize=(10, 6))
            ax.barh(lech["league"], lech["do_lech_pct"])
            ax.set(title="15 giai co co cau Pick lech nhat so voi muc chung",
                   xlabel="Total variation distance (%)", ylabel="Giai dau")
            tep_da_tao.append(self._luu(fig, self.thu_muc_ra / "h4_do_lech_giai_dau.png"))

        if not tep_da_tao:
            raise BangRongError("Khong du du lieu hop le de ve bieu do")
        return tep_da_tao


def ve_bieu_do(df: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]:
    """Ve cac bieu do va ghi vao thu muc ra, khong goi plt.show().

    Tham so:
        df: bang du lieu da lam sach va ghep nhan lop tuong.
        thu_muc_ra: thu muc ghi tep PNG.

    Tra ve:
        Danh sach duong dan cac tep PNG da ghi.

    Ngoai le:
        BangRongError: khi df rong hoac khong du du lieu ve.
        ThieuCotError: khi df thieu cot phuc vu phan tich.
    """
    return BoVeBieuDo(df, thu_muc_ra).ve()
