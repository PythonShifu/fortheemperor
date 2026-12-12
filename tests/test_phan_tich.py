import json
from pathlib import Path

import pandas as pd
import pytest

from dich_chuyen_lao_dong.phan_tich import (
    BoPhanTichToanCau,
    CotToanGiaTriThieuError,
    DuLieuRongError,
    LoiDuAnError,
    ThieuCotError,
    tong_hop,
    tra_loi_cau_hoi,
)

DUONG_DAN_MAU = Path(__file__).parent / "du_lieu_mau" / "mau_sach.csv"


@pytest.fixture
def df_mau() -> pd.DataFrame:
    """Nap du lieu mau sach tu thu muc du_lieu_mau."""
    return pd.read_csv(DUONG_DAN_MAU)


def test_tong_hop_binh_thuong(df_mau: pd.DataFrame) -> None:
    """Kiem thu ham tong_hop tren du lieu mau hop le."""
    ket_qua = tong_hop(df_mau, theo=["tieu_vung"])
    assert len(ket_qua) == 3
    assert ket_qua["ty_trong_lao_dong_dich_vu_sum"].sum() == pytest.approx(649.5)

    theo_nam = tong_hop(df_mau, theo=["tieu_vung", "nam"]).set_index(["tieu_vung", "nam"])
    dong = theo_nam.loc[("South-eastern Asia", 2024)]
    assert dong["tang_truong_gdp_binh_quan_count"] == 3
    assert dong["tang_truong_gdp_binh_quan_mean"] == 4.0
    assert dong["tang_truong_gdp_binh_quan_median"] == 4.0


def test_tong_hop_thieu_cot_bat_buoc(df_mau: pd.DataFrame) -> None:
    """Kiem thu ca bien thieu cot bat buoc khi tong hop."""
    with pytest.raises(ThieuCotError):
        tong_hop(df_mau, theo=["cot_khong_ton_tai"])


def test_tra_loi_cau_hoi_binh_thuong(df_mau: pd.DataFrame) -> None:
    """Kiem tra hai moc 40% va 60%, chenh lech nhom va doi chieu theo nam."""
    ket_qua = tra_loi_cau_hoi(df_mau)
    assert ket_qua["so_ban_ghi_phan_tich"] == 12
    theo_nhom = pd.DataFrame(ket_qua["theo_nam_va_nhom"]).set_index(
        ["nam", "nhom_lao_dong_dich_vu"]
    )
    assert theo_nhom.loc[(2020, "thap"), "so_quoc_gia"] == 2
    assert theo_nhom.loc[(2020, "trung_binh"), "che_tao_trung_binh"] == 48.0
    assert theo_nhom.loc[(2024, "trung_binh"), "gdp_trung_binh"] == 4.0
    assert theo_nhom.loc[(2024, "cao"), "so_quoc_gia"] == 3
    assert ket_qua["chenh_lech_cao_tru_thap_theo_nam"] == [
        {"nam": 2020, "che_tao_trung_binh": 33.0, "gdp_trung_binh": 0.0},
        {"nam": 2024, "che_tao_trung_binh": 34.0, "gdp_trung_binh": -4.33},
    ]
    theo_cap_nhom = pd.DataFrame(ket_qua["chenh_lech_giua_nhom_theo_nam"]).set_index(
        ["nam", "nhom_a", "nhom_b"]
    )
    assert len(theo_cap_nhom) == 6
    assert theo_cap_nhom.loc[(2020, "trung_binh", "thap"), "che_tao_trung_binh"] == 16.0
    assert theo_cap_nhom.loc[(2020, "cao", "trung_binh"), "gdp_trung_binh"] == 1.0

    doi_chieu = pd.DataFrame(ket_qua["doi_chieu_viet_nam"]).set_index(["nam", "tieu_vung"])
    assert len(doi_chieu) == 4
    dong_nam_a = doi_chieu.loc[(2024, "South-eastern Asia")]
    assert dong_nam_a["nhom_lao_dong_dich_vu"] == "trung_binh"
    assert dong_nam_a["so_quoc_gia"] == 2
    assert dong_nam_a["chenh_lech_che_tao"] == -8.0
    assert dong_nam_a["che_tao_hang_viet_nam"] == 3
    assert dong_nam_a["gdp_hang_viet_nam"] == 1
    assert doi_chieu.loc[(2024, "Eastern Asia"), "chenh_lech_gdp"] == 4.0


def test_doi_chieu_viet_nam_dong_hang_va_thieu_du_lieu(df_mau: pd.DataFrame) -> None:
    df_mau = df_mau.loc[~df_mau["tieu_vung"].eq("Eastern Asia")].copy()
    gdp = "tang_truong_gdp_binh_quan"
    df_mau.loc[df_mau["ma_iso3"].eq("MYS") & df_mau["nam"].eq(2024), gdp] = 6.0
    df_mau.loc[df_mau["ma_iso3"].eq("THA"), gdp] = float("nan")
    df_mau.loc[df_mau["ma_iso3"].eq("VNM") & df_mau["nam"].eq(2020), gdp] = float("nan")
    ket_qua = tra_loi_cau_hoi(df_mau)
    doi_chieu = {(row["nam"], row["tieu_vung"]): row for row in ket_qua["doi_chieu_viet_nam"]}

    dong_nam_a = doi_chieu[2024, "South-eastern Asia"]
    assert dong_nam_a["so_quoc_gia"] == 2
    assert dong_nam_a["gdp_so_quan_sat"] == 1
    assert dong_nam_a["gdp_hang_viet_nam"] == 1
    assert dong_nam_a["chenh_lech_gdp"] == 0.0
    assert doi_chieu[2020, "South-eastern Asia"]["gdp_hang_viet_nam"] is None

    dong_a = doi_chieu[2024, "Eastern Asia"]
    assert dong_a["so_quoc_gia"] == 0
    assert dong_a["gdp_so_quan_sat"] == 0
    assert dong_a["gdp_hang_viet_nam"] is None
    assert dong_a["gdp_trung_binh"] is None
    json.dumps(ket_qua, allow_nan=False)


def test_lay_bang_doi_chieu_viet_nam_truc_tiep(df_mau: pd.DataFrame) -> None:
    df_mau = pd.concat([df_mau, df_mau.iloc[[0]].assign(nam=2025)])
    bo_phan_tich = BoPhanTichToanCau(df_mau)
    bang = bo_phan_tich.doi_chieu_viet_nam()
    ban_ghi = tra_loi_cau_hoi(df_mau)["doi_chieu_viet_nam"]

    assert bang["nam"].unique().tolist() == [2020, 2024]
    assert set(bang["tieu_vung"]) == {"South-eastern Asia", "Eastern Asia"}
    assert bang.to_dict("records") == ban_ghi

    khong_co_viet_nam = df_mau.loc[df_mau["ma_iso3"] != "VNM"]
    bang_rong = BoPhanTichToanCau(khong_co_viet_nam).doi_chieu_viet_nam()
    assert bang_rong.empty
    assert bang_rong.columns.tolist() == bang.columns.tolist()


def test_tra_loi_cau_hoi_bo_qua_quan_sat_thieu_va_nam_ngoai_giai_doan(
    df_mau: pd.DataFrame,
) -> None:
    df_mau.loc[df_mau["ma_iso3"].eq("IND"), "tang_truong_gdp_binh_quan"] = float("nan")
    nam_ngoai_giai_doan = df_mau.iloc[[0]].assign(nam=2025)
    ket_qua = tra_loi_cau_hoi(pd.concat([df_mau, nam_ngoai_giai_doan]))

    assert ket_qua["so_ban_ghi_phan_tich"] == 12
    theo_nhom = pd.DataFrame(ket_qua["theo_nam_va_nhom"]).set_index(
        ["nam", "nhom_lao_dong_dich_vu"]
    )
    assert theo_nhom.loc[(2020, "thap"), "gdp_so_quan_sat"] == 1
    assert theo_nhom.loc[(2020, "thap"), "gdp_trung_binh"] == 2.5
    assert ket_qua["chenh_lech_cao_tru_thap_theo_nam"][1]["gdp_trung_binh"] is None


def test_tra_loi_cau_hoi_tu_choi_trung_quoc_gia_nam(df_mau: pd.DataFrame) -> None:
    with pytest.raises(LoiDuAnError, match="quoc gia va nam"):
        tra_loi_cau_hoi(pd.concat([df_mau, df_mau.iloc[[0]]]))


@pytest.mark.parametrize(
    ("ty_trong", "nhom"),
    [(0, "thap"), (39.99, "thap"), (40, "trung_binh"),
     (60, "trung_binh"), (60.01, "cao"), (100, "cao")],
)
def test_phan_nhom_theo_ty_trong_dich_vu(df_mau, ty_trong, nhom):
    """Kiểm tra từng phía của hai ngưỡng phân nhóm và hai đầu thang phần trăm."""
    mot_quoc_gia = df_mau.iloc[[0]].assign(ty_trong_lao_dong_dich_vu=ty_trong)
    bang_nhom = tra_loi_cau_hoi(mot_quoc_gia)["theo_nam_va_nhom"]
    assert len(bang_nhom) == 1
    assert bang_nhom[0]["nhom_lao_dong_dich_vu"] == nhom


def test_bo_phan_tich_bo_qua_cot_bo_sung_trong(df_mau: pd.DataFrame) -> None:
    df_mau["ma_trung_gian"] = pd.Series(pd.NA, index=df_mau.index, dtype="Int64")
    bo_pt = BoPhanTichToanCau(df_mau)
    assert "ma_trung_gian" not in bo_pt.thong_ke_mo_ta()
    assert bo_pt.tra_loi_cau_hoi_chinh()["so_ban_ghi_phan_tich"] == 12


def test_bo_phan_tich_tu_choi_ten_cot_trung(df_mau: pd.DataFrame) -> None:
    df_loi = pd.concat([df_mau, df_mau[["nam"]]], axis="columns")
    with pytest.raises(LoiDuAnError, match="Ten cot bi trung: nam"):
        BoPhanTichToanCau(df_loi)


def test_tra_loi_cau_hoi_bang_tong_quat() -> None:
    df = pd.DataFrame(
        {
            "danh_muc": ["Cong nghe", "Cong nghe", "Gia dung"],
            "doanh_thu": [15000, 42000, 28000],
        }
    )
    ket_qua = tra_loi_cau_hoi(df)
    assert ket_qua["nhom_cao_nhat"] == "Cong nghe"
    assert ket_qua["gia_tri_cao_nhat"] == 57000
    assert tong_hop(df, theo=["danh_muc"])["doanh_thu_sum"].sum() == 85000


def test_tra_loi_cau_hoi_bang_rong() -> None:
    """Kiem thu ca bien bang du lieu rong."""
    with pytest.raises(DuLieuRongError):
        tra_loi_cau_hoi(pd.DataFrame())


def test_tra_loi_cau_hoi_cot_toan_gia_tri_thieu(df_mau: pd.DataFrame) -> None:
    """Kiem thu ca bien cot du lieu chi chua gia tri NaN."""
    df_loi = df_mau.copy()
    df_loi["ty_trong_che_tao_cong_nghe"] = float("nan")
    with pytest.raises(CotToanGiaTriThieuError):
        tra_loi_cau_hoi(df_loi)


def test_bo_phan_tich_phuong_thuc_dac_biet(df_mau: pd.DataFrame) -> None:
    """Kiem thu cac phuong thuc dac biet __len__, __repr__ va __getitem__."""
    bo_pt = BoPhanTichToanCau(df_mau)
    assert len(bo_pt) == 12
    assert "so_dong=12" in repr(bo_pt)
    assert bo_pt["ty_trong_lao_dong_dich_vu"].sum() == pytest.approx(649.5)
    assert bo_pt.thong_ke_mo_ta()["ty_trong_lao_dong_dich_vu"]["trung_binh"] == 54.12
    with pytest.raises(ThieuCotError):
        _ = bo_pt["sai_ten_cot"]
