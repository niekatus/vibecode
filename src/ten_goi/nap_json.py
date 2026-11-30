"""Nap du lieu: lop truu tuong NguonDuLieu, cac lop con va ham nap."""
from __future__ import annotations

import json
import logging
from abc import ABC, abstractmethod
from pathlib import Path

import pandas as pd
import yaml

from .lop_co_so import (BangRongError, CauHinhError, KhoaTrungError,
                        KhongTimThayNguonError, ThieuCotError)

nhat_ky = logging.getLogger(__name__)


class NguonDuLieu(ABC):
    """Giao dien chung cua moi nguon du lieu: doc ra mot bang, khong ghi tep."""

    def __init__(self, duong_dan: str | Path, cot_bat_buoc: list[str]) -> None:
        """Khoi tao nguon.

        Tham so:
            duong_dan: tep hoac thu muc chua du lieu cua nguon.
            cot_bat_buoc: cac cot bang doc ra phai co.
        """
        self.duong_dan = Path(duong_dan)
        self.cot_bat_buoc = list(cot_bat_buoc)

    @property
    def ten(self) -> str:
        """Ten ngan cua nguon, lay tu duong dan."""
        return self.duong_dan.name

    @abstractmethod
    def doc(self) -> pd.DataFrame:
        """Doc toan bo nguon thanh mot bang.

        Tra ve:
            Bang du lieu tho cua nguon nay.

        Ngoai le:
            KhongTimThayNguonError: khi khong co du lieu tai duong dan.
            BangRongError: khi doc ra bang khong co dong nao.
            ThieuCotError: khi bang thieu mot cot bat buoc.
        """

    def kiem_tra_cot(self, bang: pd.DataFrame) -> None:
        """Kiem tra bang co du cac cot bat buoc.

        Tham so:
            bang: bang vua doc.

        Ngoai le:
            ThieuCotError: khi thieu cot, thong bao nem ten tep va cot.
        """
        thieu = [c for c in self.cot_bat_buoc if c not in bang.columns]
        if thieu:
            raise ThieuCotError(f"{self.ten}: thieu cot {thieu}")

    def __repr__(self) -> str:
        return f"{type(self).__name__}({str(self.duong_dan)!r})"


class NapCsv(NguonDuLieu):
    """Nap mot tep CSV, hoac moi tep .csv trong mot thu muc roi noi doc lai."""

    def __init__(self, duong_dan: str | Path, cot_bat_buoc: list[str],
                 cot_chuoi: list[str] | None = None) -> None:
        """Khoi tao nguon CSV.

        Tham so:
            duong_dan: mot tep .csv hoac thu muc chua cac tep .csv.
            cot_bat_buoc: cac cot bang doc ra phai co.
            cot_chuoi: cac cot phai doc o dang chuoi (vi du patch).
        """
        super().__init__(duong_dan, cot_bat_buoc)
        self.cot_chuoi = list(cot_chuoi or [])

    def doc(self) -> pd.DataFrame:
        """Doc cac tep CSV, giu cot_chuoi o dang chuoi, noi doc theo thu tu ten.

        Tra ve:
            Bang noi tu moi tep CSV cua nguon.

        Ngoai le:
            KhongTimThayNguonError: khi khong co tep .csv nao.
            BangRongError: khi tong so dong bang khong.
            ThieuCotError: khi bang thieu mot cot bat buoc.
        """
        cac_tep = self._liet_ke_tep()
        dtype = {c: str for c in self.cot_chuoi}
        cac_bang = []
        for tep in cac_tep:
            bang_tep = pd.read_csv(tep, dtype=dtype, low_memory=False)
            nhat_ky.info("doc %s: %d dong", tep.name, len(bang_tep))
            cac_bang.append(bang_tep)
        bang = pd.concat(cac_bang, ignore_index=True)
        if bang.empty:
            raise BangRongError(f"{self.ten}: khong co dong nao")
        self.kiem_tra_cot(bang)
        return bang

    def _liet_ke_tep(self) -> list[Path]:
        """Liet ke cac tep .csv cua nguon, sap theo ten."""
        if self.duong_dan.is_file():
            return [self.duong_dan]
        cac_tep = sorted(self.duong_dan.glob("*.csv"))
        if not cac_tep:
            raise KhongTimThayNguonError(f"Khong thay tep .csv tai {self.duong_dan}")
        return cac_tep


class NapJson(NguonDuLieu):
    """Nap cac tep champion.json cua Data Dragon thanh mot bang phang."""

    def __init__(self, duong_dan: str | Path,
                 cot_bat_buoc: list[str] | None = None) -> None:
        """Khoi tao nguon JSON.

        Tham so:
            duong_dan: thu muc chua cac tep champion.json, moi tep mot ban va.
            cot_bat_buoc: cac cot bang doc ra phai co; mac dinh champion va phien_ban.
        """
        super().__init__(duong_dan, cot_bat_buoc or ["champion", "phien_ban"])

    def doc(self) -> pd.DataFrame:
        """Doc moi tep .json, moi dong la mot tuong trong mot phien ban.

        Cot tao ra: phien_ban (ten tep), champion (ten hien thi), champion_id,
        key, tag_1, tag_2, info_attack, info_defense, info_magic,
        info_difficulty, partype.

        Tra ve:
            Bang phang cua tat ca tuong, tat ca phien ban.

        Ngoai le:
            KhongTimThayNguonError: khi khong co tep .json nao.
            ThieuCotError: khi tep khong co khoa "data".
            BangRongError: khi khong doc ra tuong nao.
        """
        cac_tep = sorted(self.duong_dan.glob("*.json"))
        if not cac_tep:
            raise KhongTimThayNguonError(f"Khong thay tep .json tai {self.duong_dan}")
        dong = []
        for tep in cac_tep:
            noi_dung = json.loads(tep.read_text(encoding="utf-8"))
            if "data" not in noi_dung:
                raise ThieuCotError(f"{tep.name}: thieu khoa 'data'")
            for tuong in noi_dung["data"].values():
                # Bo qua cac bien the/skin co ten hien thi trung voi tuong goc
                # (vi du Jade_Ahri co name=Ahri) de khoa champion + patch duy nhat.
                if tuong.get("id") != tuong.get("name"):
                    continue
                dong.append(self._lam_phang(tep.stem, tuong))
            nhat_ky.info("doc %s: %d tuong", tep.name, len(noi_dung["data"]))
        bang = pd.DataFrame(dong)
        if bang.empty:
            raise BangRongError(f"{self.ten}: khong co tuong nao")
        self.kiem_tra_cot(bang)
        return bang

    @staticmethod
    def _lam_phang(phien_ban: str, tuong: dict) -> dict[str, object]:
        """Dua mot tuong long nhau ve mot dong phang (tags va info tach cot)."""
        nhan = list(tuong.get("tags", []))
        thong_tin = tuong.get("info", {})
        return {
            "phien_ban": phien_ban,
            "champion": tuong.get("name"),
            "champion_id": tuong.get("id"),
            "key": tuong.get("key"),
            "tag_1": nhan[0] if len(nhan) > 0 else None,
            "tag_2": nhan[1] if len(nhan) > 1 else None,
            "info_attack": thong_tin.get("attack"),
            "info_defense": thong_tin.get("defense"),
            "info_magic": thong_tin.get("magic"),
            "info_difficulty": thong_tin.get("difficulty"),
            "partype": tuong.get("partype"),
        }


class BoNapGhep:
    """Nhan hai nguon qua __init__ va ghep them cot tuong vao bang tran dau."""

    def __init__(self, nguon_tran: NguonDuLieu, nguon_tuong: NguonDuLieu,
                 cot_patch: str, cot_ten: str) -> None:
        """Khoi tao bo ghep.

        Tham so:
            nguon_tran: nguon bang tran dau (ben trai).
            nguon_tuong: nguon bang tuong theo phien ban (ben phai).
            cot_patch: ten cot patch o bang tran dau.
            cot_ten: ten cot tuong o bang tran dau.
        """
        self.nguon_tran = nguon_tran
        self.nguon_tuong = nguon_tuong
        self.cot_patch = cot_patch
        self.cot_ten = cot_ten

    @staticmethod
    def khoa_patch(day: pd.Series) -> pd.DataFrame:
        """Tach hai so dau cua patch: '16.01' va '16.1.1' deu thanh (16, 1).

        Tham so:
            day: day chuoi patch hoac phien ban.

        Tra ve:
            Bang hai cot so nguyen _chinh, _phu; khong doc duoc thi la NA.
        """
        tach = day.astype("string").str.extract(r"^\s*(\d+)\.(\d+)")
        tach.columns = ["_chinh", "_phu"]
        return tach.astype("Int64")

    def ghep(self) -> pd.DataFrame:
        """Ghep bang tuong vao bang tran dau theo (ten tuong, patch).

        Tra ve:
            Bang tran dau them cac cot cua bang tuong; so dong bang bang
            tran dau.

        Ngoai le:
            ThieuCotError: khi bang tran dau thieu cot_patch hoac cot_ten.
            KhoaTrungError: khi (champion, patch) o bang tuong khong duy nhat.
        """
        trai = self.nguon_tran.doc()
        phai = self.nguon_tuong.doc()
        thieu = [c for c in (self.cot_patch, self.cot_ten) if c not in trai.columns]
        if thieu:
            raise ThieuCotError(f"{self.nguon_tran.ten}: thieu cot {thieu}")
        trai = pd.concat([trai, self.khoa_patch(trai[self.cot_patch])], axis=1)
        phai = pd.concat([phai, self.khoa_patch(phai["phien_ban"])], axis=1)
        phai = phai.rename(columns={"champion": self.cot_ten})
        khoa = [self.cot_ten, "_chinh", "_phu"]
        if phai.duplicated(khoa).any():
            vi_du = phai.loc[phai.duplicated(khoa, keep=False), khoa].head(3)
            raise KhoaTrungError(f"khoa ghep trung o bang tuong: {vi_du.values.tolist()}")
        ket_qua = trai.merge(phai, on=khoa, how="left")
        khong_khop = int((ket_qua[self.cot_ten].notna()
                          & ket_qua["phien_ban"].isna()).sum())
        nhat_ky.info("ghep: trai=%d phai=%d ket_qua=%d khong_khop=%d",
                     len(trai), len(phai), len(ket_qua), khong_khop)
        return ket_qua.drop(columns=["_chinh", "_phu"])


def _doc_cau_hinh(goc: Path) -> dict[str, dict]:
    """Doc muc `nap` cua cau_hinh.yaml dat tai thu muc goc.

    Ngoai le:
        CauHinhError: khi thieu tep hoac thieu khoa bat buoc.
    """
    tep = goc / "cau_hinh.yaml"
    if not tep.is_file():
        raise CauHinhError(f"Khong thay tep cau hinh: {tep}")
    nap = (yaml.safe_load(tep.read_text(encoding="utf-8")) or {}).get("nap", {})
    for khoa in ("csv", "json", "ghep"):
        if khoa not in nap:
            raise CauHinhError(f"{tep}: thieu khoa nap.{khoa}")
    return nap


def nap_du_lieu(duong_dan: str | Path) -> pd.DataFrame:
    """Nap hai nguon (CSV tran dau, JSON tuong) va ghep thanh mot bang.

    Tham so:
        duong_dan: thu muc goc; cau_hinh.yaml nam o do va moi duong dan
            trong muc `nap` tinh tu do.

    Tra ve:
        Bang tran dau da them cac cot cua bang tuong theo ban va.

    Ngoai le:
        CauHinhError: khi cau_hinh.yaml thieu hoac sai.
        KhongTimThayNguonError: khi khong co tep nguon.
        BangRongError: khi mot nguon khong co dong nao.
        ThieuCotError: khi mot nguon thieu cot bat buoc.
        KhoaTrungError: khi khoa ghep khong duy nhat.
    """
    goc = Path(duong_dan)
    cfg = _doc_cau_hinh(goc)
    tran = NapCsv(goc / cfg["csv"]["thu_muc"], cfg["csv"]["cot_bat_buoc"],
                  cfg["csv"].get("cot_chuoi"))
    tuong = NapJson(goc / cfg["json"]["thu_muc"])
    return BoNapGhep(tran, tuong, cfg["ghep"]["cot_patch"], cfg["ghep"]["cot_ten"]).ghep()
