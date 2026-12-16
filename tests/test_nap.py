"""Bo kiem thu cho cau_hinh, lop_co_so, nap va giao dien 6 ham cua goi."""

from __future__ import annotations

import importlib
import inspect
import json
import shutil
import sys
from pathlib import Path
from typing import get_type_hints

import pandas as pd
import pytest
import requests

THU_MUC_GOC = Path(__file__).resolve().parent.parent
THU_MUC_SRC = THU_MUC_GOC / "src"
if str(THU_MUC_SRC) not in sys.path:
    sys.path.insert(0, str(THU_MUC_SRC))

import dich_chuyen_lao_dong.nap as nap_module  # noqa: E402
from dich_chuyen_lao_dong.cau_hinh import (  # noqa: E402
    CauHinhDuAn,
    LoiCauHinhError,
)
from dich_chuyen_lao_dong.lop_co_so import (  # noqa: E402
    BoNapDuLieu,
    LoiDuLieuError,
    LoiKhoaGhepError,
    ThieuCotError,
)
from dich_chuyen_lao_dong.nap import (  # noqa: E402
    BoNapApiWorldBank,
    LoiNapDuLieu,
    nap_du_lieu,
    tai_nguon_du_lieu,
)

CAC_CHI_SO_MAU = {
    "SL.SRV.EMPL.ZS": "dich_vu",
    "NV.MNF.TECH.ZS.UN": "cn_che_tao",
    "NY.GDP.PCAP.KD.ZG": "tang_truong_gdp",
}
TEN_TEP_ISO = "quoc_gia_khu_vuc.csv"
CAC_COT_ISO_NGUON = ["alpha-3", "name", "region", "sub-region"]


class _BoNapGiaLap(BoNapDuLieu):
    """Lop con gia lap dung kiem thu BoNapDuLieu."""

    def nap(self) -> pd.DataFrame:
        df = pd.DataFrame(
            {
                "ma_quoc_gia": ["VNM", "THA", "SGP"],
                "nam": [2024, 2024, 2024],
                "dich_vu": [39.81, 46.5, 84.2],
            }
        )
        self._so_dong_cuoi = len(df)
        return df


def _tao_cache_toi_thieu(
    thu_muc_goc: Path,
    du_lieu_theo_chi_so: dict | None = None,
    bo_qua: set[str] | None = None,
    cac_dong_iso: list[dict] | None = None,
) -> Path:
    thu_muc_raw = thu_muc_goc / "data" / "raw"
    thu_muc_ext = thu_muc_goc / "data" / "external"
    thu_muc_raw.mkdir(parents=True, exist_ok=True)
    thu_muc_ext.mkdir(parents=True, exist_ok=True)

    du_lieu_theo_chi_so = du_lieu_theo_chi_so or {}
    bo_qua = bo_qua or set()

    for ma in CAC_CHI_SO_MAU:
        if ma in bo_qua:
            continue
        (thu_muc_raw / f"{ma}.json").write_text(
            json.dumps(du_lieu_theo_chi_so.get(ma, []), ensure_ascii=False),
            encoding="utf-8",
        )

    tep_iso = thu_muc_ext / TEN_TEP_ISO
    if cac_dong_iso:
        pd.DataFrame(cac_dong_iso, columns=CAC_COT_ISO_NGUON).to_csv(
            tep_iso, index=False, encoding="utf-8"
        )
    else:
        tep_iso.write_text(",".join(CAC_COT_ISO_NGUON) + "\n", encoding="utf-8")
    return thu_muc_goc


@pytest.fixture
def thu_muc_cache(tmp_path: Path) -> Path:
    """Sao chep du lieu mau tu tests/du_lieu_mau/ sang thu muc tam."""
    thu_muc_mau = Path(__file__).parent / "du_lieu_mau"
    thu_muc_raw = tmp_path / "data" / "raw"
    thu_muc_ext = tmp_path / "data" / "external"
    thu_muc_raw.mkdir(parents=True)
    thu_muc_ext.mkdir(parents=True)

    for ma in CAC_CHI_SO_MAU:
        shutil.copyfile(thu_muc_mau / f"{ma}.json", thu_muc_raw / f"{ma}.json")
    shutil.copyfile(thu_muc_mau / TEN_TEP_ISO, thu_muc_ext / TEN_TEP_ISO)
    return tmp_path


def test_doc_cau_hinh_hop_le() -> None:
    ch = CauHinhDuAn(THU_MUC_GOC / "cau_hinh.yaml")
    assert len(ch) >= 10
    assert "CauHinhDuAn" in repr(ch)
    assert ch.seed == 42


def test_cau_hinh_loi_thieu_tep_va_sai_cu_phap(tmp_path: Path) -> None:
    with pytest.raises(LoiCauHinhError):
        CauHinhDuAn(tmp_path / "khong_ton_tai.yaml")
    tep_loi = tmp_path / "sai.yaml"
    tep_loi.write_text("nhom: [loi\n", encoding="utf-8")
    with pytest.raises(LoiCauHinhError):
        CauHinhDuAn(tep_loi)


def test_cau_hinh_tu_choi_duong_dan_tuyet_doi(tmp_path: Path) -> None:
    noi_dung = (THU_MUC_GOC / "cau_hinh.yaml").read_text(encoding="utf-8")
    duong_dan_abs = (tmp_path / "raw").resolve().as_posix()
    tep_moi = tmp_path / "abs.yaml"
    tep_moi.write_text(
        noi_dung.replace(
            'thu_muc_raw: "data/raw"', f'thu_muc_raw: "{duong_dan_abs}"', 1
        ),
        encoding="utf-8",
    )
    with pytest.raises(LoiCauHinhError):
        CauHinhDuAn(tep_moi)


def test_bo_nap_du_lieu_la_abc_va_ho_tro_dunder() -> None:
    with pytest.raises(TypeError):
        BoNapDuLieu("data/raw/a.json")  # type: ignore[abstract]
    with pytest.raises(LoiDuLieuError):
        _BoNapGiaLap("   ")

    bo_nap = _BoNapGiaLap("data/raw/a.json", ten_nguon="WB")
    assert bo_nap.ten_nguon == "WB"
    assert len(bo_nap) == 0
    df = bo_nap.nap()
    assert len(df) == 3 and len(bo_nap) == 3
    assert "so_dong=3" in repr(bo_nap)


def test_kiem_tra_cot_va_ngoai_le_rieng() -> None:
    assert issubclass(ThieuCotError, LoiDuLieuError)
    assert issubclass(LoiKhoaGhepError, LoiDuLieuError)
    assert issubclass(LoiNapDuLieu, LoiDuLieuError)
    with pytest.raises(ThieuCotError):
        BoNapDuLieu.kiem_tra_cot_bat_buoc(
            pd.DataFrame(), ["ma_quoc_gia", "dich_vu"], tep="mau.csv"
        )


def test_nap_du_lieu_ghep_du_lieu_mau(thu_muc_cache: Path) -> None:
    bang = nap_du_lieu(thu_muc_cache)
    assert not bang.empty
    assert not bang.duplicated(["ma_quoc_gia", "nam"]).any()
    assert {
        "ma_quoc_gia",
        "nam",
        "ten_quoc_gia",
        "chau_luc",
        "tieu_vung",
        "dich_vu",
        "cn_che_tao",
        "tang_truong_gdp",
    }.issubset(bang.columns)
    assert "" not in set(bang["ma_quoc_gia"].astype(str))


def test_nap_du_lieu_bang_rong_va_thieu_tep(tmp_path: Path) -> None:
    _tao_cache_toi_thieu(tmp_path)
    bang = nap_du_lieu(tmp_path)
    assert bang.empty
    assert {"ma_quoc_gia", "nam", "dich_vu"}.issubset(bang.columns)

    thu_muc_thieu = tmp_path / "thieu"
    _tao_cache_toi_thieu(thu_muc_thieu, bo_qua={"SL.SRV.EMPL.ZS"})
    with pytest.raises(LoiNapDuLieu):
        nap_du_lieu(thu_muc_thieu)


def test_tai_nguon_du_lieu_phan_trang_va_cache(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    class _PhanHoiGia:
        def __init__(
            self, du_lieu_json=None, noi_dung_bytes: bytes = b""
        ) -> None:
            self._json = du_lieu_json
            self.content = noi_dung_bytes

        def raise_for_status(self) -> None:
            return None

        def json(self):
            return self._json

    luot_goi: list[str] = []

    def _http_gia(url: str, params=None, timeout=None):
        luot_goi.append(url)
        if "/indicator/" in url:
            return _PhanHoiGia([{"pages": 1}, []])
        noi_dung = (
            b"alpha-3,name,region,sub-region\n"
            b"VNM,Viet Nam,Asia,South-eastern Asia\n"
        )
        return _PhanHoiGia(noi_dung_bytes=noi_dung)

    monkeypatch.setattr(nap_module.requests, "get", _http_gia)
    cac_tep_1 = tai_nguon_du_lieu(tmp_path)
    assert len(luot_goi) == 4 and len(cac_tep_1) == 4
    cac_tep_2 = tai_nguon_du_lieu(tmp_path)
    assert cac_tep_2 == cac_tep_1 and len(luot_goi) == 4


def test_bo_nap_world_bank_thu_lai_khi_loi_ket_noi(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    class _PhanHoiGia:
        def __init__(self, du_lieu_json) -> None:
            self._json = du_lieu_json

        def raise_for_status(self) -> None:
            return None

        def json(self):
            return self._json

    tep_cache = tmp_path / "SL.SRV.EMPL.ZS.json"
    bo_nap = BoNapApiWorldBank("SL.SRV.EMPL.ZS", tep_cache)
    trang_da_goi: list[int] = []
    ban_ghi = [
        {"countryiso3code": "VNM", "date": "2020", "value": 39.5},
        {"countryiso3code": "THA", "date": "2020", "value": 40.0},
    ]

    def _http_gia(url: str, params=None, timeout=None):
        trang = params["page"]
        trang_da_goi.append(trang)
        if len(trang_da_goi) == 1:
            raise requests.ConnectionError("Gia lap dut ket noi")
        return _PhanHoiGia([{"pages": 2}, [ban_ghi[trang - 1]]])

    monkeypatch.setattr(nap_module.requests, "get", _http_gia)
    monkeypatch.setattr(nap_module.time, "sleep", lambda *_: None)

    ket_qua = bo_nap.tai_ve()
    assert ket_qua == tep_cache
    assert trang_da_goi == [1, 1, 2]
    assert len(bo_nap.nap()) == 2


def test_giao_dien_sau_ham_cong_khai() -> None:
    goi = importlib.import_module("dich_chuyen_lao_dong")
    chuan = {
        "nap_du_lieu": (("duong_dan",), (str | Path,), pd.DataFrame),
        "lam_sach": (("df",), (pd.DataFrame,), pd.DataFrame),
        "thong_ke_lam_sach": (
            ("truoc", "sau"),
            (pd.DataFrame, pd.DataFrame),
            dict[str, int],
        ),
        "tong_hop": (("df", "theo"), (pd.DataFrame, list[str]), pd.DataFrame),
        "tra_loi_cau_hoi": (("df",), (pd.DataFrame,), dict[str, object]),
        "ve_bieu_do": (
            ("df", "thu_muc_ra"),
            (pd.DataFrame, str | Path),
            list[Path],
        ),
    }
    assert goi.__all__ == list(chuan)
    for ten, (ds_tham_so, kieu_vao, kieu_ra) in chuan.items():
        ham = getattr(goi, ten)
        assert callable(ham)
        chu_ky = inspect.signature(ham)
        assert tuple(chu_ky.parameters) == ds_tham_so
        hints = get_type_hints(ham)
        assert tuple(hints[t] for t in ds_tham_so) == kieu_vao
        assert hints["return"] == kieu_ra
        assert (inspect.getdoc(ham) or "").strip() != ""
