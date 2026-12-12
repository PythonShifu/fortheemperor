from __future__ import annotations
from abc import ABC, abstractmethod
import json
import logging
from pathlib import Path
import time
import pandas as pd
import requests


logger = logging.getLogger(__name__)

THU_MUC_RAW = Path("data/raw")
THU_MUC_EXTERNAL = Path("data/external")
KHOANG_NAM = "2000:2024"
SO_DONG_MOI_TRANG = 500
SO_LAN_THU_TOI_DA = 3

CAC_CHI_SO_WORLD_BANK = {
    "SL.SRV.EMPL.ZS": "viec_lam_dich_vu",
    "NV.MNF.TECH.ZS.UN": "cong_nghe_che_tao",
    "NY.GDP.PCAP.KD.ZG": "tang_truong_gdp_binh_quan"
}

URL_WORLD_BANK = "https://api.worldbank.org/v2/country/all/indicator/{ma_chi_so}"
URL_ISO = (
    "https://raw.githubusercontent.com/lukes/"
    "ISO-3166-Countries-with-Regional-Codes/master/all/all.csv"
)
TEN_TEP_ISO = "quoc_gia_khu_vuc.csv"
KHOA_GHEP = ["countryiso3code", "nam"]
CAC_COT_ISO = [
    "ten_quoc_gia_iso",
    "region",
    "sub-region",
    "intermediate-region"
]


class LoiNapDuLieu(Exception):
    """Loi xay ra khi tai, doc hoac hop nhat du lieu."""


class BoNapDuLieu(ABC):
    """Lop truu tuong quy dinh cach tai mot nguon du lieu."""

    def __init__(self, duong_dan_luu: str | Path) -> None:
        """Khoi tao bo nap.

        Tham so:
            duong_dan_luu: Duong dan tep dung de luu cache.
        """
        self.duong_dan_luu = Path(duong_dan_luu)

    @property
    def co_cache(self) -> bool:
        """Kiem tra tep cache da ton tai va khong rong."""
        return (self.duong_dan_luu.is_file() and self.duong_dan_luu.stat().st_size > 0)

    def goi_http(self, url: str, tham_so: dict | None = None) -> requests.Response:
        """Gui request va thu lai neu gap loi.

        Tham so:
            url: Dia chi nguon du lieu.
            tham_so: Tham so gui kem request.

        Tra ve:
            Phan hoi HTTP thanh cong.

        Ngoai le:
            LoiNapDuLieu: Khi khong tai duoc du lieu.
        """
        for lan in range(SO_LAN_THU_TOI_DA):
            try:
                phan_hoi = requests.get(url, params=tham_so, timeout=30)
                phan_hoi.raise_for_status()
                return phan_hoi
            except requests.RequestException as loi:
                if lan == SO_LAN_THU_TOI_DA - 1:
                    raise LoiNapDuLieu(f"Khong tai duoc {url}: {loi}") from loi
                time.sleep(1)
        raise LoiNapDuLieu(f"Khong tai duoc {url}.")

    def __repr__(self) -> str:
        """Tra ve ten lop va duong dan cache."""
        return f"{self.__class__.__name__}({self.duong_dan_luu})"

    @abstractmethod
    def tai_ve(self) -> Path:
        """Tai nguon du lieu va luu vao tep cache."""
        raise NotImplementedError


class BoNapApiWorldBank(BoNapDuLieu):
    """Tai mot chi so World Bank qua REST API co phan trang."""

    def __init__(
        self, ma_chi_so: str, duong_dan_luu: str | Path) -> None:
        """Khoi tao bo nap cho mot chi so World Bank.

        Tham so:
            ma_chi_so: Ma chi so tren World Bank.
            duong_dan_luu: Duong dan tep JSON cache.
        """
        super().__init__(duong_dan_luu)
        self.ma_chi_so = ma_chi_so

    def tai_ve(self) -> Path:
        """Tai cac trang World Bank va luu ket qua vao JSON.

        Tra ve:
            Duong dan tep JSON cache.

        Ngoai le:
            LoiNapDuLieu: Khi API tra ve du lieu loi hoac khong luu duoc tep.
        """
        if self.co_cache:
            logger.info("Su dung cache World Bank: %s", self.duong_dan_luu)
            return self.duong_dan_luu

        logger.info("Bat dau tai chi so World Bank: %s", self.ma_chi_so)
        url = URL_WORLD_BANK.format(ma_chi_so=self.ma_chi_so)
        trang, tong_trang = 1, 1
        tat_ca_ban_ghi = []

        while trang <= tong_trang:
            phan_hoi = self.goi_http(url,{
                                "format": "json",
                                "per_page": SO_DONG_MOI_TRANG,
                                "page": trang,
                                "date": KHOANG_NAM
                            }    
                        )
            try:
                noi_dung = phan_hoi.json()
                if not isinstance(noi_dung, list) or len(noi_dung) < 2:
                    raise ValueError("Cau truc JSON khong hop le.")
                tong_trang = int(noi_dung[0]["pages"])
                tat_ca_ban_ghi.extend(noi_dung[1] or [])
            except (ValueError, TypeError, KeyError) as loi:
                raise LoiNapDuLieu(f"Du lieu World Bank khong hop le: {self.ma_chi_so}") from loi
            trang += 1

        try:
            self.duong_dan_luu.parent.mkdir(parents=True, exist_ok=True)
            with self.duong_dan_luu.open("w", encoding="utf-8") as tep:
                json.dump(tat_ca_ban_ghi, tep, ensure_ascii=False)
        except OSError as loi:
            raise LoiNapDuLieu(f"Khong luu duoc tep {self.duong_dan_luu}: {loi}") from loi
        logger.info("Da cache World Bank %s: %d dong", self.ma_chi_so, len(tat_ca_ban_ghi))

        return self.duong_dan_luu


class BoNapCsvKhuVuc(BoNapDuLieu):
    """Tai bang ma quoc gia va khu vuc ISO-3166."""

    def __init__(self, url: str, duong_dan_luu: str | Path) -> None:
        """Khoi tao bo nap CSV ISO.

        Tham so:
            url: Dia chi tep CSV.
            duong_dan_luu: Duong dan tep CSV cache.
        """
        super().__init__(duong_dan_luu)
        self.url = url

    def tai_ve(self) -> Path:
        """Tai tep CSV ISO va luu vao cache.

        Tra ve:
            Duong dan tep CSV cache.

        Ngoai le:
            LoiNapDuLieu: Khi khong tai hoac khong luu duoc tep.
        """
        if self.co_cache:
            logger.info("Su dung cache ISO: %s", self.duong_dan_luu)
            return self.duong_dan_luu

        logger.info("Bat dau tai bang ma quoc gia ISO")
        phan_hoi = self.goi_http(self.url)
        try:
            self.duong_dan_luu.parent.mkdir(parents=True, exist_ok=True)
            self.duong_dan_luu.write_bytes(phan_hoi.content)
        except OSError as loi:
            raise LoiNapDuLieu(f"Khong luu duoc tep {self.duong_dan_luu}: {loi}") from loi
        logger.info("Da cache bang ISO: %d byte", len(phan_hoi.content))

        return self.duong_dan_luu


class BoHopNhatDuLieu:
    """Doc cache va merge cac chi so World Bank voi bang ISO."""

    def __init__(self, thu_muc_goc: str | Path) -> None:
        """Khoi tao bo hop nhat.

        Tham so:
            thu_muc_goc: Thu muc goc chua data/raw va data/external.
        """
        self.thu_muc_goc = Path(thu_muc_goc).resolve()
        self.ket_qua = pd.DataFrame()

    @staticmethod
    def doc_world_bank(tep: Path, ten_cot: str) -> pd.DataFrame:
        """Doc mot file JSON World Bank thanh DataFrame.

        Tham so:
            tep: Tep JSON can doc.
            ten_cot: Ten cot chua gia tri chi so.

        Tra ve:
            Bang gom ma quoc gia, nam, gia tri va ten quoc gia.

        Ngoai le:
            LoiNapDuLieu: Khi tep khong ton tai hoac khong doc duoc.
        """
        if not tep.is_file():
            raise LoiNapDuLieu(f"Khong tim thay tep: {tep}")
        try:
            with tep.open("r", encoding="utf-8") as file:
                du_lieu = json.load(file)
        except (OSError, json.JSONDecodeError) as loi:
            raise LoiNapDuLieu(f"Khong doc duoc tep {tep}: {loi}") from loi

        cac_cot_ket_qua = ["countryiso3code", "nam", ten_cot, "ma_quoc_gia_wb", "ten_quoc_gia_wb"]
        if not du_lieu:
            return pd.DataFrame(columns=cac_cot_ket_qua)

        bang = pd.json_normalize(du_lieu)
        for cot in ["countryiso3code", "date", "value", "country.id", "country.value"]:
            if cot not in bang.columns:
                bang[cot] = pd.NA

        bang = bang.rename(columns={
            "date": "nam",
            "value": ten_cot,
            "country.id": "ma_quoc_gia_wb",
            "country.value": "ten_quoc_gia_wb",
        })
        bang["countryiso3code"] = (bang["countryiso3code"].astype("string").str.strip().str.upper())
        bang["nam"] = pd.to_numeric(bang["nam"], errors="coerce").astype("Int64")
        bang[ten_cot] = pd.to_numeric(bang[ten_cot], errors="coerce")

        so_dong_vao = len(bang)
        thieu_khoa = int(bang[KHOA_GHEP].isna().any(axis=1).sum())
        bang = bang.dropna(subset=KHOA_GHEP)
        sau_khoa = len(bang)
        bang = bang.drop_duplicates(subset=KHOA_GHEP, keep="first")
        so_trung = sau_khoa - len(bang)
        logger.info("%s: vao %d dong, ra %d dong, loai %d dong (thieu khoa: %d, trung: %d)", tep.name,
            so_dong_vao, len(bang), so_dong_vao - len(bang), thieu_khoa, so_trung)
        
        return bang[cac_cot_ket_qua].copy()

    @staticmethod
    def doc_iso(tep: Path) -> pd.DataFrame:
        """Doc bang ma quoc gia va khu vuc ISO.

        Tham so:
            tep: Tep CSV ISO.

        Tra ve:
            Bang thong tin quoc gia theo ma alpha-3.

        Ngoai le:
            LoiNapDuLieu: Khi tep khong ton tai hoac khong doc duoc.
        """
        if not tep.is_file():
            raise LoiNapDuLieu(f"Khong tim thay tep: {tep}")
        try:
            bang = pd.read_csv(tep, encoding="utf-8-sig", dtype="string")
        except (OSError, pd.errors.ParserError, UnicodeError) as loi:
            raise LoiNapDuLieu(f"Khong doc duoc tep {tep}: {loi}") from loi

        bang = bang.rename(columns={
            "alpha-3": "countryiso3code",
            "name": "ten_quoc_gia_iso",
        })
        for cot in ["countryiso3code", *CAC_COT_ISO]:
            if cot not in bang.columns:
                bang[cot] = pd.NA
        bang = bang[["countryiso3code", *CAC_COT_ISO]].copy()
        bang["countryiso3code"] = (bang["countryiso3code"].astype("string").str.strip().str.upper())
        so_dong_vao = len(bang)
        bang = bang.dropna(subset=["countryiso3code"])
        sau_khoa = len(bang)
        bang = bang.drop_duplicates(subset=["countryiso3code"], keep="first")
        so_trung = sau_khoa - len(bang)
        logger.info( "Bang ISO: vao %d dong, ra %d dong, thieu khoa: %d, trung: %d",
            so_dong_vao, len(bang), so_dong_vao - sau_khoa, so_trung)
        
        return bang

    def nap_tat_ca(self) -> pd.DataFrame:
        """Doc cache, merge ba chi so va ghep thong tin ISO.

        Tra ve:
            DataFrame moi dong la mot quoc gia trong mot nam.

        Ngoai le:
            LoiNapDuLieu: Khi thieu tep cache hoac du lieu khong doc duoc.
        """
        logger.info("Bat dau doc cache va merge du lieu")
        thu_muc_raw = self.thu_muc_goc / THU_MUC_RAW
        cac_bang_quoc_gia = []
        bang_ghep = None

        for ma_chi_so, ten_cot in CAC_CHI_SO_WORLD_BANK.items():
            tep = thu_muc_raw / f"{ma_chi_so}.json"
            bang = self.doc_world_bank(tep, ten_cot)
            cac_bang_quoc_gia.append(bang[["countryiso3code", "ma_quoc_gia_wb", "ten_quoc_gia_wb"]])
            bang_chi_so = bang[KHOA_GHEP + [ten_cot]]
            if bang_ghep is None:
                bang_ghep = bang_chi_so
            else:
                bang_ghep = bang_ghep.merge(bang_chi_so, on=KHOA_GHEP, how="outer")

        if bang_ghep is None:
            bang_ghep = pd.DataFrame(columns=KHOA_GHEP)

        thong_tin_quoc_gia = pd.concat(
            [bang for bang in cac_bang_quoc_gia if not bang.empty],
            ignore_index=True,
        ) if any(not bang.empty for bang in cac_bang_quoc_gia) else pd.DataFrame(
            columns=["countryiso3code", "ma_quoc_gia_wb", "ten_quoc_gia_wb"]
        )

        if not thong_tin_quoc_gia.empty:
            thong_tin_quoc_gia = thong_tin_quoc_gia.drop_duplicates(subset=["countryiso3code"], keep="first")
            bang_ghep = bang_ghep.merge(thong_tin_quoc_gia, on="countryiso3code", how="left")
        else:
            bang_ghep["ma_quoc_gia_wb"] = pd.NA
            bang_ghep["ten_quoc_gia_wb"] = pd.NA

        bang_iso = self.doc_iso(self.thu_muc_goc / THU_MUC_EXTERNAL / TEN_TEP_ISO)
        if not bang_ghep.empty:
            bang_ghep = bang_ghep.merge(bang_iso, on="countryiso3code", how="left")
        else:
            for cot in CAC_COT_ISO:
                bang_ghep[cot] = pd.NA

        cac_cot = ["countryiso3code", "nam", "ma_quoc_gia_wb", "ten_quoc_gia_wb", *CAC_COT_ISO, *CAC_CHI_SO_WORLD_BANK.values()]
        for cot in cac_cot:
            if cot not in bang_ghep.columns:
                bang_ghep[cot] = pd.NA
        bang_ghep = bang_ghep[cac_cot]

        if not bang_ghep.empty:
            bang_ghep = bang_ghep.sort_values(KHOA_GHEP).reset_index(drop=True)

        self.ket_qua = bang_ghep
        logger.info("Merge hoan tat: %d dong", len(bang_ghep))
        return bang_ghep.copy()

    def __len__(self) -> int:
        """Tra ve so dong cua ket qua nap gan nhat."""
        return len(self.ket_qua)


class BoQuanLyNap:
    """Dieu phoi cac bo nap va bo hop nhat cua du an."""

    def __init__(self, duong_dan_goc: str | Path) -> None:
        """Khoi tao cac doi tuong nap va hop nhat.

        Tham so:
            duong_dan_goc: Thu muc goc cua project.
        """
        self.duong_dan_goc = Path(duong_dan_goc).resolve()
        thu_muc_raw = self.duong_dan_goc / THU_MUC_RAW
        thu_muc_external = self.duong_dan_goc / THU_MUC_EXTERNAL

        self.cac_bo_nap: list[BoNapDuLieu] = [
            BoNapApiWorldBank(ma, thu_muc_raw / f"{ma}.json")
            for ma in CAC_CHI_SO_WORLD_BANK
        ]
        self.cac_bo_nap.append(BoNapCsvKhuVuc(URL_ISO, thu_muc_external / TEN_TEP_ISO))
        self.bo_hop_nhat = BoHopNhatDuLieu(self.duong_dan_goc)

    def tai_tat_ca(self) -> list[Path]:
        """Tai cac nguon neu tep cache chua ton tai.

        Tra ve:
            Danh sach duong dan cac tep cache.
        """
        logger.info("Bat dau tai cac nguon du lieu")
        return [bo_nap.tai_ve() for bo_nap in self.cac_bo_nap]

    def nap_tat_ca(self) -> pd.DataFrame:
        """Doc cache va merge cac bang thanh mot DataFrame.

        Tra ve:
            DataFrame da merge World Bank va ISO.
        """
        return self.bo_hop_nhat.nap_tat_ca()


def tai_nguon_du_lieu(duong_dan: str | Path = ".") -> list[Path]:
    """Tai va cache ba chi so World Bank cung bang ma quoc gia ISO.

    Tham so:
        duong_dan: Thu muc goc cua project.

    Tra ve:
        Danh sach duong dan cac tep da tai hoac da co trong cache.

    Ngoai le:
        LoiNapDuLieu: Khi khong tai hoac khong luu duoc nguon du lieu.
    """
    return BoQuanLyNap(duong_dan).tai_tat_ca()


def nap_du_lieu(duong_dan: str | Path) -> pd.DataFrame:
    """Doc cache va merge du lieu World Bank voi bang quoc gia ISO.

    Tham so:
        duong_dan: Thu muc goc chua data/raw va data/external.

    Tra ve:
        DataFrame theo quoc gia va nam, kem cac chi so va thong tin khu vuc.

    Ngoai le:
        LoiNapDuLieu: Khi tep cache bi thieu hoac khong doc duoc.
    """
    return BoQuanLyNap(duong_dan).nap_tat_ca()
