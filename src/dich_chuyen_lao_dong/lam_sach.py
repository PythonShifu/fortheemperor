"""Lam sach du lieu, xu ly 4 nhom khuyet tat va thong ke sau lam sach."""

from __future__ import annotations

import logging
import re
import time

import pandas as pd

from .lop_co_so import LoiDuLieuError
from pathlib import Path
from .cau_hinh import CauHinhDuAn, LoiCauHinhError
logger = logging.getLogger(__name__)

CAC_CHI_SO: list[str] = ["dich_vu", "cn_che_tao", "tang_truong_gdp"]

CAC_COT_CHU: list[str] = [
    "ma_quoc_gia",
    "ten_quoc_gia",
    "chau_luc",
    "tieu_vung",
]

CAC_COT_KIEM_TRA_TOAN_THIEU: tuple[str, ...] = (
    "ma_quoc_gia",
    "nam",
    *CAC_CHI_SO,
)

CAC_KHOA_THONG_KE: tuple[str, ...] = (
    "gia_tri_thieu",
    "ban_ghi_trung",
    "kieu_sai",
    "danh_muc_chuan_hoa",
)

GIA_TRI_RONG: set[str] = {
    "",
    "na",
    "n/a",
    "nan",
    "none",
    "null",
    "-",
    "--",
}

NAM_BAT_DAU = 2000
NAM_KET_THUC = 2024
def _doc_khoang_nam() -> tuple[int, int]:
    """Doc nam_bat_dau va nam_ket_thuc tu cau_hinh.yaml (mac dinh 2000-2024)."""
    tep = Path("cau_hinh.yaml")
    if tep.is_file():
        try:
            wb = CauHinhDuAn(tep).nguon_du_lieu.get("world_bank", {})
            return (
                int(wb.get("nam_bat_dau", NAM_BAT_DAU)),
                int(wb.get("nam_ket_thuc", NAM_KET_THUC)),
            )
        except (LoiCauHinhError, TypeError, ValueError):
            pass
    return NAM_BAT_DAU, NAM_KET_THUC

class LoiLamSach(LoiDuLieuError):
    """Ngoai le phat sinh trong qua trinh lam sach du lieu."""


class BoChuanHoaDuLieu:
    """Chuan hoa ma quoc gia, nam, chi so so va cac cot danh muc dang chu."""

    @staticmethod
    def la_gia_tri_thieu(gia_tri: object) -> bool:
        """Kiem tra mot gia tri co duoc xem la gia tri thieu hay khong."""
        if gia_tri is None or gia_tri is pd.NA:
            return True
        if isinstance(gia_tri, str):
            return gia_tri.strip().lower() in GIA_TRI_RONG
        try:
            return bool(pd.isna(gia_tri))
        except (TypeError, ValueError):
            return False

    @classmethod
    def dem_gia_tri_thieu(cls, bang: pd.DataFrame) -> int:
        """Dem tong so o co gia tri thieu trong toan bo bang."""
        tong = 0
        for cot in bang.columns:
            tong += int(bang[cot].map(cls.la_gia_tri_thieu).sum())
        return tong

    @classmethod
    def chuan_hoa_gia_tri_rong(cls, bang: pd.DataFrame) -> pd.DataFrame:
        """Chuyen cac chuoi dai dien gia tri rong thanh pd.NA."""
        for cot in bang.columns:
            if pd.api.types.is_object_dtype(
                bang[cot]
            ) or pd.api.types.is_string_dtype(bang[cot]):
                bang[cot] = bang[cot].map(
                    lambda gia_tri: (
                        pd.NA
                        if isinstance(gia_tri, str)
                        and cls.la_gia_tri_thieu(gia_tri)
                        else gia_tri
                    )
                )
        return bang

    @staticmethod
    def chuan_hoa_chuoi(
        bang: pd.DataFrame, cac_cot: list[str]
    ) -> tuple[pd.DataFrame, int]:
        """Gop khoang trang lien tiep va xoa khoang trang dau/cuoi."""
        so_thay_doi = 0
        for cot in cac_cot:
            if cot not in bang.columns:
                continue
            truoc = bang[cot].copy()
            sau = truoc.map(
                lambda gia_tri: (
                    re.sub(r"\s+", " ", gia_tri).strip()
                    if isinstance(gia_tri, str)
                    else gia_tri
                )
            )
            khac_nhau = truoc.fillna("").astype(str) != sau.fillna("").astype(
                str
            )
            so_thay_doi += int(khac_nhau.sum())
            bang[cot] = sau
        return bang, so_thay_doi

    @staticmethod
    def chuan_hoa_ma_quoc_gia(bang: pd.DataFrame) -> tuple[pd.DataFrame, int]:
        """Chuyen ma quoc gia ISO-3 thanh chu in hoa va bo khoang trang."""
        if "ma_quoc_gia" not in bang.columns:
            return bang, 0
        truoc = bang["ma_quoc_gia"].copy()
        sau = truoc.astype("string").str.strip().str.upper()
        khac_nhau = truoc.fillna("").astype(str) != sau.fillna("").astype(str)
        so_thay_doi = int(khac_nhau.sum())
        bang["ma_quoc_gia"] = sau
        return bang, so_thay_doi

    @staticmethod
    def chuan_hoa_nam(bang: pd.DataFrame) -> tuple[pd.DataFrame, int]:
        """Chuyen cot nam sang so nguyen Int64, gia tri sai thanh thieu."""
        truoc = bang["nam"].copy()
        sau = pd.to_numeric(truoc, errors="coerce")
        gia_tri_sai = (truoc.notna() & sau.isna()) | (
            sau.notna() & (sau % 1 != 0)
        )
        so_sai = int(gia_tri_sai.fillna(False).sum())
        sau = sau.where(sau % 1 == 0).astype("Int64")
        bang["nam"] = sau
        return bang, so_sai

    @staticmethod
    def chuan_hoa_chi_so(bang: pd.DataFrame) -> tuple[pd.DataFrame, int]:
        """Chuyen 3 cot chi so ve kieu so thuc float."""
        so_sai = 0
        for cot in CAC_CHI_SO:
            if cot not in bang.columns:
                continue
            truoc = bang[cot].copy()
            sau = pd.to_numeric(truoc, errors="coerce")
            gia_tri_sai = truoc.notna() & sau.isna()
            so_sai += int(gia_tri_sai.fillna(False).sum())
            bang[cot] = sau
        return bang, so_sai


class BoLamSach:
    """Dieu phoi toan bo cac buoc lam sach DataFrame (khong sua dau vao)."""

    def __init__(
        self, bo_chuan_hoa: BoChuanHoaDuLieu | None = None
    ) -> None:
        self.bo_chuan_hoa: BoChuanHoaDuLieu = (
            bo_chuan_hoa or BoChuanHoaDuLieu()
        )
        self._thong_ke: dict[str, int] = {
            ten: 0 for ten in CAC_KHOA_THONG_KE
        }
        self.ket_qua: pd.DataFrame = pd.DataFrame()

    @property
    def thong_ke(self) -> dict[str, int]:
        """Tra ve ban sao tu dien thong ke cua lan lam sach gan nhat."""
        return self._thong_ke.copy()

    def thuc_hien(self, df: pd.DataFrame) -> pd.DataFrame:
        """Lam sach DataFrame dau vao va tra ve bang sach moi.

        Tham so:
            df: Bang du lieu tho sau khi nap va hop nhat.

        Tra ve:
            Bang pandas.DataFrame sach, bat bien khi goi lap lai.

        Ngoai le:
            LoiLamSach: Khi bang rong, thieu cot bat buoc hoac cot toan NaN.
        """
        thoi_diem_dau = time.perf_counter()
        if not isinstance(df, pd.DataFrame):
            raise LoiLamSach("Du lieu dau vao phai la pandas.DataFrame.")

        so_dong_vao = len(df)
        logger.info(
            "Bat dau lam sach: %d dong, %d cot.", so_dong_vao, len(df.columns)
        )

        if df.empty:
            raise LoiLamSach("DataFrame dau vao rong, khong co ban ghi.")

        cac_cot_bat_buoc = ["ma_quoc_gia", "nam", *CAC_CHI_SO]
        cot_thieu = [cot for cot in cac_cot_bat_buoc if cot not in df.columns]
        if cot_thieu:
            raise LoiLamSach(
                thong_diep="DataFrame thieu cot bat buoc",
                cot=cot_thieu,
            )

        bang = df.copy(deep=True)
        thong_ke = {ten: 0 for ten in CAC_KHOA_THONG_KE}

        # 1. Dem va chuan hoa gia tri rong / thieu
        thong_ke["gia_tri_thieu"] = self.bo_chuan_hoa.dem_gia_tri_thieu(bang)
        bang = self.bo_chuan_hoa.chuan_hoa_gia_tri_rong(bang)

        # 2. Chuan hoa ma quoc gia va cac cot danh muc dang chu
        bang, so_ma = self.bo_chuan_hoa.chuan_hoa_ma_quoc_gia(bang)
        cot_chu_khac = [c for c in CAC_COT_CHU if c != "ma_quoc_gia"]
        bang, so_chu = self.bo_chuan_hoa.chuan_hoa_chuoi(bang, cot_chu_khac)
        thong_ke["danh_muc_chuan_hoa"] = so_ma + so_chu

        # 3. Chuan hoa kieu du lieu cho nam va 3 chi so
        bang, so_sai_nam = self.bo_chuan_hoa.chuan_hoa_nam(bang)
        bang, so_sai_chi_so = self.bo_chuan_hoa.chuan_hoa_chi_so(bang)
        thong_ke["kieu_sai"] = so_sai_nam + so_sai_chi_so

        # Kiem tra cac cot bat buoc khong duoc toan gia tri thieu
        cot_toan_thieu = [
            cot for cot in CAC_COT_KIEM_TRA_TOAN_THIEU if bang[cot].isna().all()
        ]
        if cot_toan_thieu:
            raise LoiLamSach(
                thong_diep="DataFrame co cot bat buoc toan gia tri thieu",
                cot=cot_toan_thieu,
            )

        # 4. Loai dong thieu khoa (ma_quoc_gia, nam) va nam ngoai khoang cau hinh
        truoc_khoa = len(bang)
        bang = bang.dropna(subset=["ma_quoc_gia", "nam"])
        nam_dau, nam_cuoi = _doc_khoang_nam()
        bang = bang[(bang["nam"] >= nam_dau) & (bang["nam"] <= nam_cuoi)]
        so_loai_khoa = truoc_khoa - len(bang)

        # 5. Loai cac ma vung tong hop World Bank (khong khop danh muc ISO-3166)
        so_loai_vung = 0
        if "tieu_vung" in bang.columns:
            truoc_vung = len(bang)
            bang = bang[bang["tieu_vung"].notna()]
            so_loai_vung = truoc_vung - len(bang)

        # 6. Loai dong thieu dong thoi ca 3 chi so kinh te
        truoc_ca_ba = len(bang)
        bang = bang.dropna(subset=CAC_CHI_SO, how="all")
        so_loai_rong_3 = truoc_ca_ba - len(bang)

        if bang.empty:
            raise LoiLamSach(
                "Khong con ban ghi hop le sau khi loc khoa, ma vung va chi so."
            )

        # 7. Loai ban ghi trung theo (ma_quoc_gia, nam) va sap xep on dinh
        truoc_trung = len(bang)
        bang = bang.drop_duplicates(
            subset=["ma_quoc_gia", "nam"], keep="first"
        )
        thong_ke["ban_ghi_trung"] = truoc_trung - len(bang)

        bang = bang.sort_values(
            ["ma_quoc_gia", "nam"], kind="stable"
        ).reset_index(drop=True)

        bang.attrs["thong_ke_lam_sach"] = thong_ke.copy()
        self._thong_ke = thong_ke.copy()
        self.ket_qua = bang.copy()

        logger.info(
            "Hoan tat lam sach: %d -> %d dong (thieu khoa: %d, ma vung: %d, "
            "thieu ca 3 chi so: %d, trung: %d, thoi gian: %.4fs)",
            so_dong_vao,
            len(bang),
            so_loai_khoa,
            so_loai_vung,
            so_loai_rong_3,
            thong_ke["ban_ghi_trung"],
            time.perf_counter() - thoi_diem_dau,
        )
        return bang

    def __len__(self) -> int:
        """Tra ve so dong cua bang sach gan nhat."""
        return len(self.ket_qua)

    def __repr__(self) -> str:
        """Tra ve mo ta ngan gon trang thai bo lam sach."""
        return f"BoLamSach(so_dong={len(self)}, thong_ke={self._thong_ke})"


class BoThongKeLamSach:
    """Tong hop 4 chi so thong ke khuyet tat da phat hien va xu ly."""

    def tinh(self, truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
        """Tra ve tu dien gom dung 4 khoa thong ke lam sach."""
        if not isinstance(truoc, pd.DataFrame) or not isinstance(
            sau, pd.DataFrame
        ):
            raise LoiLamSach("Hai tham so truoc va sau phai la DataFrame.")
        thong_ke = sau.attrs.get("thong_ke_lam_sach")
        if isinstance(thong_ke, dict):
            return {
                ten: int(thong_ke.get(ten, 0)) for ten in CAC_KHOA_THONG_KE
            }
        return {ten: 0 for ten in CAC_KHOA_THONG_KE}


def lam_sach(df: pd.DataFrame) -> pd.DataFrame:
    """Lam sach DataFrame ma khong thay doi du lieu dau vao.

    Tham so:
        df: DataFrame du lieu tho dau vao.

    Tra ve:
        DataFrame moi sau khi chuan hoa, loc ma vung va loai trung.

    Ngoai le:
        LoiLamSach: Khi du lieu dau vao rong, thieu cot hoac cot toan NaN.
    """
    return BoLamSach().thuc_hien(df)


def thong_ke_lam_sach(
    truoc: pd.DataFrame, sau: pd.DataFrame
) -> dict[str, int]:
    """Tra ve tu dien 4 chi so thong ke khuyet tat lam sach.

    Tham so:
        truoc: DataFrame truoc khi lam sach.
        sau: DataFrame sau khi lam sach.

    Tra ve:
        Tu dien gom 4 khoa int: gia_tri_thieu, ban_ghi_trung,
        kieu_sai, danh_muc_chuan_hoa.

    Ngoai le:
        LoiLamSach: Khi tham so khong phai pandas.DataFrame.
    """
    return BoThongKeLamSach().tinh(truoc, sau)


__all__ = [
    "LoiLamSach",
    "BoChuanHoaDuLieu",
    "BoLamSach",
    "BoThongKeLamSach",
    "lam_sach",
    "thong_ke_lam_sach",
]
