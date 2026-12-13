from __future__ import annotations
import json
import math
import subprocess
import sys
from numbers import Real
from pathlib import Path
from typing import Any
import pytest


THU_MUC_GOC = Path(__file__).resolve().parents[1]
TEP_CHAY = THU_MUC_GOC / "chay.py"
TEP_TOM_TAT = THU_MUC_GOC / "ket_qua" / "tom_tat.json"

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
    "thoi_gian_chay_giay"
}

CAC_KHOA_THONG_KE = {
    "gia_tri_thieu",
    "ban_ghi_trung",
    "kieu_sai",
    "danh_muc_chuan_hoa"
}


@pytest.fixture(scope="module")
def tom_tat() -> dict[str, Any]:
    """Doc tom_tat.json bang UTF-8; bo qua neu chua chay tao ket qua."""

    if not TEP_TOM_TAT.is_file():
        pytest.skip(
            "Chua co ket_qua/tom_tat.json; tao tep bang lenh "
            "'python chay.py --giai-doan tat-ca' truoc khi kiem tra dau ra."
        )
    try:
        noi_dung = TEP_TOM_TAT.read_text(encoding="utf-8")
        du_lieu = json.loads(noi_dung)
    except (OSError, UnicodeError, json.JSONDecodeError) as loi:
        pytest.fail(f"Khong doc duoc tom_tat.json bang UTF-8: {loi}")

    assert isinstance(du_lieu, dict), "tom_tat.json phai la mot JSON object."
    return du_lieu


def _chay_cli(*tham_so: str) -> subprocess.CompletedProcess[str]:
    """Chay chay.py trong thu muc goc va thu lai stdout, stderr."""

    assert TEP_CHAY.is_file(), ("Khong tim thay chay.py o thu muc goc; day la diem vao CLI theo de an.")

    return subprocess.run(
        [sys.executable, str(TEP_CHAY), *tham_so],
        cwd=THU_MUC_GOC,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=30,
        check=False,
    )


def _kiem_tra_so_nguyen_khong_am(gia_tri: object, ten: str) -> None:
    """Dam bao gia tri la so nguyen khong am va khong phai bool."""

    assert isinstance(gia_tri, int) and not isinstance(gia_tri, bool), (f"{ten} phai la so nguyen.")
    assert gia_tri >= 0, f"{ten} khong duoc am."


def test_tom_tat_json_co_dung_bo_khoa_cap_ngoai_cung(tom_tat: dict[str, Any]) -> None:
    """Kiem tra tom_tat co dung 13 khoa cap ngoai cung theo muc 5.4."""

    assert set(tom_tat) == CAC_KHOA_TOM_TAT


def test_tom_tat_json_co_du_kieu_du_lieu_bat_buoc(tom_tat: dict[str, Any]) -> None:
    """Kiem tra kieu va mien gia tri cua cac truong trong tom_tat."""

    assert isinstance(tom_tat["nhom"], str) and tom_tat["nhom"].strip()

    thanh_vien = tom_tat["thanh_vien"]
    assert isinstance(thanh_vien, list) and thanh_vien
    assert all(isinstance(ma_sv, str) and ma_sv.strip() for ma_sv in thanh_vien)

    assert isinstance(tom_tat["cau_hoi"], str) and tom_tat["cau_hoi"].strip()

    nguon_du_lieu = tom_tat["nguon_du_lieu"]
    assert isinstance(nguon_du_lieu, list) and nguon_du_lieu
    for nguon in nguon_du_lieu:
        assert isinstance(nguon, dict)
        assert set(nguon) == {"ten", "loai", "duong_dan"}
        assert all(
            isinstance(nguon[khoa], str) and nguon[khoa].strip()
            for khoa in ("ten", "loai", "duong_dan")
        )

    _kiem_tra_so_nguyen_khong_am(tom_tat["so_dong_tho"], "so_dong_tho")
    _kiem_tra_so_nguyen_khong_am(tom_tat["so_dong_sach"], "so_dong_sach")

    thong_ke = tom_tat["thong_ke_lam_sach"]
    assert isinstance(thong_ke, dict)
    assert set(thong_ke) == CAC_KHOA_THONG_KE
    for khoa, gia_tri in thong_ke.items():
        _kiem_tra_so_nguyen_khong_am(gia_tri, f"thong_ke_lam_sach.{khoa}")

    ket_qua = tom_tat["ket_qua"]
    assert isinstance(ket_qua, dict) and len(ket_qua) >= 3
    for khoa, gia_tri in ket_qua.items():
        assert isinstance(khoa, str) and khoa.strip()
        assert isinstance(gia_tri, (str, Real)) and not isinstance(gia_tri, bool)
        if isinstance(gia_tri, Real):
            assert math.isfinite(float(gia_tri))

    for khoa in ("hinh", "bang"):
        danh_sach = tom_tat[khoa]
        assert isinstance(danh_sach, list)
        assert all(isinstance(tep, str) and tep.strip() for tep in danh_sach)

    _kiem_tra_so_nguyen_khong_am(tom_tat["seed"], "seed")
    assert (isinstance(tom_tat["phien_ban_python"], str) and tom_tat["phien_ban_python"].strip())

    thoi_gian = tom_tat["thoi_gian_chay_giay"]
    assert isinstance(thoi_gian, Real) and not isinstance(thoi_gian, bool)
    assert math.isfinite(float(thoi_gian)) and thoi_gian >= 0


def test_cli_tu_choi_giai_doan_khong_hop_le_bang_ma_khac_0() -> None:
    """Giai doan ngoai danh sach phai lam CLI ket thuc voi ma khac 0."""

    ket_qua = _chay_cli("--giai-doan", "khong-hop-le")
    thong_bao = ket_qua.stdout + ket_qua.stderr

    assert ket_qua.returncode != 0
    assert "Traceback" not in thong_bao
    assert "usage:" in thong_bao.lower() or "invalid choice" in thong_bao.lower()


def test_cli_bao_loi_tep_cau_hinh_khong_ton_tai_bang_ma_khac_0(tmp_path: Path) -> None:
    """Loi doc cau hinh phai tra ma loi, neu ten tep va khong in traceback."""

    tep_cau_hinh = tmp_path / "cau_hinh_khong_ton_tai.yaml"
    ket_qua = _chay_cli("--giai-doan", "tat-ca", "--cau-hinh", str(tep_cau_hinh))
    thong_bao = ket_qua.stdout + ket_qua.stderr

    assert ket_qua.returncode != 0
    assert tep_cau_hinh.name in thong_bao
    assert "Traceback" not in thong_bao
