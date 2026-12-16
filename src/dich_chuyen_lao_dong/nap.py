"""Tai, doc bo dem va hop nhat du lieu World Bank API cung danh muc ISO-3166."""

from __future__ import annotations

import json
import logging
import time
from pathlib import Path
from typing import Any

import pandas as pd
import requests

from .cau_hinh import CauHinhDuAn, LoiCauHinhError
from .lop_co_so import BoNapDuLieu, LoiDuLieuError

logger = logging.getLogger(__name__)

THU_MUC_RAW = Path("data/raw")
THU_MUC_EXTERNAL = Path("data/external")
KHOANG_NAM = "2000:2024"
SO_DONG_MOI_TRANG = 500
SO_LAN_THU_TOI_DA = 3
TIMEOUT_MAC_DINH = 60

CAC_CHI_SO_WORLD_BANK: dict[str, str] = {
    "SL.SRV.EMPL.ZS": "dich_vu",
    "NV.MNF.TECH.ZS.UN": "cn_che_tao",
    "NY.GDP.PCAP.KD.ZG": "tang_truong_gdp",
}

URL_WORLD_BANK = (
    "https://api.worldbank.org/v2/country/all/indicator/{ma_chi_so}"
)
URL_ISO = (
    "https://raw.githubusercontent.com/lukes/"
    "ISO-3166-Countries-with-Regional-Codes/master/all/all.csv"
)
TEN_TEP_ISO = "quoc_gia_khu_vuc.csv"
KHOA_GHEP: list[str] = ["ma_quoc_gia", "nam"]
CAC_COT_ISO: list[str] = ["ten_quoc_gia", "chau_luc", "tieu_vung"]


class LoiNapDuLieu(LoiDuLieuError):
    """Ngoai le xay ra khi tai, doc hoac hop nhat du lieu nguon."""


def _doc_tham_so_nguon(
    cau_hinh: CauHinhDuAn | None = None,
) -> dict[str, Any]:
    """Doc tham so nguon tu CauHinhDuAn hoac dung gia tri mac dinh."""
    ch = cau_hinh
    if ch is None:
        tep_mac_dinh = Path("cau_hinh.yaml")
        if tep_mac_dinh.is_file():
            try:
                ch = CauHinhDuAn(tep_mac_dinh)
            except LoiCauHinhError:
                ch = None

    if ch is None:
        return {
            "thu_muc_raw": THU_MUC_RAW,
            "thu_muc_external": THU_MUC_EXTERNAL,
            "url_goc": "https://api.worldbank.org/v2/country/all/indicator",
            "khoang_nam": KHOANG_NAM,
            "per_page": SO_DONG_MOI_TRANG,
            "timeout": TIMEOUT_MAC_DINH,
            "so_lan_thu_lai": SO_LAN_THU_TOI_DA,
            "chi_so": dict(CAC_CHI_SO_WORLD_BANK),
            "url_iso": URL_ISO,
            "ten_tep_iso": TEN_TEP_ISO,
        }

    wb = ch.nguon_du_lieu["world_bank"]
    iso = ch.nguon_du_lieu["iso_3166"]
    chi_so_dao = {
        str(ma): str(ten_cot) for ten_cot, ma in wb["chi_so"].items()
    }
    tep_iso_rel = Path(iso["tep_cuc_bo"])
    return {
        "thu_muc_raw": Path(ch.duong_dan["thu_muc_raw"]),
        "thu_muc_external": Path(ch.duong_dan["thu_muc_external"]),
        "url_goc": str(wb["url_goc"]).rstrip("/"),
        "khoang_nam": f"{wb['nam_bat_dau']}:{wb['nam_ket_thuc']}",
        "per_page": int(wb.get("per_page", SO_DONG_MOI_TRANG)),
        "timeout": int(wb.get("timeout_giay", TIMEOUT_MAC_DINH)),
        "so_lan_thu_lai": int(wb.get("so_lan_thu_lai", SO_LAN_THU_TOI_DA)),
        "chi_so": chi_so_dao,
        "url_iso": str(iso["url"]),
        "ten_tep_iso": tep_iso_rel.name,
    }


def _goi_http_co_thu_lai(
    url: str,
    tham_so: dict[str, Any] | None = None,
    so_lan_thu: int = SO_LAN_THU_TOI_DA,
    timeout: int = TIMEOUT_MAC_DINH,
) -> requests.Response:
    """Gui yeu cau HTTP GET va tu dong thu lai khi gap loi mang."""
    so_luot = max(1, int(so_lan_thu))
    for lan in range(so_luot):
        try:
            phan_hoi = requests.get(url, params=tham_so, timeout=timeout)
            phan_hoi.raise_for_status()
            return phan_hoi
        except requests.RequestException as loi:
            if lan == so_luot - 1:
                raise LoiNapDuLieu(
                    thong_diep=f"Khong tai duoc {url}: {loi}",
                    tep=url,
                ) from loi
            time.sleep(1)
    raise LoiNapDuLieu(thong_diep=f"Khong tai duoc {url}", tep=url)


class BoNapApiWorldBank(BoNapDuLieu):
    """Bo nap mot chi so World Bank qua REST API co phan trang va cache."""

    def __init__(
        self,
        ma_chi_so: str,
        duong_dan_luu: str | Path,
        ten_cot: str = "",
        url_goc: str = "https://api.worldbank.org/v2/country/all/indicator",
        khoang_nam: str = KHOANG_NAM,
        per_page: int = SO_DONG_MOI_TRANG,
        so_lan_thu_lai: int = SO_LAN_THU_TOI_DA,
        timeout: int = TIMEOUT_MAC_DINH,
    ) -> None:
        super().__init__(duong_dan=duong_dan_luu, ten_nguon=ma_chi_so)
        self.ma_chi_so: str = ma_chi_so
        self.ten_cot: str = (
            ten_cot or CAC_CHI_SO_WORLD_BANK.get(ma_chi_so, ma_chi_so)
        )
        self.url_goc: str = url_goc.rstrip("/")
        self.khoang_nam: str = khoang_nam
        self.per_page: int = int(per_page)
        self.so_lan_thu_lai: int = int(so_lan_thu_lai)
        self.timeout: int = int(timeout)

    def tai_ve(self) -> Path:
        """Tai toan bo cac trang World Bank API va luu vao tep JSON cache.

        Tham so:
            Khong nhan tham so bo sung.

        Tra ve:
            Doi tuong Path cua tep JSON cache cuc bo.

        Ngoai le:
            LoiNapDuLieu: Khi API tra ve loi hoac khong luu duoc tep.
        """
        if self.co_cache:
            logger.info("Su dung cache World Bank: %s", self.duong_dan)
            return self.duong_dan

        logger.info("Bat dau tai chi so World Bank: %s", self.ma_chi_so)
        url = f"{self.url_goc}/{self.ma_chi_so}"
        trang, tong_trang = 1, 1
        tat_ca_ban_ghi: list[dict[str, Any]] = []

        while trang <= tong_trang:
            phan_hoi = _goi_http_co_thu_lai(
                url,
                tham_so={
                    "format": "json",
                    "per_page": self.per_page,
                    "page": trang,
                    "date": self.khoang_nam,
                },
                so_lan_thu=self.so_lan_thu_lai,
                timeout=self.timeout,
            )
            try:
                noi_dung = phan_hoi.json()
                if not isinstance(noi_dung, list) or len(noi_dung) < 2:
                    raise ValueError("Cau truc JSON khong hop le.")
                tong_trang = int(noi_dung[0]["pages"])
                tat_ca_ban_ghi.extend(noi_dung[1] or [])
            except (ValueError, TypeError, KeyError) as loi:
                raise LoiNapDuLieu(
                    thong_diep=(
                        f"Du lieu World Bank khong hop le: {self.ma_chi_so}"
                    ),
                    tep=self.duong_dan,
                ) from loi
            trang += 1

        try:
            self.duong_dan.parent.mkdir(parents=True, exist_ok=True)
            with self.duong_dan.open("w", encoding="utf-8") as tep:
                json.dump(tat_ca_ban_ghi, tep, ensure_ascii=False)
        except OSError as loi:
            raise LoiNapDuLieu(
                thong_diep=f"Khong luu duoc tep {self.duong_dan}: {loi}",
                tep=self.duong_dan,
            ) from loi

        logger.info(
            "Da cache World Bank %s: %d dong",
            self.ma_chi_so,
            len(tat_ca_ban_ghi),
        )
        return self.duong_dan

    def nap(self) -> pd.DataFrame:
        """Doc tep JSON cache thanh DataFrame chuan hoa khoa va gia tri.

        Tham so:
            Khong nhan tham so bo sung.

        Tra ve:
            Bang pandas.DataFrame cua chi so World Bank.

        Ngoai le:
            LoiNapDuLieu: Khi tep cache thieu hoac sai dinh dang JSON.
        """
        df = BoHopNhatDuLieu.doc_world_bank(self.duong_dan, self.ten_cot)
        self._so_dong_cuoi = len(df)
        return df


class BoNapCsvKhuVuc(BoNapDuLieu):
    """Bo nap bang danh muc ma quoc gia va phan vung dia ly ISO-3166."""

    def __init__(
        self,
        url: str,
        duong_dan_luu: str | Path,
        so_lan_thu_lai: int = SO_LAN_THU_TOI_DA,
        timeout: int = TIMEOUT_MAC_DINH,
    ) -> None:
        super().__init__(duong_dan=duong_dan_luu, ten_nguon="ISO-3166")
        self.url: str = url
        self.so_lan_thu_lai: int = int(so_lan_thu_lai)
        self.timeout: int = int(timeout)

    def tai_ve(self) -> Path:
        """Tai tep CSV ISO-3166 va luu vao bo dem cuc bo.

        Tham so:
            Khong nhan tham so bo sung.

        Tra ve:
            Doi tuong Path cua tep CSV ISO-3166 cuc bo.

        Ngoai le:
            LoiNapDuLieu: Khi khong tai hoac khong ghi duoc tep.
        """
        if self.co_cache:
            logger.info("Su dung cache ISO: %s", self.duong_dan)
            return self.duong_dan

        logger.info("Bat dau tai bang ma quoc gia ISO-3166")
        phan_hoi = _goi_http_co_thu_lai(
            self.url,
            so_lan_thu=self.so_lan_thu_lai,
            timeout=self.timeout,
        )
        try:
            self.duong_dan.parent.mkdir(parents=True, exist_ok=True)
            self.duong_dan.write_bytes(phan_hoi.content)
        except OSError as loi:
            raise LoiNapDuLieu(
                thong_diep=f"Khong luu duoc tep {self.duong_dan}: {loi}",
                tep=self.duong_dan,
            ) from loi

        logger.info("Da cache bang ISO: %d byte", len(phan_hoi.content))
        return self.duong_dan

    def nap(self) -> pd.DataFrame:
        """Doc tep CSV ISO-3166 cuc bo thanh DataFrame phan vung dia ly.

        Tham so:
            Khong nhan tham so bo sung.

        Tra ve:
            Bang pandas.DataFrame chua ma_quoc_gia, ten_quoc_gia, chau_luc, tieu_vung.

        Ngoai le:
            LoiNapDuLieu: Khi tep CSV thieu hoac loi cu phap.
        """
        df = BoHopNhatDuLieu.doc_iso(self.duong_dan)
        self._so_dong_cuoi = len(df)
        return df


class BoHopNhatDuLieu:
    """Doc cache va hop nhat 3 bang chi so World Bank voi bang ISO-3166."""

    def __init__(
        self,
        thu_muc_goc: str | Path,
        cau_hinh: CauHinhDuAn | None = None,
    ) -> None:
        self.thu_muc_goc: Path = Path(thu_muc_goc).resolve()
        self.tham_so: dict[str, Any] = _doc_tham_so_nguon(cau_hinh)
        self.ket_qua: pd.DataFrame = pd.DataFrame()

    @staticmethod
    def doc_world_bank(tep: Path, ten_cot: str) -> pd.DataFrame:
        """Doc mot tep JSON World Bank thanh DataFrame theo cot chuan.

        Tham so:
            tep: Duong dan tep JSON World Bank.
            ten_cot: Ten cot chuan cho gia tri chi so.

        Tra ve:
            DataFrame gom ma_quoc_gia, nam, ten_cot, ten_quoc_gia_wb.

        Ngoai le:
            LoiNapDuLieu: Khi tep khong ton tai hoac sai cu phap JSON.
        """
        if not tep.is_file():
            raise LoiNapDuLieu(
                thong_diep=f"Khong tim thay tep du lieu: {tep}",
                tep=tep,
            )
        try:
            with tep.open("r", encoding="utf-8-sig") as tep_doc:
                du_lieu = json.load(tep_doc)
        except (OSError, json.JSONDecodeError) as loi:
            raise LoiNapDuLieu(
                thong_diep=f"Khong doc duoc tep JSON {tep}: {loi}",
                tep=tep,
            ) from loi

        # Ho tro ca 2 dinh dang: danh sach ban ghi phang hoac [meta, records]
        if (
            isinstance(du_lieu, list)
            and len(du_lieu) == 2
            and isinstance(du_lieu[0], dict)
            and isinstance(du_lieu[1], list)
        ):
            du_lieu = du_lieu[1]

        cac_cot_ket_qua = ["ma_quoc_gia", "nam", ten_cot, "ten_quoc_gia_wb"]
        if not du_lieu:
            return pd.DataFrame(columns=cac_cot_ket_qua)

        bang = pd.json_normalize(du_lieu)
        for cot in ["countryiso3code", "date", "value", "country.value"]:
            if cot not in bang.columns:
                bang[cot] = pd.NA

        bang = bang.rename(
            columns={
                "countryiso3code": "ma_quoc_gia",
                "date": "nam",
                "value": ten_cot,
                "country.value": "ten_quoc_gia_wb",
            }
        )
        bang["ma_quoc_gia"] = (
            bang["ma_quoc_gia"].astype("string").str.strip().str.upper()
        )
        bang.loc[bang["ma_quoc_gia"] == "", "ma_quoc_gia"] = pd.NA
        bang["nam"] = pd.to_numeric(bang["nam"], errors="coerce").astype("Int64")
        bang[ten_cot] = pd.to_numeric(bang[ten_cot], errors="coerce")

        so_dong_vao = len(bang)
        thieu_khoa = int(bang[KHOA_GHEP].isna().any(axis=1).sum())
        bang = bang.dropna(subset=KHOA_GHEP)
        sau_khoa = len(bang)
        bang = bang.drop_duplicates(subset=KHOA_GHEP, keep="first")
        so_trung = sau_khoa - len(bang)
        logger.info(
            "%s: vao %d dong, ra %d dong, loai %d dong "
            "(thieu khoa: %d, trung: %d)",
            tep.name,
            so_dong_vao,
            len(bang),
            so_dong_vao - len(bang),
            thieu_khoa,
            so_trung,
        )
        return bang[cac_cot_ket_qua].copy()

    @staticmethod
    def doc_iso(tep: Path) -> pd.DataFrame:
        """Doc bang danh muc quoc gia va phan vung dia ly ISO-3166.

        Tham so:
            tep: Duong dan tep CSV ISO-3166.

        Tra ve:
            DataFrame gom ma_quoc_gia, ten_quoc_gia, chau_luc, tieu_vung.

        Ngoai le:
            LoiNapDuLieu: Khi tep CSV thieu hoac khong doc duoc.
        """
        if not tep.is_file():
            raise LoiNapDuLieu(
                thong_diep=f"Khong tim thay tep ISO-3166: {tep}",
                tep=tep,
            )
        try:
            bang = pd.read_csv(tep, encoding="utf-8-sig", dtype="string")
        except (OSError, pd.errors.ParserError, UnicodeError) as loi:
            raise LoiNapDuLieu(
                thong_diep=f"Khong doc duoc tep CSV {tep}: {loi}",
                tep=tep,
            ) from loi

        bang = bang.rename(
            columns={
                "alpha-3": "ma_quoc_gia",
                "name": "ten_quoc_gia",
                "region": "chau_luc",
                "sub-region": "tieu_vung",
            }
        )
        for cot in ["ma_quoc_gia", *CAC_COT_ISO]:
            if cot not in bang.columns:
                bang[cot] = pd.NA

        bang = bang[["ma_quoc_gia", *CAC_COT_ISO]].copy()
        bang["ma_quoc_gia"] = (
            bang["ma_quoc_gia"].astype("string").str.strip().str.upper()
        )
        bang.loc[bang["ma_quoc_gia"] == "", "ma_quoc_gia"] = pd.NA

        so_dong_vao = len(bang)
        bang = bang.dropna(subset=["ma_quoc_gia"])
        sau_khoa = len(bang)
        bang = bang.drop_duplicates(subset=["ma_quoc_gia"], keep="first")
        so_trung = sau_khoa - len(bang)
        logger.info(
            "Bang ISO-3166: vao %d dong, ra %d dong, thieu khoa: %d, trung: %d",
            so_dong_vao,
            len(bang),
            so_dong_vao - sau_khoa,
            so_trung,
        )
        return bang

    def nap_tat_ca(self) -> pd.DataFrame:
        """Doc 4 tep cache va ghep thanh mot bang duy nhat theo cot chuan.

        Tham so:
            Khong nhan tham so bo sung.

        Tra ve:
            DataFrame gom ma_quoc_gia, nam, ten_quoc_gia, chau_luc,
            tieu_vung va 3 chi so World Bank.

        Ngoai le:
            LoiNapDuLieu: Khi thieu tep cache hoac khong doc duoc.
        """
        logger.info("Bat dau doc cache va hop nhat 4 bang du lieu")
        thu_muc_raw = self.thu_muc_goc / self.tham_so["thu_muc_raw"]
        thu_muc_ext = self.thu_muc_goc / self.tham_so["thu_muc_external"]
        chi_so_map: dict[str, str] = self.tham_so["chi_so"]

        cac_bang_ten: list[pd.DataFrame] = []
        bang_ghep: pd.DataFrame | None = None

        for ma_chi_so, ten_cot in chi_so_map.items():
            tep = thu_muc_raw / f"{ma_chi_so}.json"
            bang = self.doc_world_bank(tep, ten_cot)
            cac_bang_ten.append(bang[["ma_quoc_gia", "ten_quoc_gia_wb"]])
            bang_chi_so = bang[KHOA_GHEP + [ten_cot]]
            if bang_ghep is None:
                bang_ghep = bang_chi_so
            else:
                bang_ghep = bang_ghep.merge(
                    bang_chi_so, on=KHOA_GHEP, how="outer"
                )

        if bang_ghep is None:
            bang_ghep = pd.DataFrame(columns=KHOA_GHEP)

        if any(not b.empty for b in cac_bang_ten):
            bang_ten_wb = pd.concat(
                [b for b in cac_bang_ten if not b.empty], ignore_index=True
            ).drop_duplicates(subset=["ma_quoc_gia"], keep="first")
            bang_ghep = bang_ghep.merge(
                bang_ten_wb, on="ma_quoc_gia", how="left"
            )
        else:
            bang_ghep["ten_quoc_gia_wb"] = pd.NA

        tep_iso = thu_muc_ext / self.tham_so["ten_tep_iso"]
        bang_iso = self.doc_iso(tep_iso)
        if not bang_ghep.empty:
            bang_ghep = bang_ghep.merge(bang_iso, on="ma_quoc_gia", how="left")
            bang_ghep["ten_quoc_gia"] = bang_ghep["ten_quoc_gia"].fillna(
                bang_ghep["ten_quoc_gia_wb"]
            )
        else:
            for cot in CAC_COT_ISO:
                bang_ghep[cot] = pd.NA

        cac_cot_ra = [
            "ma_quoc_gia",
            "nam",
            *CAC_COT_ISO,
            *chi_so_map.values(),
        ]
        for cot in cac_cot_ra:
            if cot not in bang_ghep.columns:
                bang_ghep[cot] = pd.NA
        bang_ghep = bang_ghep[cac_cot_ra]

        if not bang_ghep.empty:
            bang_ghep = bang_ghep.sort_values(KHOA_GHEP).reset_index(drop=True)

        self.ket_qua = bang_ghep
        logger.info("Hop nhat hoan tat: %d dong", len(bang_ghep))
        return bang_ghep.copy()

    def __len__(self) -> int:
        """Tra ve so dong cua lan hop nhat gan nhat."""
        return len(self.ket_qua)


class BoQuanLyNap:
    """Dieu phoi cac bo nap API/CSV va bo hop nhat du lieu cua du an."""

    def __init__(
        self,
        duong_dan_goc: str | Path,
        cau_hinh: CauHinhDuAn | None = None,
    ) -> None:
        self.duong_dan_goc: Path = Path(duong_dan_goc).resolve()
        self.tham_so: dict[str, Any] = _doc_tham_so_nguon(cau_hinh)
        thu_muc_raw = self.duong_dan_goc / self.tham_so["thu_muc_raw"]
        thu_muc_ext = self.duong_dan_goc / self.tham_so["thu_muc_external"]

        self.cac_bo_nap: list[BoNapDuLieu] = [
            BoNapApiWorldBank(
                ma_chi_so=ma,
                duong_dan_luu=thu_muc_raw / f"{ma}.json",
                ten_cot=ten_cot,
                url_goc=self.tham_so["url_goc"],
                khoang_nam=self.tham_so["khoang_nam"],
                per_page=self.tham_so["per_page"],
                so_lan_thu_lai=self.tham_so["so_lan_thu_lai"],
                timeout=self.tham_so["timeout"],
            )
            for ma, ten_cot in self.tham_so["chi_so"].items()
        ]
        self.cac_bo_nap.append(
            BoNapCsvKhuVuc(
                url=self.tham_so["url_iso"],
                duong_dan_luu=thu_muc_ext / self.tham_so["ten_tep_iso"],
                so_lan_thu_lai=self.tham_so["so_lan_thu_lai"],
                timeout=self.tham_so["timeout"],
            )
        )
        self.bo_hop_nhat = BoHopNhatDuLieu(self.duong_dan_goc, cau_hinh)

    def tai_tat_ca(self) -> list[Path]:
        """Tai cac nguon ve cache neu tep chua ton tai."""
        logger.info("Bat dau kiem tra va tai cac nguon du lieu")
        ket_qua: list[Path] = []
        for bo_nap in self.cac_bo_nap:
            if isinstance(bo_nap, (BoNapApiWorldBank, BoNapCsvKhuVuc)):
                ket_qua.append(bo_nap.tai_ve())
        return ket_qua

    def nap_tat_ca(self) -> pd.DataFrame:
        """Doc cache cuc bo va hop nhat 4 bang thanh mot DataFrame."""
        return self.bo_hop_nhat.nap_tat_ca()


def tai_nguon_du_lieu(duong_dan: str | Path = ".") -> list[Path]:
    """Tai va luu cache 3 chi so World Bank cung bang danh muc ISO-3166.

    Tham so:
        duong_dan: Thu muc goc du an chua data/raw va data/external.

    Tra ve:
        Danh sach duong dan 4 tep cache da tao hoac da ton tai.

    Ngoai le:
        LoiNapDuLieu: Khi khong tai hoac khong luu duoc du lieu.
    """
    return BoQuanLyNap(duong_dan).tai_tat_ca()


def nap_du_lieu(duong_dan: str | Path) -> pd.DataFrame:
    """Doc du lieu tu cache cuc bo va hop nhat thanh bang chuan (khong ghi tep).

    Tham so:
        duong_dan: Duong dan thu muc goc chua data/raw va data/external,
            hoac duong dan truc tiep toi mot tep CSV.

    Tra ve:
        DataFrame theo ma_quoc_gia va nam kem phan vung va 3 chi so.

    Ngoai le:
        LoiNapDuLieu: Khi tep cache bi thieu hoac khong doc duoc.
    """
    muc_tieu = Path(duong_dan)
    if muc_tieu.is_file() and muc_tieu.suffix.lower() == ".csv":
        try:
            return pd.read_csv(muc_tieu, encoding="utf-8-sig")
        except (OSError, pd.errors.ParserError, UnicodeError) as loi:
            raise LoiNapDuLieu(
                thong_diep=f"Khong doc duoc tep CSV {muc_tieu}: {loi}",
                tep=muc_tieu,
            ) from loi
    return BoQuanLyNap(muc_tieu).nap_tat_ca()


__all__ = [
    "LoiNapDuLieu",
    "BoNapApiWorldBank",
    "BoNapCsvKhuVuc",
    "BoHopNhatDuLieu",
    "BoQuanLyNap",
    "tai_nguon_du_lieu",
    "nap_du_lieu",
]
