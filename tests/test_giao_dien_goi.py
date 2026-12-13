from __future__ import annotations
import importlib
import inspect
import sys
from pathlib import Path
from typing import get_type_hints
import pandas as pd
import pytest


# Them thu muc src de pytest chay duoc tu thu muc goc cua du an
THU_MUC_GOC = Path(__file__).resolve().parents[1]
DUONG_DAN_SRC = THU_MUC_GOC / "src"

if str(DUONG_DAN_SRC) not in sys.path:
    sys.path.insert(0, str(DUONG_DAN_SRC))


# Nap package can kiem tra
goi = importlib.import_module("dich_chuyen_lao_dong")


# Danh sach sau ham cong khai theo dung quy dinh do an
CAC_HAM_CONG_KHAI = [
    "nap_du_lieu",
    "lam_sach",
    "thong_ke_lam_sach",
    "tong_hop",
    "tra_loi_cau_hoi",
    "ve_bieu_do",
]


# Chu ky bat buoc cua tung ham cong khai
THONG_TIN_CHU_KY = {
    "nap_du_lieu": {
        "module": "nap",
        "tham_so": ("duong_dan",),
        "kieu_tham_so": (str | Path,),
        "kieu_tra_ve": pd.DataFrame
    },
    "lam_sach": {
        "module": "lam_sach",
        "tham_so": ("df",),
        "kieu_tham_so": (pd.DataFrame,),
        "kieu_tra_ve": pd.DataFrame
    },
    "thong_ke_lam_sach": {
        "module": "lam_sach",
        "tham_so": ("truoc", "sau"),
        "kieu_tham_so": (pd.DataFrame, pd.DataFrame),
        "kieu_tra_ve": dict[str, int]
    },
    "tong_hop": {
        "module": "phan_tich",
        "tham_so": ("df", "theo"),
        "kieu_tham_so": (pd.DataFrame, list[str]),
        "kieu_tra_ve": pd.DataFrame
    },
    "tra_loi_cau_hoi": {
        "module": "phan_tich",
        "tham_so": ("df",),
        "kieu_tham_so": (pd.DataFrame,),
        "kieu_tra_ve": dict[str, object]
    },
    "ve_bieu_do": {
        "module": "bieu_do",
        "tham_so": ("df", "thu_muc_ra"),
        "kieu_tham_so": (pd.DataFrame, str | Path),
        "kieu_tra_ve": list[Path]
    }
}


@pytest.mark.parametrize("ten_ham", CAC_HAM_CONG_KHAI, ids=CAC_HAM_CONG_KHAI)
def test_ham_cong_khai_duoc_xuat_khoi_goi(ten_ham):
    """Moi ham quy dinh phai ton tai va goi duoc tu package."""

    assert hasattr(goi, ten_ham)
    ham = getattr(goi, ten_ham)
    assert callable(ham)


def test_goi_cong_khai_du_sau_ham_va_dung_thu_tu():
    """Package phai xuat dung sau ham theo dung thu tu quy dinh."""

    assert isinstance(goi.__all__, list)
    assert goi.__all__ == CAC_HAM_CONG_KHAI


@pytest.mark.parametrize("ten_ham", CAC_HAM_CONG_KHAI, ids=CAC_HAM_CONG_KHAI)
def test_ham_cong_khai_duoc_xuat_tu_dung_module(ten_ham):
    """Moi ham cong khai phai duoc lay tu module chuc nang tuong ung."""

    thong_tin = THONG_TIN_CHU_KY[ten_ham]
    module = importlib.import_module(f"dich_chuyen_lao_dong.{thong_tin['module']}")

    ham_trong_goi = getattr(goi, ten_ham)
    ham_trong_module = getattr(module, ten_ham)
    assert ham_trong_goi is ham_trong_module


@pytest.mark.parametrize("ten_ham", CAC_HAM_CONG_KHAI, ids=CAC_HAM_CONG_KHAI)
def test_ham_cong_khai_co_dung_ten_va_thu_tu_tham_so(ten_ham):
    """Kiem tra ten, thu tu va loai tham so cua ham cong khai."""

    ham = getattr(goi, ten_ham)
    thong_tin = THONG_TIN_CHU_KY[ten_ham]

    chu_ky = inspect.signature(ham)
    assert tuple(chu_ky.parameters) == thong_tin["tham_so"]

    for tham_so in chu_ky.parameters.values():
        assert (tham_so.kind is inspect.Parameter.POSITIONAL_OR_KEYWORD)
        assert tham_so.default is inspect.Parameter.empty


@pytest.mark.parametrize("ten_ham", CAC_HAM_CONG_KHAI, ids=CAC_HAM_CONG_KHAI)
def test_ham_cong_khai_co_dung_kieu_tham_so_va_tra_ve(ten_ham):
    """Kiem tra type hints cua tham so va gia tri tra ve."""

    ham = getattr(goi, ten_ham)
    thong_tin = THONG_TIN_CHU_KY[ten_ham]

    goi_y_kieu = get_type_hints(ham)
    kieu_tham_so_thuc_te = tuple(goi_y_kieu[ten] for ten in thong_tin["tham_so"])

    assert kieu_tham_so_thuc_te == thong_tin["kieu_tham_so"]
    assert goi_y_kieu["return"] == thong_tin["kieu_tra_ve"]


@pytest.mark.parametrize("ten_ham", CAC_HAM_CONG_KHAI, ids=CAC_HAM_CONG_KHAI)
def test_ham_cong_khai_co_docstring(ten_ham):
    """Moi ham cong khai phai co chuoi tai lieu mo ta."""

    ham = getattr(goi, ten_ham)

    assert inspect.getdoc(ham) is not None
    assert inspect.getdoc(ham).strip() != ""