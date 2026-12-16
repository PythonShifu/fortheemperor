
"""Mo-dun doc va kiem tra tinh hop le cua tep cau hinh YAML cho du an."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml


KHOA_BAT_BUOC = (
    "nhom",
    "thanh_vien",
    "cau_hoi",
    "seed",
    "duong_dan",
    "nguon_du_lieu",
    "cot_chuan",
    "lam_sach",
    "phan_tich",
    "bieu_do",
)


class LoiCauHinhError(Exception):
    """Ngoai le phat sinh khi tep cau hinh YAML bi thieu hoac sai gia tri.

    Tham so:
        thong_bao: Mo ta chi tiet loi cau hinh.
        tep: Duong dan tep cau hinh gay loi.
        khoa: Ten khoa bi thieu hoac sai dinh dang.
    """

    def __init__(
        self,
        thong_bao: str,
        tep: str | None = None,
        khoa: str | None = None,
    ) -> None:
        self.tep = tep
        self.khoa = khoa
        chi_tiet = []
        if tep:
            chi_tiet.append(f"tep='{tep}'")
        if khoa:
            chi_tiet.append(f"khoa='{khoa}'")
        hau_to = f" ({', '.join(chi_tiet)})" if chi_tiet else ""
        super().__init__(f"{thong_bao}{hau_to}")


class CauHinhDuAn:
    """Lop doc, kiem tra va cung cap tham so tu tep cau_hinh.yaml.

    Tham so:
        duong_dan_tep: Duong dan tuong doi toi tep YAML cau hinh.
        thu_muc_goc: Thu muc goc du an de giai giai duong dan tuong doi.

    Ngoai le:
        LoiCauHinhError: Khi tep khong ton tai, sai cu phap YAML hoac thieu khoa.
    """

    def __init__(
        self,
        duong_dan_tep: str | Path = "cau_hinh.yaml",
        thu_muc_goc: str | Path | None = None,
    ) -> None:
        self._duong_dan_tep = Path(duong_dan_tep)
        self._thu_muc_goc = (
            Path(thu_muc_goc) if thu_muc_goc is not None else self._duong_dan_tep.parent
        )
        self._du_lieu: dict[str, Any] = self._doc_tep_yaml()
        self._kiem_tra_hop_le()

    def _doc_tep_yaml(self) -> dict[str, Any]:
        """Doc noi dung YAML va dam bao ket qua la mot tu dien.

        Tra ve:
            Tu dien chua toan bo tham so cau hinh.

        Ngoai le:
            LoiCauHinhError: Khi khong tim thay tep hoac cu phap YAML khong hop le.
        """
        if not self._duong_dan_tep.exists():
            raise LoiCauHinhError(
                "Khong tim thay tep cau hinh.",
                tep=str(self._duong_dan_tep),
            )
        try:
            noi_dung = self._duong_dan_tep.read_text(encoding="utf-8")
            du_lieu = yaml.safe_load(noi_dung)
        except yaml.YAMLError as loi:
            raise LoiCauHinhError(
                f"Tep YAML sai cu phap: {loi}",
                tep=str(self._duong_dan_tep),
            ) from loi

        if not isinstance(du_lieu, dict):
            raise LoiCauHinhError(
                "Noi dung tep cau hinh phai la cau truc anh xa (mapping).",
                tep=str(self._duong_dan_tep),
            )
        return du_lieu

    def _kiem_tra_hop_le(self) -> None:
        """Kiem tra cac khoa bat buoc, duong dan tuong doi va rang buoc gia tri.

        Ngoai le:
            LoiCauHinhError: Khi phat hien khoa thieu hoac gia tri trai quy uoc.
        """
        tep = str(self._duong_dan_tep)
        for khoa in KHOA_BAT_BUOC:
            if khoa not in self._du_lieu:
                raise LoiCauHinhError(
                    "Thieu khoa bat buoc trong cau hinh.",
                    tep=tep,
                    khoa=khoa,
                )

        duong_dan = self._du_lieu["duong_dan"]
        if not isinstance(duong_dan, dict):
            raise LoiCauHinhError(
                "Muc duong_dan phai la tu dien.",
                tep=tep,
                khoa="duong_dan",
            )
        for ten_khoa, gia_tri in duong_dan.items():
            if not isinstance(gia_tri, str) or not gia_tri.strip():
                raise LoiCauHinhError(
                    "Gia tri duong dan khong duoc rong.",
                    tep=tep,
                    khoa=f"duong_dan.{ten_khoa}",
                )
            if Path(gia_tri).is_absolute() or (len(gia_tri) >= 2 and gia_tri[1] == ":"):
                raise LoiCauHinhError(
                    "Cam su dung duong dan tuyet doi trong cau hinh.",
                    tep=tep,
                    khoa=f"duong_dan.{ten_khoa}",
                )

        wb = self._du_lieu["nguon_du_lieu"].get("world_bank", {})
        nam_dau = wb.get("nam_bat_dau")
        nam_cuoi = wb.get("nam_ket_thuc")
        if not isinstance(nam_dau, int) or not isinstance(nam_cuoi, int) or nam_dau > nam_cuoi:
            raise LoiCauHinhError(
                "Khoang nam world_bank khong hop le (can nam_bat_dau <= nam_ket_thuc).",
                tep=tep,
                khoa="nguon_du_lieu.world_bank",
            )

        phan_tich = self._du_lieu["phan_tich"]
        nguong = phan_tich.get("nguong_dich_vu", [])
        nhan = phan_tich.get("nhan_nhom_dich_vu", [])
        if len(nguong) != len(nhan) + 1 or any(
            nguong[i] >= nguong[i + 1] for i in range(len(nguong) - 1)
        ):
            raise LoiCauHinhError(
                "Nguong phan nhom dich vu phai tang dan va nhieu hon so nhan dung 1 phan tu.",
                tep=tep,
                khoa="phan_tich.nguong_dich_vu",
            )

        dpi = self._du_lieu["bieu_do"].get("dpi", 0)
        if not isinstance(dpi, int) or dpi < 150:
            raise LoiCauHinhError(
                "Do phan giai bieu do (dpi) phai la so nguyen >= 150.",
                tep=tep,
                khoa="bieu_do.dpi",
            )

    @property
    def nhom(self) -> str:
        """Tra ve ten hoac ma nhom thuc hien du an."""
        return str(self._du_lieu["nhom"])

    @property
    def thanh_vien(self) -> list[str]:
        """Tra ve danh sach thanh vien trong nhom."""
        return list(self._du_lieu["thanh_vien"])

    @property
    def cau_hoi(self) -> str:
        """Tra ve cau hoi phan tich chinh cua du an."""
        return str(self._du_lieu["cau_hoi"]).strip()

    @property
    def seed(self) -> int:
        """Tra ve gia tri seed co dinh dam bao tinh tai lap."""
        return int(self._du_lieu["seed"])

    @property
    def duong_dan(self) -> dict[str, str]:
        """Tra ve ban sao tu dien cac duong dan tuong doi."""
        return dict(self._du_lieu["duong_dan"])

    @property
    def nguon_du_lieu(self) -> dict[str, Any]:
        """Tra ve cau hinh cac nguon du lieu doc lap."""
        return dict(self._du_lieu["nguon_du_lieu"])

    @property
    def cot_chuan(self) -> dict[str, Any]:
        """Tra ve hop dong ten cot chuan dung chung toan du an."""
        return dict(self._du_lieu["cot_chuan"])

    @property
    def lam_sach(self) -> dict[str, Any]:
        """Tra ve cac tham so cho buoc lam sach va hop nhat."""
        return dict(self._du_lieu["lam_sach"])

    @property
    def phan_tich(self) -> dict[str, Any]:
        """Tra ve cac nguong va tham so cho buoc phan tich."""
        return dict(self._du_lieu["phan_tich"])

    @property
    def bieu_do(self) -> dict[str, Any]:
        """Tra ve tham so ve bieu do va danh sach ten tep PNG."""
        return dict(self._du_lieu["bieu_do"])

    def lay_duong_dan(self, khoa: str) -> Path:
        """Tra ve doi tuong Path tuong doi theo ten khoa trong muc duong_dan.

        Tham so:
            khoa: Ten khoa nam trong muc duong_dan cua cau_hinh.yaml.

        Tra ve:
            Doi tuong Path da ghep voi thu muc goc du an.

        Ngoai le:
            LoiCauHinhError: Khi khoa khong ton tai trong muc duong_dan.
        """
        if khoa not in self._du_lieu["duong_dan"]:
            raise LoiCauHinhError(
                "Khong tim thay khoa duong dan yeu cau.",
                tep=str(self._duong_dan_tep),
                khoa=f"duong_dan.{khoa}",
            )
        return self._thu_muc_goc / Path(self._du_lieu["duong_dan"][khoa])

    def lay_danh_sach_nguon_tom_tat(self) -> list[dict[str, str]]:
        """Tao danh sach mo ta nguon du lieu va giay phep cho tom_tat.json.

        Tra ve:
            Danh sach tu dien chua ten, lien ket va giay phep tung nguon.
        """
        wb = self.nguon_du_lieu["world_bank"]
        iso = self.nguon_du_lieu["iso_3166"]
        return [
            {
                "ten": str(wb["ten"]),
                "url": str(wb["url_goc"]),
                "giay_phep": str(wb["giay_phep"]),
                "lien_ket_giay_phep": str(wb["lien_ket_giay_phep"]),
            },
            {
                "ten": str(iso["ten"]),
                "url": str(iso["url"]),
                "giay_phep": str(iso["giay_phep"]),
                "lien_ket_giay_phep": str(iso["lien_ket_giay_phep"]),
            },
        ]

    def __len__(self) -> int:
        """Tra ve so luong muc cau hinh cap ngoai cung."""
        return len(self._du_lieu)

    def __repr__(self) -> str:
        """Tra ve chuoi mo ta ngan gon doi tuong cau hinh."""
        return (
            f"CauHinhDuAn(tep='{self._duong_dan_tep.name}', "
            f"nhom='{self.nhom}', seed={self.seed})"
        )