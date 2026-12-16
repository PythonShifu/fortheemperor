"""Bo kiem thu don vi cho bieu_do.py (xuat 3 PNG >= 150 dpi va ca bien)."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import pytest
from PIL import Image

THU_MUC_GOC = Path(__file__).resolve().parent.parent
THU_MUC_SRC = THU_MUC_GOC / "src"
if str(THU_MUC_SRC) not in sys.path:
    sys.path.insert(0, str(THU_MUC_SRC))

from dich_chuyen_lao_dong.bieu_do import BoVeBieuDo, ve_bieu_do  # noqa: E402
from dich_chuyen_lao_dong.phan_tich import ThieuCotError  # noqa: E402


@pytest.fixture
def du_lieu() -> pd.DataFrame:
    tep_mau = Path(__file__).parent / "du_lieu_mau" / "mau_sach.csv"
    return pd.read_csv(tep_mau)


def test_xuat_ba_png_dat_dpi(du_lieu: pd.DataFrame, tmp_path: Path) -> None:
    cac_tep = ve_bieu_do(du_lieu, tmp_path / "hinh")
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
    ("cot", "gia_tri"),
    [
        ("che_tao_trung_binh", [48.0, 45.0]),
        ("gdp_trung_binh", [-3.0, 4.0]),
    ],
)
def test_duong_trung_binh_va_cac_nam_thieu(
    du_lieu: pd.DataFrame, cot: str, gia_tri: list[float]
) -> None:
    hinh = BoVeBieuDo(du_lieu)._ve_theo_nhom(cot, "Theo nhóm", "%")
    duong = {line.get_label(): line for line in hinh.axes[0].lines}
    assert set(duong) == {
        "Thấp (< 40%)",
        "Trung bình (40–60%)",
        "Cao (> 60%)",
    }
    nhom_giua = duong["Trung bình (40–60%)"]
    assert list(nhom_giua.get_xdata()) == [2020, 2021, 2022, 2023, 2024]
    y = nhom_giua.get_ydata()
    assert [y[0], y[-1]] == pytest.approx(gia_tri)
    assert pd.isna(y[1:-1]).all()


def test_doi_chieu_dung_nam_va_gia_tri_cot(du_lieu: pd.DataFrame) -> None:
    hinh = BoVeBieuDo(du_lieu)._ve_doi_chieu()
    assert "2024" in hinh.get_suptitle()
    che_tao, gdp = hinh.axes
    assert [cot.get_width() for cot in che_tao.patches] == pytest.approx(
        [44, 52, 67]
    )
    assert [cot.get_width() for cot in gdp.patches] == pytest.approx([6, 3, 2])


def test_doi_chieu_khi_thieu_viet_nam(du_lieu: pd.DataFrame) -> None:
    cac_nuoc_khac = du_lieu.loc[du_lieu["ma_quoc_gia"] != "VNM"]
    hinh = BoVeBieuDo(cac_nuoc_khac)._ve_doi_chieu()
    assert "Chưa có quan sát cho Việt Nam" in [
        chu.get_text() for chu in hinh.texts
    ]


def test_thieu_cot_khong_xuat_png(
    du_lieu: pd.DataFrame, tmp_path: Path
) -> None:
    with pytest.raises(ThieuCotError, match="tieu_vung"):
        ve_bieu_do(du_lieu.drop(columns="tieu_vung"), tmp_path)
    assert list(tmp_path.glob("*.png")) == []
