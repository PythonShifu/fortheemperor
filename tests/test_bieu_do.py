
from pathlib import Path

import pandas as pd
import pytest
from PIL import Image

from dich_chuyen_lao_dong.bieu_do import BoVeBieuDo, ve_bieu_do
from dich_chuyen_lao_dong.phan_tich import ThieuCotError


@pytest.fixture
def du_lieu():
    tep_mau = Path(__file__).parent / "du_lieu_mau" / "mau_sach.csv"
    return pd.read_csv(tep_mau)


def test_xuat_ba_png_dat_dpi(du_lieu, tmp_path):
    cac_tep = ve_bieu_do(du_lieu, tmp_path / "hinh", nguon="Dữ liệu giả lập")

    assert [tep.name for tep in cac_tep] == [
        "01_che_tao_theo_nhom.png",
        "02_tang_truong_gdp_theo_nhom.png",
        "03_doi_chieu_viet_nam.png",
    ]
    for tep in cac_tep:
        assert tep.parent == tmp_path / "hinh"
        with Image.open(tep) as hinh:
            assert hinh.format == "PNG"
            assert min(hinh.info["dpi"]) >= 150
            hinh.verify()


@pytest.mark.parametrize(
    ("cot", "gia_tri"), [
        ("che_tao_trung_binh", [48.0, 45.0]),
        ("gdp_trung_binh", [-3.0, 4.0]),
    ],
)
def test_duong_trung_binh_va_cac_nam_thieu(du_lieu, cot, gia_tri):
    hinh = BoVeBieuDo(du_lieu)._ve_theo_nhom(cot, "Theo nhóm", "%")
    duong = {line.get_label(): line for line in hinh.axes[0].lines}
    assert set(duong) == {"Thấp (< 40%)", "Trung bình (40–60%)", "Cao (> 60%)"}
    nhom_giua = duong["Trung bình (40–60%)"]
    assert list(nhom_giua.get_xdata()) == [2020, 2021, 2022, 2023, 2024]
    y = nhom_giua.get_ydata()
    assert [y[0], y[-1]] == pytest.approx(gia_tri)
    assert pd.isna(y[1:-1]).all()


def test_doi_chieu_dung_nam_va_gia_tri_cot(du_lieu):
    hinh = BoVeBieuDo(du_lieu)._ve_doi_chieu()
    assert "2024" in hinh.get_suptitle()
    che_tao, gdp = hinh.axes
    # Thứ tự cột là Việt Nam, trung bình Đông Nam Á (trừ Việt Nam), trung bình Đông Á.
    assert [cot.get_width() for cot in che_tao.patches] == pytest.approx([44, 52, 67])
    assert [cot.get_width() for cot in gdp.patches] == pytest.approx([6, 3, 2])


def test_doi_chieu_khi_thieu_viet_nam(du_lieu):
    cac_nuoc_khac = du_lieu.loc[du_lieu["ma_iso3"] != "VNM"]
    hinh = BoVeBieuDo(cac_nuoc_khac)._ve_doi_chieu()
    assert "Chưa có quan sát cho Việt Nam" in [chu.get_text() for chu in hinh.texts]


def test_thieu_cot_khong_xuat_png(du_lieu, tmp_path):
    with pytest.raises(ThieuCotError, match="tieu_vung"):
        ve_bieu_do(du_lieu.drop(columns="tieu_vung"), tmp_path)
    assert list(tmp_path.glob("*.png")) == []
