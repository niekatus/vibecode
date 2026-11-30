"""Diem vao dong lenh cho du an phan tich LoL esports 2026.

Vi du:
    python chay.py --giai-doan tat-ca
    python chay.py --giai-doan nap
    python chay.py --giai-doan lam-sach
    python chay.py --giai-doan phan-tich
    python chay.py --giai-doan bieu-do
"""
from __future__ import annotations

import argparse
import json
import logging
import sys
from pathlib import Path
from typing import Any

import pandas as pd

# Cho phep chay truc tiep tu thu muc goc ma khong can cai dat package.
ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from ten_goi.cau_hinh import QuanLyCauHinh  # noqa: E402
from ten_goi.nap import nap_du_lieu  # noqa: E402
from ten_goi.lam_sach import LamSach, thong_ke_lam_sach  # noqa: E402
from ten_goi.phan_tich import tra_loi_cau_hoi  # noqa: E402
from ten_goi.bieu_do import ve_bieu_do  # noqa: E402


CAC_GIAI_DOAN = ("tat-ca", "nap", "lam-sach", "phan-tich", "bieu-do")


def tao_bo_ghi_log(tep_log: Path, muc: str = "INFO") -> logging.Logger:
    """Cau hinh log ra ca man hinh va tep ket_qua/nhat_ky.log."""
    tep_log.parent.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger("du_an_lol")
    logger.setLevel(getattr(logging, muc.upper(), logging.INFO))
    logger.handlers.clear()
    dinh_dang = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")
    handler_file = logging.FileHandler(tep_log, mode="w", encoding="utf-8")
    handler_file.setFormatter(dinh_dang)
    handler_console = logging.StreamHandler()
    handler_console.setFormatter(dinh_dang)
    logger.addHandler(handler_file)
    logger.addHandler(handler_console)
    return logger


def ghi_json(du_lieu: dict[str, Any], tep: Path) -> None:
    """Ghi dict ra JSON, ho tro kieu so numpy va timestamp pandas."""
    tep.parent.mkdir(parents=True, exist_ok=True)

    def chuyen_kieu(value: Any) -> Any:
        if hasattr(value, "item"):
            return value.item()
        if hasattr(value, "isoformat"):
            return value.isoformat()
        raise TypeError(f"Khong the ma hoa JSON kieu {type(value).__name__}")

    tep.write_text(
        json.dumps(du_lieu, ensure_ascii=False, indent=2, default=chuyen_kieu),
        encoding="utf-8",
    )


def chay(duong_dan_goc: Path = ROOT, giai_doan: str = "tat-ca") -> int:
    """Thuc hien pipeline theo giai doan va tra ve ma thoat.

    Cac tep dau ra:
      - data/processed/du_lieu_da_lam_sach.csv
      - ket_qua/tom_tat.json
      - ket_qua/hinh/*.png
      - ket_qua/nhat_ky.log
    """
    goc = duong_dan_goc.resolve()
    tep_cau_hinh = goc / "cau_hinh.yaml"
    if not tep_cau_hinh.is_file():
        raise FileNotFoundError(f"Khong tim thay cau_hinh.yaml tai {goc}")

    cau_hinh = QuanLyCauHinh(tep_cau_hinh).du_lieu
    thu_muc_ket_qua = goc / "ket_qua"
    thu_muc_hinh = thu_muc_ket_qua / "hinh"
    thu_muc_processed = goc / "data" / "processed"
    logger = tao_bo_ghi_log(thu_muc_ket_qua / "nhat_ky.log")

    muc_lam_sach = cau_hinh.get("lam_sach", {})
    nam = int(muc_lam_sach.get("nam", cau_hinh.get("nam_phan_tich", 2026)))
    chi_complete = bool(muc_lam_sach.get("chi_lay_complete", True))

    df_ghep: pd.DataFrame | None = None
    df_sach: pd.DataFrame | None = None
    tep_csv_sach = thu_muc_processed / "du_lieu_da_lam_sach.csv"
    tep_json = thu_muc_ket_qua / "tom_tat.json"

    logger.info("Bat dau du an phan tich LoL esports %s", nam)
    logger.info("Thu muc du an: %s", goc)

    if giai_doan in ("tat-ca", "nap", "lam-sach", "phan-tich", "bieu-do"):
        logger.info("Nap va ghep hai nguon Oracle's Elixir + Data Dragon")
        df_ghep = nap_du_lieu(goc)
        logger.info("Da nap/ghep: %s dong, %s cot", *df_ghep.shape)
        if giai_doan == "nap":
            thu_muc_processed.mkdir(parents=True, exist_ok=True)
            df_ghep.to_csv(thu_muc_processed / "du_lieu_da_ghep.csv", index=False)
            logger.info("Da luu du_lieu_da_ghep.csv")
            return 0

    if giai_doan in ("tat-ca", "lam-sach", "phan-tich", "bieu-do"):
        assert df_ghep is not None
        logger.info("Lam sach: nam=%s, chi_lay_complete=%s", nam, chi_complete)
        bo_lam_sach = LamSach(nam=nam, chi_lay_complete=chi_complete)
        df_sach = bo_lam_sach.chay(df_ghep)
        thu_muc_processed.mkdir(parents=True, exist_ok=True)
        df_sach.to_csv(tep_csv_sach, index=False)
        thong_ke = thong_ke_lam_sach(df_ghep, df_ghep)
        logger.info("Sau lam sach: %s dong, %s cot", *df_sach.shape)
        logger.info("Da luu %s", tep_csv_sach.relative_to(goc))
        if giai_doan == "lam-sach":
            ghi_json({"nam": nam, "kich_thuoc_sau_lam_sach": list(df_sach.shape),
                      "thong_ke_lam_sach": thong_ke}, tep_json)
            return 0

    if giai_doan in ("tat-ca", "phan-tich", "bieu-do"):
        assert df_sach is not None
        logger.info("Tinh toan cac chi so pick, ban, win rate va do lech giai")
        tom_tat = tra_loi_cau_hoi(df_sach)
        tom_tat["nam_phan_tich"] = nam
        tom_tat["kich_thuoc_du_lieu_sau_lam_sach"] = {
            "so_dong": int(len(df_sach)), "so_cot": int(len(df_sach.columns))
        }
        tom_tat["thong_ke_lam_sach"] = thong_ke_lam_sach(df_ghep, df_ghep) if df_ghep is not None else {}
        ghi_json(tom_tat, tep_json)
        logger.info("Da luu tom_tat.json")
        logger.info("Tong so tran phan tich: %s", tom_tat.get("tong_so_tran"))
        if tom_tat.get("giai_lech_nhat"):
            logger.info("Giai lech nhat: %s (%s%%)",
                        tom_tat["giai_lech_nhat"].get("league"),
                        tom_tat["giai_lech_nhat"].get("do_lech_pct"))
        if giai_doan == "phan-tich":
            return 0

    if giai_doan in ("tat-ca", "bieu-do"):
        assert df_sach is not None
        logger.info("Tao bieu do PNG")
        cac_tep = ve_bieu_do(df_sach, thu_muc_hinh)
        for tep in cac_tep:
            logger.info("Da tao bieu do: %s", tep.relative_to(goc))

    logger.info("Hoan tat pipeline")
    return 0


def tao_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Nap, lam sach, phan tich va truc quan hoa du lieu LoL esports 2026."
    )
    parser.add_argument(
        "--giai-doan", choices=CAC_GIAI_DOAN, default="tat-ca",
        help="Giai doan can chay (mac dinh: tat-ca).",
    )
    parser.add_argument(
        "--thu-muc-du-an", type=Path, default=ROOT,
        help="Duong dan den thu muc chua cau_hinh.yaml (mac dinh: thu muc chay.py).",
    )
    return parser


def main() -> int:
    args = tao_parser().parse_args()
    try:
        return chay(args.thu_muc_du_an, args.giai_doan)
    except Exception as exc:  # Ghi log loi va tra ma thoat de CI/shell nhan biet.
        logging.getLogger("du_an_lol").exception("Pipeline that bai: %s", exc)
        print(f"LOI: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
