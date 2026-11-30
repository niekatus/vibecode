"""Doc va kiem tra cau_hinh.yaml cua du an."""
from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from .lop_co_so import CauHinhError


class QuanLyCauHinh:
    """Doc cau hinh YAML va cung cap cac gia tri theo nhom."""

    def __init__(self, duong_dan: str | Path) -> None:
        self.duong_dan = Path(duong_dan)
        if not self.duong_dan.is_file():
            raise CauHinhError(f"Khong tim thay tep cau hinh: {self.duong_dan}")
        try:
            noi_dung = yaml.safe_load(self.duong_dan.read_text(encoding="utf-8"))
        except (OSError, yaml.YAMLError) as exc:
            raise CauHinhError(f"Khong doc duoc {self.duong_dan}: {exc}") from exc
        if not isinstance(noi_dung, dict):
            raise CauHinhError(f"{self.duong_dan}: noi dung YAML phai la mapping")
        self._noi_dung: dict[str, Any] = noi_dung

    @property
    def du_lieu(self) -> dict[str, Any]:
        """Tra ve ban sao cau hinh de tranh sua truc tiep trang thai noi bo."""
        return dict(self._noi_dung)

    def lay(self, nhom: str, khoa: str | None = None,
            mac_dinh: Any = None) -> Any:
        """Lay gia tri cau hinh theo nhom va khoa."""
        muc = self._noi_dung.get(nhom, {})
        if not isinstance(muc, dict):
            raise CauHinhError(f"Muc cau hinh {nhom!r} phai la mapping")
        return muc.get(khoa, mac_dinh) if khoa else muc

    @staticmethod
    def tim_goc(duong_dan: str | Path) -> Path:
        """Chuan hoa duong dan thu muc goc du an."""
        duong_dan = Path(duong_dan)
        return duong_dan if duong_dan.is_dir() else duong_dan.parent
