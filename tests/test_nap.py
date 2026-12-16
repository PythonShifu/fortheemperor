"""Bo kiem thu don vi cho cau_hinh.py va lop_co_so.py (chay ngoai tuyen)."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import pytest

THU_MUC_GOC = Path(__file__).resolve().parent.parent
THU_MUC_SRC = THU_MUC_GOC / "src"
if str(THU_MUC_SRC) not in sys.path:
    sys.path.insert(0, str(THU_MUC_SRC))

from dich_chuyen_lao_dong.cau_hinh import CauHinhDuAn, LoiCauHinhError  # noqa: E402
from dich_chuyen_lao_dong.lop_co_so import (  # noqa: E402
    BoNapDuLieu,
    LoiDuLieuError,
    LoiKhoaGhepError,
    ThieuCotError,
)


class _BoNapGiaLap(BoNapDuLieu):
    """Lop con gia lap dung trong kiem thu don vi cho BoNapDuLieu."""

    def nap(self) -> pd.DataFrame:
        """Tra ve bang gia lap gom 3 dong de kiem thu __len__ va __repr__.

        Tham so:
            Khong nhan tham so bo sung.

        Tra ve:
            Bang pandas.DataFrame gom 3 dong mau.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        df = pd.DataFrame(
            {
                "ma_quoc_gia": ["VNM", "THA", "SGP"],
                "nam": [2024, 2024, 2024],
                "dich_vu": [39.81, 46.5, 84.2],
            }
        )
        self._so_dong_cuoi = len(df)
        return df


def _lay_du_lieu_cau_hinh(cau_hinh: CauHinhDuAn) -> dict:
    """Lay tu dien du lieu tu doi tuong CauHinhDuAn.

    Tham so:
        cau_hinh: Doi tuong CauHinhDuAn da khoi tao.

    Tra ve:
        Tu dien chua tham so doc tu cau_hinh.yaml.

    Ngoai le:
        AssertionError: Khi khong tim thay thuoc tinh luu tu dien.
    """
    for ten in ("du_lieu", "_du_lieu"):
        gia_tri = getattr(cau_hinh, ten, None)
        if isinstance(gia_tri, dict):
            return gia_tri
    raise AssertionError("CauHinhDuAn khong chua tu dien tham so")


def test_doc_cau_hinh_hop_le() -> None:
    """Kiem tra doc tep cau_hinh.yaml chuan tai thu muc goc du an.

    Tham so:
        Khong nhan tham so.

    Tra ve:
        None.

    Ngoai le:
        AssertionError: Khi thong so cau hinh khong khop ky vong.
    """
    tep_yaml = THU_MUC_GOC / "cau_hinh.yaml"
    ch = CauHinhDuAn(tep_yaml)
    du_lieu = _lay_du_lieu_cau_hinh(ch)

    assert len(ch) >= 10
    assert "CauHinhDuAn" in repr(ch)
    assert du_lieu["seed"] == 42
    assert "duong_dan" in du_lieu
    assert "cot_chuan" in du_lieu
    assert "phan_tich" in du_lieu


def test_cau_hinh_khong_ton_tai(tmp_path: Path) -> None:
    """Kiem tra bao LoiCauHinhError khi tep YAML khong ton tai.

    Tham so:
        tmp_path: Thu muc tam do pytest cung cap.

    Tra ve:
        None.

    Ngoai le:
        AssertionError: Khi khong phat sinh LoiCauHinhError.
    """
    tep_thieu = tmp_path / "khong_ton_tai.yaml"
    with pytest.raises(LoiCauHinhError):
        CauHinhDuAn(tep_thieu)


def test_cau_hinh_sai_cu_phap_yaml(tmp_path: Path) -> None:
    """Kiem tra bao LoiCauHinhError khi tep YAML sai cu phap.

    Tham so:
        tmp_path: Thu muc tam do pytest cung cap.

    Tra ve:
        None.

    Ngoai le:
        AssertionError: Khi khong phat sinh LoiCauHinhError.
    """
    tep_loi = tmp_path / "sai_cu_phap.yaml"
    tep_loi.write_text("nhom: [khong_dong_ngoac\nseed: 42\n", encoding="utf-8")
    with pytest.raises(LoiCauHinhError):
        CauHinhDuAn(tep_loi)


def test_cau_hinh_rong_hoac_thieu_khoa(tmp_path: Path) -> None:
    """Kiem tra bao LoiCauHinhError voi tep YAML rong hoac thieu khoa bat buoc.

    Tham so:
        tmp_path: Thu muc tam do pytest cung cap.

    Tra ve:
        None.

    Ngoai le:
        AssertionError: Khi khong phat sinh LoiCauHinhError.
    """
    tep_rong = tmp_path / "rong.yaml"
    tep_rong.write_text("", encoding="utf-8")
    with pytest.raises(LoiCauHinhError):
        CauHinhDuAn(tep_rong)

    tep_thieu_khoa = tmp_path / "thieu_khoa.yaml"
    tep_thieu_khoa.write_text('nhom: "Nhom_34"\n', encoding="utf-8")
    with pytest.raises(LoiCauHinhError):
        CauHinhDuAn(tep_thieu_khoa)


def test_cau_hinh_tu_choi_duong_dan_tuyet_doi(tmp_path: Path) -> None:
    """Kiem tra chan duong dan tuyet doi trong khoi duong_dan cua YAML.

    Tham so:
        tmp_path: Thu muc tam do pytest cung cap.

    Tra ve:
        None.

    Ngoai le:
        AssertionError: Khi khong chan duong dan tuyet doi.
    """
    noi_dung_goc = (THU_MUC_GOC / "cau_hinh.yaml").read_text(encoding="utf-8")
    duong_dan_tuyet_doi = (tmp_path / "raw").resolve().as_posix()
    noi_dung_moi = noi_dung_goc.replace(
        'thu_muc_raw: "data/raw"',
        f'thu_muc_raw: "{duong_dan_tuyet_doi}"',
        1,
    )
    tep_moi = tmp_path / "cau_hinh_tuyet_doi.yaml"
    tep_moi.write_text(noi_dung_moi, encoding="utf-8")
    with pytest.raises(LoiCauHinhError):
        CauHinhDuAn(tep_moi)


def test_lop_co_so_khong_the_khoi_tao_truc_tiep() -> None:
    """Kiem tra BoNapDuLieu la lop truu tuong va khong the khoi tao truc tiep.

    Tham so:
        Khong nhan tham so.

    Tra ve:
        None.

    Ngoai le:
        AssertionError: Khi BoNapDuLieu khoi tao duoc ma khong bao TypeError.
    """
    with pytest.raises(TypeError):
        BoNapDuLieu("data/raw/mau.json")  # type: ignore[abstract]


def test_lop_con_thieu_phuong_thuc_nap_bi_tu_choi() -> None:
    """Kiem tra lop con khong cai dat nap() se phat sinh TypeError.

    Tham so:
        Khong nhan tham so.

    Tra ve:
        None.

    Ngoai le:
        AssertionError: Khi lop con thieu nap() van khoi tao duoc.
    """

    class _BoNapChuaHoanThien(BoNapDuLieu):
        """Lop con co tinh thieu phuong thuc nap()."""

    with pytest.raises(TypeError):
        _BoNapChuaHoanThien("data/raw/mau.json")  # type: ignore[abstract]


def test_bo_nap_duong_dan_rong_bao_loi() -> None:
    """Kiem tra bao LoiDuLieuError khi truyen duong dan rong hoac khoang trang.

    Tham so:
        Khong nhan tham so.

    Tra ve:
        None.

    Ngoai le:
        AssertionError: Khi khong phat sinh LoiDuLieuError.
    """
    with pytest.raises(LoiDuLieuError):
        _BoNapGiaLap("")
    with pytest.raises(LoiDuLieuError):
        _BoNapGiaLap("   ")


def test_bo_nap_lop_con_property_len_va_repr() -> None:
    """Kiem tra @property, __len__ va __repr__ tren lop con ke thua BoNapDuLieu.

    Tham so:
        Khong nhan tham so.

    Tra ve:
        None.

    Ngoai le:
        AssertionError: Khi gia tri thuoc tinh hoac chuoi mo ta sai.
    """
    bo_nap = _BoNapGiaLap("data/raw/dich_vu.json", ten_nguon="WorldBank")
    assert bo_nap.duong_dan == Path("data/raw/dich_vu.json")
    assert bo_nap.ten_nguon == "WorldBank"
    assert len(bo_nap) == 0

    df = bo_nap.nap()
    assert len(df) == 3
    assert len(bo_nap) == 3
    chuoi_mo_ta = repr(bo_nap)
    assert "_BoNapGiaLap" in chuoi_mo_ta
    assert "WorldBank" in chuoi_mo_ta
    assert "so_dong=3" in chuoi_mo_ta


def test_kiem_tra_cot_bat_buoc_du_va_thieu() -> None:
    """Kiem tra @staticmethod kiem_tra_cot_bat_buoc o ca thuong va ca bien.

    Tham so:
        Khong nhan tham so.

    Tra ve:
        None.

    Ngoai le:
        AssertionError: Khi ket qua kiem tra cot khong dung ky vong.
    """
    df_du = pd.DataFrame({"ma_quoc_gia": ["VNM"], "nam": [2024]})
    BoNapDuLieu.kiem_tra_cot_bat_buoc(
        df_du, ["ma_quoc_gia", "nam"], tep="mau.csv"
    )

    df_rong = pd.DataFrame()
    with pytest.raises(ThieuCotError) as thong_tin_loi:
        BoNapDuLieu.kiem_tra_cot_bat_buoc(
            df_rong, ["ma_quoc_gia", "dich_vu"], tep="mau_rong.csv"
        )
    thong_bao = str(thong_tin_loi.value)
    assert "mau_rong.csv" in thong_bao
    assert "ma_quoc_gia" in thong_bao
    assert "dich_vu" in thong_bao


def test_ngoai_le_rieng_ke_thua_va_thong_diep() -> None:
    """Kiem tra cay ke thua ngoai le rieng va dinh dang thong diep tep/cot.

    Tham so:
        Khong nhan tham so.

    Tra ve:
        None.

    Ngoai le:
        AssertionError: Khi cau truc ke thua hoac thong diep sai.
    """
    assert issubclass(ThieuCotError, LoiDuLieuError)
    assert issubclass(LoiKhoaGhepError, LoiDuLieuError)

    loi_cot = ThieuCotError("data/raw/a.json", ["date", "value"])
    assert "data/raw/a.json" in str(loi_cot)
    assert "date, value" in str(loi_cot)

    loi_khoa = LoiKhoaGhepError(
        "data/external/iso.csv", "alpha-3", "Khoa ghep rong"
    )
    assert "Khoa ghep rong" in str(loi_khoa)
    assert "data/external/iso.csv" in str(loi_khoa)
    assert "alpha-3" in str(loi_khoa)
