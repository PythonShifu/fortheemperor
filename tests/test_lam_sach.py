import shutil
import sys
from pathlib import Path
import pandas as pd
import pytest
from pandas.testing import assert_frame_equal


# Them src de pytest chay duoc tu thu muc goc cua project.
THU_MUC_GOC = Path(__file__).resolve().parents[1]
THU_MUC_SRC = THU_MUC_GOC / "src"

if str(THU_MUC_SRC) not in sys.path:
    sys.path.insert(0, str(THU_MUC_SRC))

from dich_chuyen_lao_dong.lam_sach import (LoiLamSach, lam_sach, thong_ke_lam_sach)
from dich_chuyen_lao_dong.nap import nap_du_lieu


THU_MUC_DU_LIEU_MAU = Path(__file__).resolve().parent / "du_lieu_mau"

CAC_TEP_MAU = {
    "SL.SRV.EMPL.ZS.json": THU_MUC_DU_LIEU_MAU / "SL.SRV.EMPL.ZS.json",
    "NV.MNF.TECH.ZS.UN.json": THU_MUC_DU_LIEU_MAU / "NV.MNF.TECH.ZS.UN.json",
    "NY.GDP.PCAP.KD.ZG.json": THU_MUC_DU_LIEU_MAU / "NY.GDP.PCAP.KD.ZG.json",
    "quoc_gia_khu_vuc.csv": THU_MUC_DU_LIEU_MAU / "quoc_gia_khu_vuc.csv"
}

CAC_CHI_SO_TEST = [
    "viec_lam_dich_vu",
    "cong_nghe_che_tao",
    "tang_truong_gdp_binh_quan",
]

CAC_COT_BAT_BUOC = [
    "countryiso3code",
    "nam",
    *CAC_CHI_SO_TEST
]

CAC_KHOA_THONG_KE = {
    "gia_tri_thieu",
    "ban_ghi_trung",
    "kieu_sai",
    "danh_muc_chuan_hoa",
}


@pytest.fixture
def bang_du_lieu_mau(tmp_path: Path) -> pd.DataFrame:
    """Nap du lieu tu cac tep mau trong tests/du_lieu_mau."""

    thu_muc_raw = tmp_path / "data" / "raw"
    thu_muc_external = tmp_path / "data" / "external"

    thu_muc_raw.mkdir(parents=True)
    thu_muc_external.mkdir(parents=True)

    for ten_tep in (
        "SL.SRV.EMPL.ZS.json",
        "NV.MNF.TECH.ZS.UN.json",
        "NY.GDP.PCAP.KD.ZG.json",
    ):
        shutil.copy2(CAC_TEP_MAU[ten_tep], thu_muc_raw / ten_tep)

    shutil.copy2(
        CAC_TEP_MAU["quoc_gia_khu_vuc.csv"],
        thu_muc_external / "quoc_gia_khu_vuc.csv",
    )

    return nap_du_lieu(tmp_path)


def test_lam_sach_du_lieu_mau(bang_du_lieu_mau: pd.DataFrame) -> None:
    """Kiem tra lam sach du lieu mau."""

    ket_qua = lam_sach(bang_du_lieu_mau)

    assert isinstance(ket_qua, pd.DataFrame)
    assert not ket_qua.empty
    assert set(CAC_COT_BAT_BUOC).issubset(ket_qua.columns)

    assert ket_qua["countryiso3code"].notna().all()
    assert ket_qua["nam"].notna().all()

    assert not ket_qua.duplicated(subset=["countryiso3code", "nam"]).any()

    for cot in CAC_CHI_SO_TEST:
        gia_tri_hop_le = pd.to_numeric(ket_qua[cot], errors="coerce").notna()
        assert gia_tri_hop_le.any(), f"{cot} khong co gia tri hop le"


def test_lam_sach_bang_rong_bao_loi() -> None:
    """Kiem tra bang rong."""

    with pytest.raises(LoiLamSach):
        lam_sach(pd.DataFrame())


@pytest.mark.parametrize("cot_bi_thieu", CAC_COT_BAT_BUOC)
def test_lam_sach_thieu_cot_bat_buoc_bao_loi(bang_du_lieu_mau: pd.DataFrame, cot_bi_thieu: str) -> None:
    """Kiem tra loi khi thieu cot bat buoc."""

    bang = bang_du_lieu_mau.drop(columns=[cot_bi_thieu])

    with pytest.raises(LoiLamSach):
        lam_sach(bang)


@pytest.mark.parametrize("cot", CAC_CHI_SO_TEST)
def test_lam_sach_chi_so_toan_gia_tri_thieu_bao_loi(bang_du_lieu_mau: pd.DataFrame, cot: str) -> None:
    """Kiem tra loi khi mot chi so khong co gia tri hop le."""

    bang = bang_du_lieu_mau.copy(deep=True)
    bang[cot] = pd.NA

    with pytest.raises(LoiLamSach):
        lam_sach(bang)


def test_lam_sach_loai_dong_thieu_khoa_va_ban_ghi_trung(bang_du_lieu_mau: pd.DataFrame) -> None:
    """Kiem tra loai dong thieu khoa va ban ghi trung."""

    dong_mau = bang_du_lieu_mau.dropna(subset=["countryiso3code", "nam"]).iloc[[0]].copy()

    dong_thieu_ma = dong_mau.copy()
    dong_thieu_ma["countryiso3code"] = pd.NA

    dong_thieu_nam = dong_mau.copy()
    dong_thieu_nam["nam"] = pd.NA

    bang = pd.concat([bang_du_lieu_mau, dong_thieu_ma, dong_thieu_nam, dong_mau], ignore_index=True)
    ket_qua = lam_sach(bang)

    bang_mong_doi = (
        bang_du_lieu_mau
        .dropna(subset=["countryiso3code", "nam"])
        .drop_duplicates(subset=["countryiso3code", "nam"], keep="first")
    )

    assert len(ket_qua) == len(bang_mong_doi)
    assert ket_qua["countryiso3code"].notna().all()
    assert ket_qua["nam"].notna().all()

    assert not ket_qua.duplicated(subset=["countryiso3code", "nam"]).any()


def test_lam_sach_khong_thay_doi_dau_vao_va_on_dinh(bang_du_lieu_mau: pd.DataFrame) -> None:
    """Kiem tra khong thay doi dau vao va ket qua on dinh."""

    ban_sao = bang_du_lieu_mau.copy(deep=True)

    ket_qua_lan_1 = lam_sach(bang_du_lieu_mau)
    ket_qua_lan_2 = lam_sach(bang_du_lieu_mau)

    assert_frame_equal(bang_du_lieu_mau, ban_sao)
    assert_frame_equal(ket_qua_lan_1, ket_qua_lan_2)


def test_thong_ke_lam_sach_khop_voi_dap_so_tinh_tay() -> None:
    """Kiem tra thong ke bang cach tinh tay."""

    bang = pd.DataFrame([
        {
            "countryiso3code": " vnm ",
            "nam": "2020",
            "ten_quoc_gia_wb": " Viet Nam ",
            "viec_lam_dich_vu": "20",
            "cong_nghe_che_tao": "10",
            "tang_truong_gdp_binh_quan": "2.5",
        },
        {
            "countryiso3code": "VNM",
            "nam": "2020",
            "ten_quoc_gia_wb": "Viet Nam",
            "viec_lam_dich_vu": "sai",
            "cong_nghe_che_tao": "10",
            "tang_truong_gdp_binh_quan": "2.5",
        },
        {
            "countryiso3code": None,
            "nam": "2021",
            "ten_quoc_gia_wb": "Viet Nam",
            "viec_lam_dich_vu": None,
            "cong_nghe_che_tao": "10",
            "tang_truong_gdp_binh_quan": "2.5",
        },
        {
            "countryiso3code": "USA",
            "nam": "khong_ro",
            "ten_quoc_gia_wb": "United States",
            "viec_lam_dich_vu": "30",
            "cong_nghe_che_tao": "10",
            "tang_truong_gdp_binh_quan": "2.5",
        },
    ])

    ket_qua = lam_sach(bang)
    thong_ke = thong_ke_lam_sach(bang, ket_qua)

    dap_so = {
        "gia_tri_thieu": 2,
        "ban_ghi_trung": 1,
        "kieu_sai": 2,
        "danh_muc_chuan_hoa": 2,
    }

    assert thong_ke == dap_so
    assert set(thong_ke) == CAC_KHOA_THONG_KE


def test_thong_ke_lam_sach_bang_chua_co_thong_ke_tra_ve_bon_so_khong() -> None:
    """Kiem tra bang chua co thong ke."""

    truoc = pd.DataFrame({"countryiso3code": ["VNM"], "nam": [2020]})
    sau = pd.DataFrame({"countryiso3code": ["VNM"], "nam": [2020]})

    thong_ke = thong_ke_lam_sach(truoc, sau)
    dap_so = {
        "gia_tri_thieu": 0,
        "ban_ghi_trung": 0,
        "kieu_sai": 0,
        "danh_muc_chuan_hoa": 0,
    }

    assert thong_ke == dap_so


def test_thong_ke_lam_sach_tham_so_khong_phai_dataframe_bao_loi() -> None:
    """Kiem tra loi khi tham so khong phai DataFrame."""

    with pytest.raises(LoiLamSach):
        thong_ke_lam_sach([], pd.DataFrame())