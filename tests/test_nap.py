import json
import shutil
import sys
from pathlib import Path
import pandas as pd
import pytest
import requests

# Them src de co the chay pytest tu thu muc goc cua project.
THU_MUC_SRC = Path(__file__).resolve().parents[1] / "src"
if str(THU_MUC_SRC) not in sys.path:
    sys.path.insert(0, str(THU_MUC_SRC))

import dich_chuyen_lao_dong.nap as nap_module
from dich_chuyen_lao_dong.nap import (
    BoNapApiWorldBank,
    LoiNapDuLieu,
    nap_du_lieu,
    tai_nguon_du_lieu,
)

CAC_CHI_SO_MAU = {
    "SL.SRV.EMPL.ZS": "viec_lam_dich_vu",
    "NV.MNF.TECH.ZS.UN": "cong_nghe_che_tao",
    "NY.GDP.PCAP.KD.ZG": "tang_truong_gdp_binh_quan",
}

TEN_TEP_ISO = "quoc_gia_khu_vuc.csv"

CAC_COT_ISO_NGUON = [
    "alpha-3",
    "name",
    "region",
    "sub-region",
    "intermediate-region",
]

TIEU_DE_ISO = ",".join(CAC_COT_ISO_NGUON) + "\n"


def tao_cache_toi_thieu(thu_muc_goc: Path, du_lieu_theo_chi_so: dict | None = None,
    bo_qua: set[str] | None = None, cac_dong_iso: list[dict] | None = None) -> Path:
    """Tao cache World Bank va ISO nho phuc vu kiem thu."""
    thu_muc_raw = thu_muc_goc / "data" / "raw"
    thu_muc_external = thu_muc_goc / "data" / "external"

    thu_muc_raw.mkdir(parents=True, exist_ok=True)
    thu_muc_external.mkdir(parents=True, exist_ok=True)

    du_lieu_theo_chi_so = du_lieu_theo_chi_so or {}
    bo_qua = bo_qua or set()

    for ma_chi_so in CAC_CHI_SO_MAU:
        if ma_chi_so in bo_qua:
            continue

        tep_json = thu_muc_raw / f"{ma_chi_so}.json"
        tep_json.write_text(
            json.dumps(du_lieu_theo_chi_so.get(ma_chi_so, []), ensure_ascii=False), encoding="utf-8"
        )

    tep_iso = thu_muc_external / TEN_TEP_ISO

    if cac_dong_iso:
        pd.DataFrame(cac_dong_iso, columns=CAC_COT_ISO_NGUON).to_csv(tep_iso, index=False, encoding="utf-8")
    else:
        tep_iso.write_text(TIEU_DE_ISO, encoding="utf-8")

    return thu_muc_goc

@pytest.fixture
def thu_muc_cache(tmp_path):
    """Sao chep du lieu mau vao cache tam."""
    thu_muc_mau = Path(__file__).parent / "du_lieu_mau"
    thu_muc_raw = tmp_path / "data" / "raw"
    thu_muc_external = tmp_path / "data" / "external"

    thu_muc_raw.mkdir(parents=True)
    thu_muc_external.mkdir(parents=True)

    for ma_chi_so in CAC_CHI_SO_MAU:
        tep_mau = thu_muc_mau / f"{ma_chi_so}.json"
        assert tep_mau.is_file(), f"Thieu tep du lieu mau: {tep_mau}"
        shutil.copyfile(tep_mau, thu_muc_raw / tep_mau.name)

    tep_iso_mau = thu_muc_mau / TEN_TEP_ISO
    assert tep_iso_mau.is_file(), f"Thieu tep du lieu mau: {tep_iso_mau}"
    shutil.copyfile(tep_iso_mau, thu_muc_external / tep_iso_mau.name)

    return tmp_path


def doc_ban_ghi_theo_khoa(thu_muc_cache: Path, ma_chi_so: str) -> dict[tuple[str, int], dict]:
    """Doc JSON va tao ban do khoa quoc gia-nam."""
    tep = thu_muc_cache / "data" / "raw" / f"{ma_chi_so}.json"
    du_lieu = json.loads(tep.read_text(encoding="utf-8"))
    ket_qua = {}

    for ban_ghi in du_lieu:
        ma_quoc_gia = ban_ghi.get("countryiso3code")
        nam = pd.to_numeric(ban_ghi.get("date"), errors="coerce")
        if ma_quoc_gia is None or pd.isna(nam):
            continue
        ma_quoc_gia = str(ma_quoc_gia).strip().upper()
        if not ma_quoc_gia:
            continue
        khoa = (ma_quoc_gia, int(nam))
        ket_qua.setdefault(khoa, ban_ghi)

    return ket_qua


def so_sanh_gia_tri(ket_qua, gia_tri_mong_doi):
    """So sanh gia tri so va chap nhan gia tri thieu."""
    gia_tri_mong_doi = pd.to_numeric(gia_tri_mong_doi, errors="coerce")
    if pd.isna(gia_tri_mong_doi):
        assert pd.isna(ket_qua)
    else:
        assert ket_qua == pytest.approx(float(gia_tri_mong_doi))

# Kiem thu nap va ghep du lieu

def test_nap_du_lieu_ghep_du_lieu_mau(thu_muc_cache):
    """Ghep dung cac chi so tu du lieu mau."""
    bang = nap_du_lieu(thu_muc_cache)
    cac_ban_ghi = {
        ma_chi_so: doc_ban_ghi_theo_khoa(thu_muc_cache, ma_chi_so)
        for ma_chi_so in CAC_CHI_SO_MAU
    }

    tap_khoa_mong_doi = set().union(*(set(ban_do) for ban_do in cac_ban_ghi.values()))
    tap_khoa_thuc_te = set(
        zip(bang["countryiso3code"].astype(str),bang["nam"].astype(int))
    )

    assert not bang.empty
    assert tap_khoa_thuc_te == tap_khoa_mong_doi
    assert not bang.duplicated(["countryiso3code", "nam"]).any()

    assert {
        "countryiso3code",
        "nam",
        "ma_quoc_gia_wb",
        "ten_quoc_gia_wb",
        "ten_quoc_gia_iso",
        "region",
        "sub-region",
        "intermediate-region",
        *CAC_CHI_SO_MAU.values(),
    }.issubset(bang.columns)

    bang_theo_khoa = bang.set_index(["countryiso3code", "nam"])

    for khoa in tap_khoa_mong_doi:
        for ma_chi_so, ten_cot in CAC_CHI_SO_MAU.items():
            ban_ghi = cac_ban_ghi[ma_chi_so].get(khoa)
            gia_tri = None if ban_ghi is None else ban_ghi.get("value")
            so_sanh_gia_tri(bang_theo_khoa.loc[khoa, ten_cot], gia_tri)


def test_nap_du_lieu_ghep_outer_va_noi_iso_bang_left_join(tmp_path):
    """Giu khoa khac nhau giua cac chi so va noi thong tin ISO."""
    du_lieu = {
        "SL.SRV.EMPL.ZS": [
            {"countryiso3code": "VNM", "date": "2020", "value": 70.5},
            {"countryiso3code": "USA", "date": "2020", "value": 60.0}
        ],
        "NV.MNF.TECH.ZS.UN": [
            {"countryiso3code": "VNM", "date": "2020", "value": 12.5},
            {"countryiso3code": "CAN", "date": "2021", "value": 14.0}
        ],
        "NY.GDP.PCAP.KD.ZG": [
            {"countryiso3code": "USA", "date": "2020", "value": 2.8}
        ]
    }

    cac_dong_iso = [
        {
            "alpha-3": "VNM",
            "name": "Viet Nam",
            "region": "Asia",
            "sub-region": "South-eastern Asia",
            "intermediate-region": ""
        },
        {
            "alpha-3": "USA",
            "name": "United States",
            "region": "Americas",
            "sub-region": "Northern America",
            "intermediate-region": ""
        }
    ]

    tao_cache_toi_thieu(tmp_path, du_lieu_theo_chi_so=du_lieu, cac_dong_iso=cac_dong_iso)
    bang = nap_du_lieu(tmp_path)
    tap_khoa = set(
        zip(bang["countryiso3code"], bang["nam"].astype(int))
    )

    assert tap_khoa == {
        ("VNM", 2020),
        ("USA", 2020),
        ("CAN", 2021),
    }

    dong_vnm = bang.loc[(bang["countryiso3code"] == "VNM") & (bang["nam"] == 2020)].iloc[0]
    assert dong_vnm["viec_lam_dich_vu"] == pytest.approx(70.5)
    assert dong_vnm["cong_nghe_che_tao"] == pytest.approx(12.5)
    assert pd.isna(dong_vnm["tang_truong_gdp_binh_quan"])
    assert dong_vnm["ten_quoc_gia_iso"] == "Viet Nam"

    dong_can = bang.loc[(bang["countryiso3code"] == "CAN") & (bang["nam"] == 2021)].iloc[0]

    assert pd.isna(dong_can["viec_lam_dich_vu"])
    assert dong_can["cong_nghe_che_tao"] == pytest.approx(14.0)
    assert pd.isna(dong_can["ten_quoc_gia_iso"])


def test_nap_du_lieu_bang_rong(tmp_path):
    """Bang rong van co day du cac cot dau ra."""
    tao_cache_toi_thieu(tmp_path)

    bang = nap_du_lieu(tmp_path)

    assert bang.empty
    assert {
        "countryiso3code",
        "nam",
        "ma_quoc_gia_wb",
        "ten_quoc_gia_wb",
        "ten_quoc_gia_iso",
        "region",
        "sub-region",
        "intermediate-region",
        *CAC_CHI_SO_MAU.values(),
    }.issubset(bang.columns)


def test_nap_du_lieu_thieu_tep_chi_so_bao_loi(tmp_path):
    """Thieu tep chi so thi phat sinh LoiNapDuLieu."""
    tao_cache_toi_thieu(tmp_path, bo_qua={"SL.SRV.EMPL.ZS"})
    with pytest.raises(LoiNapDuLieu):
        nap_du_lieu(tmp_path)

# Kiem thu tai va cache nguon du lieu

class PhanHoiGia:
    """Phan hoi HTTP gia lap."""

    def __init__(self, noi_dung_json=None, noi_dung_bytes=b""):
        self.noi_dung_json = noi_dung_json
        self.content = noi_dung_bytes

    def raise_for_status(self):
        return None

    def json(self):
        return self.noi_dung_json


def test_tai_nguon_du_lieu_tai_va_dung_lai_cache(tmp_path, monkeypatch):
    """Tai du lieu lan dau va su dung lai cache o lan sau."""
    noi_dung_csv = (
        b"alpha-3,name,region,sub-region,intermediate-region\n"
        b"VNM,Viet Nam,Asia,South-eastern Asia,\n"
    )

    cac_luot_goi = []

    def http_gia_lap(url, params=None, timeout=None):
        cac_luot_goi.append((url, params, timeout))
        if "/indicator/" in url:
            return PhanHoiGia([{"pages": 1}, []])

        return PhanHoiGia(noi_dung_bytes=noi_dung_csv)

    monkeypatch.setattr(nap_module.requests, "get", http_gia_lap)
    cac_tep_lan_dau = tai_nguon_du_lieu(tmp_path)

    assert len(cac_luot_goi) == 4
    assert len(cac_tep_lan_dau) == 4
    assert all(tep.is_file() and tep.stat().st_size > 0 for tep in cac_tep_lan_dau)

    assert all(
        json.loads(tep.read_text(encoding="utf-8")) == []
        for tep in cac_tep_lan_dau[:3]
    )

    cac_tep_lan_sau = tai_nguon_du_lieu(tmp_path)

    assert cac_tep_lan_sau == cac_tep_lan_dau
    assert len(cac_luot_goi) == 4


def test_bo_nap_api_world_bank_phan_trang_va_thu_lai_khi_loi(tmp_path, monkeypatch):
    """Thu lai khi loi ket noi va doc du cac trang World Bank."""
    tep_cache = tmp_path / "raw" / "chi_so.json"
    bo_nap = BoNapApiWorldBank("SL.SRV.EMPL.ZS", tep_cache)

    cac_trang_da_goi = []

    cac_ban_ghi = [
        {"countryiso3code": "VNM", "date": "2020", "value": 70.5},
        {"countryiso3code": "USA", "date": "2020", "value": 60.0},
    ]

    def http_gia_lap(url, params=None, timeout=None):
        trang = params["page"]
        cac_trang_da_goi.append(trang)

        if len(cac_trang_da_goi) == 1:
            raise requests.ConnectionError("Loi ket noi gia lap")

        return PhanHoiGia(
            [{"pages": 2}, [cac_ban_ghi[trang - 1]]]
        )

    monkeypatch.setattr(nap_module.requests, "get", http_gia_lap)
    monkeypatch.setattr(nap_module.time, "sleep", lambda *_: None)

    tep_ket_qua = bo_nap.tai_ve()
    du_lieu = json.loads(tep_ket_qua.read_text(encoding="utf-8"))

    assert tep_ket_qua == tep_cache
    assert cac_trang_da_goi == [1, 1, 2]
    assert du_lieu == cac_ban_ghi
