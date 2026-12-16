"""Bo kiem thu cho lam_sach.py, thong_ke_lam_sach va kiem thu tich hop CLI."""

from __future__ import annotations

import json
import math
import shutil
import subprocess
import sys
from numbers import Real
from pathlib import Path

import pandas as pd
import pytest
from pandas.testing import assert_frame_equal

THU_MUC_GOC = Path(__file__).resolve().parent.parent
THU_MUC_SRC = THU_MUC_GOC / "src"
if str(THU_MUC_SRC) not in sys.path:
    sys.path.insert(0, str(THU_MUC_SRC))

from dich_chuyen_lao_dong.lam_sach import (  # noqa: E402
    LoiLamSach,
    lam_sach,
    thong_ke_lam_sach,
)
from dich_chuyen_lao_dong.lop_co_so import LoiDuLieuError  # noqa: E402
from dich_chuyen_lao_dong.nap import nap_du_lieu  # noqa: E402

THU_MUC_MAU = Path(__file__).resolve().parent / "du_lieu_mau"
CAC_CHI_SO_TEST = ["dich_vu", "cn_che_tao", "tang_truong_gdp"]
CAC_COT_BAT_BUOC = ["ma_quoc_gia", "nam", *CAC_CHI_SO_TEST]
CAC_KHOA_THONG_KE = {
    "gia_tri_thieu",
    "ban_ghi_trung",
    "kieu_sai",
    "danh_muc_chuan_hoa",
}
CAC_KHOA_TOM_TAT = {
    "nhom",
    "thanh_vien",
    "cau_hoi",
    "nguon_du_lieu",
    "so_dong_tho",
    "so_dong_sach",
    "thong_ke_lam_sach",
    "ket_qua",
    "hinh",
    "bang",
    "seed",
    "phien_ban_python",
    "thoi_gian_chay_giay",
}


@pytest.fixture
def bang_du_lieu_mau(tmp_path: Path) -> pd.DataFrame:
    """Nap du lieu mau tu tests/du_lieu_mau/ qua nap_du_lieu."""
    raw = tmp_path / "data" / "raw"
    ext = tmp_path / "data" / "external"
    raw.mkdir(parents=True)
    ext.mkdir(parents=True)
    for ten in (
        "SL.SRV.EMPL.ZS.json",
        "NV.MNF.TECH.ZS.UN.json",
        "NY.GDP.PCAP.KD.ZG.json",
    ):
        shutil.copy2(THU_MUC_MAU / ten, raw / ten)
    shutil.copy2(
        THU_MUC_MAU / "quoc_gia_khu_vuc.csv", ext / "quoc_gia_khu_vuc.csv"
    )
    return nap_du_lieu(tmp_path)


def test_lam_sach_du_lieu_mau_loai_ma_tong_hop(
    bang_du_lieu_mau: pd.DataFrame,
) -> None:
    assert issubclass(LoiLamSach, LoiDuLieuError)
    ket_qua = lam_sach(bang_du_lieu_mau)
    assert len(ket_qua) == 12
    assert "AFE" not in set(ket_qua["ma_quoc_gia"])
    assert not ket_qua.duplicated(subset=["ma_quoc_gia", "nam"]).any()


def test_lam_sach_ca_bien_bang_rong_thieu_cot_va_toan_nan(
    bang_du_lieu_mau: pd.DataFrame,
) -> None:
    with pytest.raises(LoiLamSach):
        lam_sach(pd.DataFrame())

    for cot in CAC_COT_BAT_BUOC:
        with pytest.raises(LoiLamSach):
            lam_sach(bang_du_lieu_mau.drop(columns=[cot]))

    for cot in CAC_CHI_SO_TEST:
        df_nan = bang_du_lieu_mau.copy(deep=True)
        df_nan[cot] = pd.NA
        with pytest.raises(LoiLamSach):
            lam_sach(df_nan)


def test_lam_sach_khong_thay_doi_dau_vao_va_bat_bien(
    bang_du_lieu_mau: pd.DataFrame,
) -> None:
    ban_sao = bang_du_lieu_mau.copy(deep=True)
    kq1 = lam_sach(bang_du_lieu_mau)
    kq2 = lam_sach(bang_du_lieu_mau)
    assert_frame_equal(bang_du_lieu_mau, ban_sao)
    assert_frame_equal(kq1, kq2)


def test_thong_ke_lam_sach_khop_dap_so_tinh_tay() -> None:
    bang = pd.DataFrame(
        [
            {
                "ma_quoc_gia": " vnm ",
                "nam": "2020",
                "ten_quoc_gia": " Viet Nam ",
                "tieu_vung": "South-eastern Asia",
                "dich_vu": "39.5",
                "cn_che_tao": "36.0",
                "tang_truong_gdp": "2.5",
            },
            {
                "ma_quoc_gia": "VNM",
                "nam": "2020",
                "ten_quoc_gia": "Viet Nam",
                "tieu_vung": "South-eastern Asia",
                "dich_vu": "sai",
                "cn_che_tao": "36.0",
                "tang_truong_gdp": "2.5",
            },
            {
                "ma_quoc_gia": None,
                "nam": "2021",
                "ten_quoc_gia": "Viet Nam",
                "tieu_vung": "South-eastern Asia",
                "dich_vu": None,
                "cn_che_tao": "36.0",
                "tang_truong_gdp": "2.5",
            },
            {
                "ma_quoc_gia": "USA",
                "nam": "khong_ro",
                "ten_quoc_gia": "United States",
                "tieu_vung": "Northern America",
                "dich_vu": "78.0",
                "cn_che_tao": "45.0",
                "tang_truong_gdp": "2.0",
            },
        ]
    )
    ket_qua = lam_sach(bang)
    thong_ke = thong_ke_lam_sach(bang, ket_qua)
    assert thong_ke == {
        "gia_tri_thieu": 2,
        "ban_ghi_trung": 1,
        "kieu_sai": 2,
        "danh_muc_chuan_hoa": 2,
    }
    assert set(thong_ke) == CAC_KHOA_THONG_KE


def test_thong_ke_lam_sach_ca_bien() -> None:
    truoc = pd.DataFrame({"ma_quoc_gia": ["VNM"], "nam": [2020]})
    sau = pd.DataFrame({"ma_quoc_gia": ["VNM"], "nam": [2020]})
    assert thong_ke_lam_sach(truoc, sau) == {
        k: 0 for k in CAC_KHOA_THONG_KE
    }
    with pytest.raises(LoiLamSach):
        thong_ke_lam_sach([], pd.DataFrame())  # type: ignore[arg-type]


def test_cli_bao_loi_khong_tran_traceback(tmp_path: Path) -> None:
    tep_chay = THU_MUC_GOC / "chay.py"
    kq_sai = subprocess.run(
        [sys.executable, str(tep_chay), "--giai-doan", "khong-hop-le"],
        cwd=THU_MUC_GOC,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    assert kq_sai.returncode != 0
    assert "Traceback" not in (kq_sai.stdout + kq_sai.stderr)

    tep_thieu = tmp_path / "thieu_cau_hinh.yaml"
    kq_thieu = subprocess.run(
        [sys.executable, str(tep_chay), "--cau-hinh", str(tep_thieu)],
        cwd=THU_MUC_GOC,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    assert kq_thieu.returncode != 0
    assert tep_thieu.name in (kq_thieu.stdout + kq_thieu.stderr)
    assert "Traceback" not in (kq_thieu.stdout + kq_thieu.stderr)


def test_tom_tat_json_neu_da_chay() -> None:
    tep_tom_tat = THU_MUC_GOC / "ket_qua" / "tom_tat.json"
    if not tep_tom_tat.is_file():
        pytest.skip("Chua tao ket_qua/tom_tat.json")
    noi_dung = tep_tom_tat.read_text(encoding="utf-8").strip()
    if not noi_dung:
        pytest.skip("Tep ket_qua/tom_tat.json dang rong")
    du_lieu = json.loads(noi_dung)