import importlib
import json
import shutil
import sys
from pathlib import Path
import pandas as pd
import pytest
from pandas.testing import assert_frame_equal


# Them src de co the chay pytest tu thu muc goc cua du an.
THU_MUC_GOC = Path(__file__).resolve().parents[1]
DUONG_DAN_SRC = THU_MUC_GOC / "src"
if str(DUONG_DAN_SRC) not in sys.path:
    sys.path.insert(0, str(DUONG_DAN_SRC))

nap_module = importlib.import_module("dich_chuyen_lao_dong.nap")
lam_sach_module = importlib.import_module("dich_chuyen_lao_dong.lam_sach")

nap_du_lieu = nap_module.nap_du_lieu
LoiLamSach = lam_sach_module.LoiLamSach
lam_sach = lam_sach_module.lam_sach
thong_ke_lam_sach = lam_sach_module.thong_ke_lam_sach


CAC_TEP_MAU = {
    "SL.SRV.EMPL.ZS.json": Path("data/raw/SL.SRV.EMPL.ZS.json"),
    "NV.MNF.TECH.ZS.UN.json": Path("data/raw/NV.MNF.TECH.ZS.UN.json"),
    "NY.GDP.PCAP.KD.ZG.json": Path("data/raw/NY.GDP.PCAP.KD.ZG.json"),
    "quoc_gia_khu_vuc.csv": Path("data/external/quoc_gia_khu_vuc.csv"),
}


@pytest.fixture
def thu_muc_du_lieu_mau(tmp_path):
    """Sao chep du lieu mau vao thu muc tam, khong dung data/ that."""

    thu_muc_mau = Path(__file__).resolve().parent / "du_lieu_mau"
    for ten_tep in CAC_TEP_MAU:
        tep_mau = thu_muc_mau / ten_tep
        assert tep_mau.is_file(), f"Thieu tep du lieu mau: {tep_mau}"
        assert tep_mau.stat().st_size < 100 * 1024, (f"Tep mau vuot qua 100 KB: {tep_mau}")

    for ten_tep, duong_dan_tuong_ung in CAC_TEP_MAU.items():
        tep_dich = tmp_path / duong_dan_tuong_ung
        tep_dich.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(thu_muc_mau / ten_tep, tep_dich)

    return tmp_path


@pytest.fixture
def bang_du_lieu_mau(thu_muc_du_lieu_mau):
    """Nap bang du lieu tu cac tep mau co san, khong truy cap mang."""

    return nap_du_lieu(thu_muc_du_lieu_mau)


def test_lam_sach_du_lieu_mau(bang_du_lieu_mau):
    """Lam sach thanh cong du lieu da ghep tu cac tep mau."""

    ket_qua = lam_sach(bang_du_lieu_mau)

    assert isinstance(ket_qua, pd.DataFrame)
    assert not ket_qua.empty
    assert {"countryiso3code", "nam"}.issubset(ket_qua.columns)
    assert ket_qua[["countryiso3code", "nam"]].notna().all().all()
    assert not ket_qua.duplicated(subset=["countryiso3code", "nam"]).any()
    assert ket_qua["countryiso3code"].str.isupper().all()

    khoa = list(zip(ket_qua["countryiso3code"], ket_qua["nam"]))
    assert khoa == sorted(khoa)


def test_lam_sach_bang_rong_bao_loi():
    """Bang rong khong co cot khoa phat sinh LoiLamSach."""

    with pytest.raises(LoiLamSach):
        lam_sach(pd.DataFrame())


def test_lam_sach_thieu_cot_bat_buoc_bao_loi():
    """Bang thieu cot nam phat sinh LoiLamSach."""

    bang = pd.DataFrame({"countryiso3code": ["AFE"]})
    with pytest.raises(LoiLamSach):
        lam_sach(bang)


def test_lam_sach_cot_toan_gia_tri_thieu_bao_loi(bang_du_lieu_mau):
    """Cot chi so khong co gia tri nao phat sinh LoiLamSach."""

    bang = bang_du_lieu_mau.dropna(subset=["countryiso3code", "nam"]).head(5).copy(deep=True)
    bang["viec_lam_dich_vu"] = pd.NA

    with pytest.raises(LoiLamSach):
        lam_sach(bang)


def test_lam_sach_loai_dong_thieu_khoa_va_ban_ghi_trung(bang_du_lieu_mau):
    """Loai dong thieu khoa va chi giu mot ban ghi tren moi cap khoa."""

    dong_mau = bang_du_lieu_mau.dropna(subset=["countryiso3code", "nam"]).iloc[[0]].copy()

    dong_thieu_ma = dong_mau.copy()
    dong_thieu_ma.loc[:, "countryiso3code"] = pd.NA

    dong_thieu_nam = dong_mau.copy()
    dong_thieu_nam.loc[:, "nam"] = pd.NA

    bang = pd.concat([dong_mau, dong_thieu_ma, dong_thieu_nam, dong_mau], ignore_index=True)
    ket_qua = lam_sach(bang)

    assert len(ket_qua) == 1
    assert not ket_qua.duplicated(subset=["countryiso3code", "nam"]).any()


def test_lam_sach_khong_thay_doi_dau_vao_va_on_dinh(bang_du_lieu_mau):
    """Khong sua bang dau vao va goi lap lai cho cung ket qua."""

    ban_sao = bang_du_lieu_mau.copy(deep=True)

    ket_qua_lan_mot = lam_sach(bang_du_lieu_mau)
    ket_qua_lan_hai = lam_sach(bang_du_lieu_mau)

    assert_frame_equal(bang_du_lieu_mau, ban_sao)
    assert_frame_equal(ket_qua_lan_mot, ket_qua_lan_hai)


def test_thong_ke_lam_sach_khop_voi_dap_so_tinh_tay():
    """Thong ke tren du lieu JSON mau nho khop voi dap so tinh tay."""

    tep_json = (Path(__file__).resolve().parent / "du_lieu_mau" / "SL.SRV.EMPL.ZS.json")
    with tep_json.open("r", encoding="utf-8") as tep:
        cac_dong = json.load(tep)

    cac_dong_co_gia_tri = [dong for dong in cac_dong if dong.get("value") is not None]
    dong_1 = cac_dong_co_gia_tri[0]
    dong_2 = next(
        dong for dong in cac_dong_co_gia_tri[1:]
        if (dong.get("countryiso3code"), dong.get("date")) != (dong_1.get("countryiso3code"), dong_1.get("date"))
    )

    ma_1 = dong_1["countryiso3code"]
    nam_1 = dong_1["date"]
    gia_tri_1 = dong_1["value"]
    ten_1 = dong_1["country"]["value"]

    ma_2 = dong_2["countryiso3code"]
    nam_2 = dong_2["date"]
    ten_2 = dong_2["country"]["value"]

    bang = pd.DataFrame([
        {
            "countryiso3code": f" {ma_1.lower()} ",
            "nam": str(nam_1),
            "viec_lam_dich_vu": str(gia_tri_1),
            "ten_quoc_gia_wb": f"  {ten_1}  ",
        },
        {
            "countryiso3code": ma_1,
            "nam": str(nam_1),
            "viec_lam_dich_vu": "khong_phai_so",
            "ten_quoc_gia_wb": ten_1,
        },
        {
            "countryiso3code": ma_2,
            "nam": str(nam_2),
            "viec_lam_dich_vu": None,
            "ten_quoc_gia_wb": ten_2,
        },
        {
            "countryiso3code": None,
            "nam": "khong_ro",
            "viec_lam_dich_vu": "5",
            "ten_quoc_gia_wb": ten_1,
        },
    ])

    ket_qua = lam_sach(bang)
    thong_ke = thong_ke_lam_sach(bang, ket_qua)

    assert thong_ke == {
        "gia_tri_thieu": 2,
        "ban_ghi_trung": 1,
        "kieu_sai": 2,
        "danh_muc_chuan_hoa": 2,
    }
    assert all(type(gia_tri) is int for gia_tri in thong_ke.values())


def test_thong_ke_lam_sach_bang_chua_co_thong_ke_tra_ve_bon_so_khong():
    """Bang chua co thong ke lam sach tra ve bon gia tri mac dinh bang khong."""

    bang_truoc = pd.DataFrame({"nam": [2020]})
    bang_sau = pd.DataFrame({"nam": [2020]})

    assert thong_ke_lam_sach(bang_truoc, bang_sau) == {
        "gia_tri_thieu": 0,
        "ban_ghi_trung": 0,
        "kieu_sai": 0,
        "danh_muc_chuan_hoa": 0,
    }


def test_thong_ke_lam_sach_tham_so_khong_phai_dataframe_bao_loi():
    """Tham so khong phai DataFrame phat sinh LoiLamSach."""

    with pytest.raises(LoiLamSach):
        thong_ke_lam_sach([], pd.DataFrame())
