"""Bo kiem thu don vi cho phan_tich.py tren bo mau sach 12 dong."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd
import pytest

THU_MUC_GOC = Path(__file__).resolve().parent.parent
THU_MUC_SRC = THU_MUC_GOC / "src"
if str(THU_MUC_SRC) not in sys.path:
    sys.path.insert(0, str(THU_MUC_SRC))

from dich_chuyen_lao_dong.phan_tich import (  # noqa: E402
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
    """Nap du lieu mau sach 12 dong tu tests/du_lieu_mau/mau_sach.csv."""
    return pd.read_csv(DUONG_DAN_MAU)


def test_tong_hop_binh_thuong(df_mau: pd.DataFrame) -> None:
    ket_qua = tong_hop(df_mau, theo=["tieu_vung"])
    assert len(ket_qua) == 3
    assert ket_qua["dich_vu_sum"].sum() == pytest.approx(649.5)

    theo_nam = tong_hop(df_mau, theo=["tieu_vung", "nam"]).set_index(
        ["tieu_vung", "nam"]
    )
    dong = theo_nam.loc[("South-eastern Asia", 2024)]
    assert dong["tang_truong_gdp_count"] == 3
    assert dong["tang_truong_gdp_mean"] == 4.0
    assert dong["tang_truong_gdp_median"] == 4.0


def test_tong_hop_thieu_cot_bat_buoc(df_mau: pd.DataFrame) -> None:
    with pytest.raises(ThieuCotError):
        tong_hop(df_mau, theo=["cot_khong_ton_tai"])


def test_tra_loi_cau_hoi_binh_thuong(df_mau: pd.DataFrame) -> None:
    ket_qua = tra_loi_cau_hoi(df_mau)
    assert ket_qua["so_ban_ghi_phan_tich"] == 12
    theo_nhom = pd.DataFrame(ket_qua["theo_nam_va_nhom"]).set_index(
        ["nam", "nhom_dich_vu"]
    )
    assert theo_nhom.loc[(2020, "thap"), "so_quoc_gia"] == 2
    assert theo_nhom.loc[(2020, "trung_binh"), "che_tao_trung_binh"] == 48.0
    assert theo_nhom.loc[(2024, "trung_binh"), "gdp_trung_binh"] == 4.0
    assert theo_nhom.loc[(2024, "cao"), "so_quoc_gia"] == 3
    assert ket_qua["chenh_lech_cao_tru_thap_theo_nam"] == [
        {"nam": 2020, "che_tao_trung_binh": 33.0, "gdp_trung_binh": 0.0},
        {"nam": 2024, "che_tao_trung_binh": 34.0, "gdp_trung_binh": -4.33},
    ]

    doi_chieu = pd.DataFrame(ket_qua["doi_chieu_viet_nam"]).set_index(
        ["nam", "tieu_vung"]
    )
    dong_nam_a = doi_chieu.loc[(2024, "South-eastern Asia")]
    assert dong_nam_a["nhom_dich_vu"] == "trung_binh"
    assert dong_nam_a["so_quoc_gia"] == 2
    assert dong_nam_a["chenh_lech_che_tao"] == -8.0
    assert dong_nam_a["che_tao_hang_viet_nam"] == 3
    assert dong_nam_a["gdp_hang_viet_nam"] == 1
    assert doi_chieu.loc[(2024, "Eastern Asia"), "chenh_lech_gdp"] == 4.0


def test_doi_chieu_viet_nam_dong_hang_va_thieu_du_lieu(
    df_mau: pd.DataFrame,
) -> None:
    df = df_mau.loc[~df_mau["tieu_vung"].eq("Eastern Asia")].copy()
    df.loc[
        df["ma_quoc_gia"].eq("MYS") & df["nam"].eq(2024), "tang_truong_gdp"
    ] = 6.0
    df.loc[df["ma_quoc_gia"].eq("THA"), "tang_truong_gdp"] = float("nan")
    df.loc[
        df["ma_quoc_gia"].eq("VNM") & df["nam"].eq(2020), "tang_truong_gdp"
    ] = float("nan")
    ket_qua = tra_loi_cau_hoi(df)
    doi_chieu = {
        (row["nam"], row["tieu_vung"]): row
        for row in ket_qua["doi_chieu_viet_nam"]
    }
    assert doi_chieu[(2024, "South-eastern Asia")]["gdp_hang_viet_nam"] == 1
    assert doi_chieu[(2020, "South-eastern Asia")]["gdp_hang_viet_nam"] is None
    assert doi_chieu[(2024, "Eastern Asia")]["so_quoc_gia"] == 0
    json.dumps(ket_qua, allow_nan=False)


def test_lay_bang_doi_chieu_va_nam_ngoai_giai_doan(
    df_mau: pd.DataFrame,
) -> None:
    df_them = pd.concat([df_mau, df_mau.iloc[[0]].assign(nam=2025)])
    bo_pt = BoPhanTichToanCau(df_them)
    bang = bo_pt.doi_chieu_viet_nam()
    assert bang["nam"].unique().tolist() == [2020, 2024]

    khong_vn = df_them.loc[df_them["ma_quoc_gia"] != "VNM"]
    assert BoPhanTichToanCau(khong_vn).doi_chieu_viet_nam().empty


@pytest.mark.parametrize(
    ("ty_trong", "nhom"),
    [
        (0, "thap"),
        (39.99, "thap"),
        (40, "trung_binh"),
        (60, "trung_binh"),
        (60.01, "cao"),
        (100, "cao"),
    ],
)
def test_phan_nhom_theo_ty_trong_dich_vu(
    df_mau: pd.DataFrame, ty_trong: float, nhom: str
) -> None:
    mot_dong = df_mau.iloc[[0]].assign(dich_vu=ty_trong)
    bang_nhom = tra_loi_cau_hoi(mot_dong)["theo_nam_va_nhom"]
    assert len(bang_nhom) == 1
    assert bang_nhom[0]["nhom_dich_vu"] == nhom


def test_ca_bien_bang_rong_trung_va_cot_toan_nan(
    df_mau: pd.DataFrame,
) -> None:
    with pytest.raises(DuLieuRongError):
        tra_loi_cau_hoi(pd.DataFrame())
    with pytest.raises(LoiDuAnError):
        tra_loi_cau_hoi(pd.concat([df_mau, df_mau.iloc[[0]]]))
    df_nan = df_mau.copy()
    df_nan["cn_che_tao"] = float("nan")
    with pytest.raises(CotToanGiaTriThieuError):
        tra_loi_cau_hoi(df_nan)


def test_bo_phan_tich_phuong_thuc_dac_biet(df_mau: pd.DataFrame) -> None:
    bo_pt = BoPhanTichToanCau(df_mau)
    assert len(bo_pt) == 12
    assert "so_dong=12" in repr(bo_pt)
    assert bo_pt["dich_vu"].sum() == pytest.approx(649.5)
    assert bo_pt.thong_ke_mo_ta()["dich_vu"]["trung_binh"] == 54.12
    with pytest.raises(ThieuCotError):
        _ = bo_pt["sai_ten_cot"]
