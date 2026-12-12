from __future__ import annotations
import logging
import re
import time
import pandas as pd

logger = logging.getLogger(__name__)

CAC_CHI_SO = [
    "viec_lam_dich_vu",
    "cong_nghe_che_tao",
    "tang_truong_gdp_binh_quan"
]

CAC_COT_CHU = [
    "countryiso3code",
    "ma_quoc_gia_wb",
    "ten_quoc_gia_wb",
    "ten_quoc_gia_iso",
    "region",
    "sub-region",
    "intermediate-region"
]

CAC_COT_KIEM_TRA_TOAN_THIEU = (
    "countryiso3code",
    "nam",
    "viec_lam_dich_vu"
)

CAC_KHOA_THONG_KE = (
    "gia_tri_thieu",
    "ban_ghi_trung",
    "kieu_sai",
    "danh_muc_chuan_hoa"
)

GIA_TRI_RONG = {"", "na", "n/a", "nan", "none", "null", "-", "--"}


class LoiLamSach(Exception):
    """Loi phat sinh trong qua trinh lam sach du lieu."""


class BoChuanHoaDuLieu:
    """Chuan hoa ma quoc gia, nam, chi so va cac cot dang chu."""

    @staticmethod
    def la_gia_tri_thieu(gia_tri: object) -> bool:
        """Kiem tra mot gia tri co duoc xem la thieu hay khong."""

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
        """Dem tong so o co gia tri thieu trong bang."""

        tong = 0
        for cot in bang.columns:
            tong += int(bang[cot].map(cls.la_gia_tri_thieu).sum())

        return tong

    @classmethod
    def chuan_hoa_gia_tri_rong(cls, bang: pd.DataFrame) -> pd.DataFrame:
        """Chuyen cac chuoi dai dien cho gia tri rong thanh pd.NA."""

        for cot in bang.columns:
            if (pd.api.types.is_object_dtype(bang[cot]) or pd.api.types.is_string_dtype(bang[cot])):
                bang[cot] = bang[cot].map(
                    lambda gia_tri: pd.NA if isinstance(gia_tri, str) and cls.la_gia_tri_thieu(gia_tri) else gia_tri
                )

        return bang

    @staticmethod
    def chuan_hoa_chuoi(bang: pd.DataFrame, cac_cot: list[str]) -> tuple[pd.DataFrame, int]:
        """Gop khoang trang lien tiep va xoa khoang trang dau/cuoi."""

        so_thay_doi = 0
        for cot in cac_cot:
            if cot not in bang.columns:
                continue
            truoc = bang[cot].copy()
            sau = truoc.map(
                lambda gia_tri: re.sub(r"\s+", " ", gia_tri).strip() if isinstance(gia_tri, str) else gia_tri
            )
            khac_nhau = (truoc.fillna("").astype(str) != sau.fillna("").astype(str))
            so_thay_doi += int(khac_nhau.sum())
            bang[cot] = sau

        return bang, so_thay_doi

    @staticmethod
    def chuan_hoa_ma_quoc_gia(bang: pd.DataFrame) -> tuple[pd.DataFrame, int]:
        """Chuyen ma quoc gia ISO3 thanh chu hoa va bo khoang trang."""

        if "countryiso3code" not in bang.columns:
            return bang, 0
        truoc = bang["countryiso3code"].copy()
        sau = (truoc.astype("string").str.strip().str.upper())
        khac_nhau = (truoc.fillna("").astype(str) != sau.fillna("").astype(str))

        so_thay_doi = int(khac_nhau.sum())
        bang["countryiso3code"] = sau

        return bang, so_thay_doi

    @staticmethod
    def chuan_hoa_nam(bang: pd.DataFrame) -> tuple[pd.DataFrame, int]:
        """Chuyen cot nam sang so nguyen, gia tri khong hop le thanh thieu."""

        truoc = bang["nam"].copy()
        sau = pd.to_numeric(truoc, errors="coerce")

        gia_tri_sai = ((truoc.notna() & sau.isna()) | (sau.notna() & (sau % 1 != 0)))
        so_sai = int(gia_tri_sai.fillna(False).sum())

        sau = sau.where(sau % 1 == 0).astype("Int64")
        bang["nam"] = sau

        return bang, so_sai

    @staticmethod
    def chuan_hoa_chi_so(bang: pd.DataFrame) -> tuple[pd.DataFrame, int]:
        """Chuyen cac cot chi so sang kieu so."""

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
    """Dieu phoi cac buoc lam sach DataFrame."""

    def __init__(self, bo_chuan_hoa: BoChuanHoaDuLieu | None = None) -> None:
        self.bo_chuan_hoa = bo_chuan_hoa or BoChuanHoaDuLieu()
        self._thong_ke = {ten: 0 for ten in CAC_KHOA_THONG_KE}
        self.ket_qua = pd.DataFrame()

    @property
    def thong_ke(self) -> dict[str, int]:
        """Tra ve thong ke cua lan lam sach gan nhat."""

        return self._thong_ke.copy()

    def thuc_hien(self, df: pd.DataFrame) -> pd.DataFrame:
        """Lam sach du lieu va tra ve DataFrame moi."""

        thoi_diem_bat_dau = time.perf_counter()
        if not isinstance(df, pd.DataFrame):
            logger.error("Lam sach that bai: dau vao khong phai DataFrame.")
            raise LoiLamSach("Du lieu dau vao phai la pandas.DataFrame.")

        so_dong_dau_vao = len(df)

        logger.info("Bat dau lam sach: %d dong, %d cot.", so_dong_dau_vao, len(df.columns))

        # Kiem tra bang rong
        if df.empty:
            logger.error("Lam sach that bai: DataFrame khong co ban ghi.")
            raise LoiLamSach("DataFrame khong co ban ghi.")

        # Kiem tra cac cot khoa bat buoc.
        cac_cot_bat_buoc = ["countryiso3code", "nam"]
        cot_bi_thieu = [cot for cot in cac_cot_bat_buoc if cot not in df.columns]

        if cot_bi_thieu:
            danh_sach_cot = ", ".join(cot_bi_thieu)
            logger.error("Lam sach that bai: thieu cot bat buoc %s.", danh_sach_cot)
            raise LoiLamSach("DataFrame thieu cot bat buoc: " + danh_sach_cot + ".")
        # Tao ban sao de khong thay doi DataFrame dau vao.
        bang = df.copy(deep=True)
        thong_ke = {ten: 0 for ten in CAC_KHOA_THONG_KE}

        # 1. Dem va chuan hoa gia tri thieu.
        thong_ke["gia_tri_thieu"] = (self.bo_chuan_hoa.dem_gia_tri_thieu(bang))
        bang = self.bo_chuan_hoa.chuan_hoa_gia_tri_rong(bang)

        # Chi kiem tra cac cot khoa va chi so chinh.
        # Cac cot thong tin ISO va chi so phu co the toan gia tri thieu.
        cac_cot_toan_thieu = [
            cot
            for cot in CAC_COT_KIEM_TRA_TOAN_THIEU if cot in bang.columns
            and bang[cot].map(self.bo_chuan_hoa.la_gia_tri_thieu).all()
        ]

        if cac_cot_toan_thieu:
            danh_sach_cot = ", ".join(cac_cot_toan_thieu)
            logger.error("Lam sach that bai: cac cot bat buoc toan gia tri thieu: %s.", danh_sach_cot)
            raise LoiLamSach("DataFrame co cot bat buoc toan gia tri thieu: " + danh_sach_cot + ".")

        # 2. Chuan hoa ma quoc gia va cac cot dang chu.
        bang, so_chuan_hoa_ma = (self.bo_chuan_hoa.chuan_hoa_ma_quoc_gia(bang))
        cac_cot_can_chuan_hoa = [cot for cot in CAC_COT_CHU if cot != "countryiso3code"]
        bang, so_chuan_hoa_chu = (self.bo_chuan_hoa.chuan_hoa_chuoi(bang, cac_cot_can_chuan_hoa))
        thong_ke["danh_muc_chuan_hoa"] = so_chuan_hoa_ma + so_chuan_hoa_chu

        # 3. Chuan hoa kieu du lieu.
        bang, so_sai_nam = (self.bo_chuan_hoa.chuan_hoa_nam(bang))
        bang, so_sai_chi_so = (self.bo_chuan_hoa.chuan_hoa_chi_so(bang))
        thong_ke["kieu_sai"] = (so_sai_nam + so_sai_chi_so)

        # 4. Loai bo cac dong thieu ma quoc gia hoac nam.
        so_dong_truoc_khi_loai_khoa = len(bang)
        bang = bang.dropna(subset=["countryiso3code", "nam"])

        so_dong_thieu_khoa = (so_dong_truoc_khi_loai_khoa - len(bang))
        if so_dong_thieu_khoa:
            logger.info("Loai %d dong do thieu ma quoc gia hoac nam.", so_dong_thieu_khoa)

        # Dam bao ket qua van con ban ghi hop le.
        if bang.empty:
            raise LoiLamSach("Khong con ban ghi hop le sau khi loai dong thieu khoa.")

        # 5. Loai bo ban ghi trung theo ma quoc gia va nam.
        so_dong_truoc_khi_xoa_trung = len(bang)

        bang = bang.drop_duplicates(subset=["countryiso3code", "nam"], keep="first",)

        thong_ke["ban_ghi_trung"] = (so_dong_truoc_khi_xoa_trung - len(bang))

        if thong_ke["ban_ghi_trung"]:
            logger.info("Loai %d ban ghi trung theo countryiso3code va nam.", thong_ke["ban_ghi_trung"])

        # 6. Sap xep ket qua theo khoa.
        bang = (bang.sort_values(["countryiso3code", "nam"], kind="stable").reset_index(drop=True))

        # Luu thong ke vao attrs de ham thong_ke_lam_sach su dung.
        bang.attrs["thong_ke_lam_sach"] = thong_ke.copy()

        self._thong_ke = thong_ke.copy()
        self.ket_qua = bang.copy()
        thoi_gian = time.perf_counter() - thoi_diem_bat_dau

        logger.info(
            "Hoan tat lam sach: %d -> %d dong; "
            "loai %d dong thieu khoa, %d dong trung; "
            "thoi gian %.4f giay.",
            so_dong_dau_vao,
            len(bang),
            so_dong_thieu_khoa,
            thong_ke["ban_ghi_trung"],
            thoi_gian,
        )

        return bang

    def __len__(self) -> int:
        """Tra ve so dong cua ket qua lam sach gan nhat."""

        return len(self.ket_qua)

    def __repr__(self) -> str:
        return (f"BoLamSach(so_dong={len(self)}, thong_ke={self._thong_ke})")


class BoThongKeLamSach:
    """Thong ke cac khuyet tat du lieu da xu ly."""

    def tinh(self, truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
        """Tra ve bon chi so thong ke lam sach."""

        if (not isinstance(truoc, pd.DataFrame) or not isinstance(sau, pd.DataFrame)):
            raise LoiLamSach("Hai tham so phai la pandas.DataFrame.")

        thong_ke = sau.attrs.get("thong_ke_lam_sach")
        if isinstance(thong_ke, dict):
            return {ten: int(thong_ke.get(ten, 0)) for ten in CAC_KHOA_THONG_KE}
        
        return {ten: 0 for ten in CAC_KHOA_THONG_KE}


def lam_sach(df: pd.DataFrame) -> pd.DataFrame:
    """Lam sach DataFrame ma khong thay doi du lieu dau vao.

    Tham so:
        df: DataFrame du lieu dau vao.

    Tra ve:
        DataFrame moi sau khi lam sach.

    Ngoai le:
        LoiLamSach: khi du lieu dau vao khong hop le.
    """

    return BoLamSach().thuc_hien(df)


def thong_ke_lam_sach(truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
    """Tra ve thong ke bon loai khuyet tat du lieu.

    Tham so:
        truoc: DataFrame truoc khi lam sach.
        sau: DataFrame sau khi lam sach.

    Tra ve:
        Tu dien gom bon chi so thong ke lam sach.

    Ngoai le:
        LoiLamSach: khi tham so khong phai pandas.DataFrame.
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