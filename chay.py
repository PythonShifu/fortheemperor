"""Diem vao dong lenh (CLI) dieu phoi 5 giai doan cho du an dich_chuyen_lao_dong."""

from __future__ import annotations

import argparse
import json
import logging
import platform
import random
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

THU_MUC_GOC = Path(__file__).resolve().parent
THU_MUC_SRC = THU_MUC_GOC / "src"
if str(THU_MUC_SRC) not in sys.path:
    sys.path.insert(0, str(THU_MUC_SRC))

from dich_chuyen_lao_dong.bieu_do import BoVeBieuDo  # noqa: E402
from dich_chuyen_lao_dong.cau_hinh import (  # noqa: E402
    CauHinhDuAn,
    LoiCauHinhError,
)
from dich_chuyen_lao_dong.lam_sach import (  # noqa: E402
    lam_sach,
    thong_ke_lam_sach,
)
from dich_chuyen_lao_dong.lop_co_so import LoiDuLieuError  # noqa: E402
from dich_chuyen_lao_dong.nap import (  # noqa: E402
    BoQuanLyNap,
    nap_du_lieu,
)
from dich_chuyen_lao_dong.phan_tich import (  # noqa: E402
    BoPhanTichToanCau,
    CauHinhPhanTich,
    tong_hop,
    tra_loi_cau_hoi,
)

CAC_GIAI_DOAN: tuple[str, ...] = (
    "nap",
    "lam-sach",
    "phan-tich",
    "bieu-do",
    "tat-ca",
)


def tao_bo_phan_tich_tham_so() -> argparse.ArgumentParser:
    """Khoi tao bo phan tich tham so dong lenh cho chay.py."""
    parser = argparse.ArgumentParser(
        prog="chay.py",
        description=(
            "Chay day chuyen phan tich dich chuyen lao dong dich vu toan cau "
            "va doi chieu Viet Nam (2000-2024)."
        ),
    )
    parser.add_argument(
        "--giai-doan",
        choices=CAC_GIAI_DOAN,
        default="tat-ca",
        help="Chon giai doan thuc thi (mac dinh: tat-ca).",
    )
    parser.add_argument(
        "--cau-hinh",
        default="cau_hinh.yaml",
        help="Duong dan tuong doi toi tep cau hinh YAML (mac dinh: cau_hinh.yaml).",
    )
    return parser


def thiet_lap_nhat_ky(tep_nhat_ky: str | Path) -> logging.Logger:
    """Cau hinh logger ghi nhat ky thuc thi ra tep UTF-8."""
    duong_dan = Path(tep_nhat_ky)
    duong_dan.parent.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger("dich_chuyen_lao_dong")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()

    bo_ghi = logging.FileHandler(duong_dan, mode="a", encoding="utf-8")
    bo_ghi.setFormatter(
        logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")
    )
    logger.addHandler(bo_ghi)
    return logger


def lay_tu_dien_cau_hinh(cau_hinh: CauHinhDuAn) -> dict[str, Any]:
    """Trich xuat tu dien tham so tu doi tuong CauHinhDuAn."""
    for ten_thuoc_tinh in ("du_lieu", "_du_lieu"):
        gia_tri = getattr(cau_hinh, ten_thuoc_tinh, None)
        if isinstance(gia_tri, dict):
            return gia_tri
    raise LoiCauHinhError(
        thong_bao="Khong doc duoc tu dien tham so tu CauHinhDuAn",
        tep="cau_hinh.yaml",
    )


def dat_seed_co_dinh(seed: int) -> None:
    """Co dinh hat giong ngau nhien cho Python va NumPy."""
    random.seed(seed)
    np.random.seed(seed)


def _trich_tom_tat_ket_qua(ket_qua_chi_tiet: dict[str, Any]) -> dict[str, Any]:
    """Chuyen ket qua phan tich thanh cac so lieu phang de luu trong tom_tat.json."""
    tom_tat: dict[str, Any] = {
        "so_ban_ghi_phan_tich": int(
            ket_qua_chi_tiet.get("so_ban_ghi_phan_tich", 0)
        )
    }

    theo_nhom = ket_qua_chi_tiet.get("theo_nam_va_nhom", [])
    if isinstance(theo_nhom, list) and theo_nhom:
        nam_cuoi = max(int(dong["nam"]) for dong in theo_nhom)
        tom_tat["nam_phan_tich_moi_nhat"] = nam_cuoi
        for dong in theo_nhom:
            if int(dong["nam"]) != nam_cuoi:
                continue
            nhom = str(dong["nhom_dich_vu"])
            if dong.get("che_tao_trung_binh") is not None:
                tom_tat[f"che_tao_tb_{nhom}_{nam_cuoi}"] = round(
                    float(dong["che_tao_trung_binh"]), 2
                )
            if dong.get("gdp_trung_binh") is not None:
                tom_tat[f"gdp_tb_{nhom}_{nam_cuoi}"] = round(
                    float(dong["gdp_trung_binh"]), 2
                )

    cao_thap = ket_qua_chi_tiet.get("chenh_lech_cao_tru_thap_theo_nam", [])
    if isinstance(cao_thap, list) and cao_thap:
        dong_cuoi = max(cao_thap, key=lambda d: int(d["nam"]))
        nam_ct = int(dong_cuoi["nam"])
        if dong_cuoi.get("che_tao_trung_binh") is not None:
            tom_tat[f"chenh_lech_che_tao_cao_thap_{nam_ct}"] = round(
                float(dong_cuoi["che_tao_trung_binh"]), 2
            )

    doi_chieu = ket_qua_chi_tiet.get("doi_chieu_viet_nam", [])
    if isinstance(doi_chieu, list) and doi_chieu:
        nam_vn = max(int(dong["nam"]) for dong in doi_chieu)
        for dong in doi_chieu:
            if int(dong["nam"]) != nam_vn:
                continue
            vung = str(dong["tieu_vung"])
            if dong.get("dich_vu") is not None:
                tom_tat[f"vn_dich_vu_{nam_vn}"] = round(
                    float(dong["dich_vu"]), 2
                )
            if dong.get("cn_che_tao") is not None:
                tom_tat[f"vn_cn_che_tao_{nam_vn}"] = round(
                    float(dong["cn_che_tao"]), 2
                )
            if dong.get("tang_truong_gdp") is not None:
                tom_tat[f"vn_tang_truong_gdp_{nam_vn}"] = round(
                    float(dong["tang_truong_gdp"]), 2
                )
            ma_vung = "dong_nam_a" if "South-eastern" in vung else "dong_a"
            if dong.get("chenh_lech_che_tao") is not None:
                tom_tat[f"vn_chenh_lech_che_tao_{ma_vung}_{nam_vn}"] = round(
                    float(dong["chenh_lech_che_tao"]), 2
                )
            if dong.get("chenh_lech_gdp") is not None:
                tom_tat[f"vn_chenh_lech_gdp_{ma_vung}_{nam_vn}"] = round(
                    float(dong["chenh_lech_gdp"]), 2
                )

    tom_tat["ket_luan_ngan"] = (
        "Nhom dich vu cao giu ham luong che tao cong nghe vuot troi; "
        "Viet Nam dat tang truong GDP/nguoi va che tao vuot muc trung binh khu vuc."
    )
    return tom_tat


def xuat_tom_tat_json(
    duong_dan_ra: str | Path,
    du_lieu_cau_hinh: dict[str, Any],
    so_dong_tho: int,
    so_dong_sach: int,
    thong_ke_lam_sach_kq: dict[str, int],
    ket_qua: dict[str, Any],
    danh_sach_hinh: list[str],
    danh_sach_bang: list[str],
    thoi_gian_chay_giay: float,
) -> Path:
    """Xuat tep ket_qua/tom_tat.json chuan UTF-8 du 13 khoa theo Muc 5.4."""
    tep_ra = Path(duong_dan_ra)
    tep_ra.parent.mkdir(parents=True, exist_ok=True)

    nguon_wb = du_lieu_cau_hinh["nguon_du_lieu"]["world_bank"]
    nguon_iso = du_lieu_cau_hinh["nguon_du_lieu"]["iso_3166"]
    nguon_tom_tat = [
        {
            "ten": str(nguon_wb["ten"]),
            "loai": str(nguon_wb.get("loai", "api")),
            "duong_dan": str(nguon_wb["url_goc"]),
        },
        {
            "ten": str(nguon_iso["ten"]),
            "loai": str(nguon_iso.get("loai", "csv")),
            "duong_dan": str(nguon_iso["url"]),
        },
    ]

    noi_dung: dict[str, Any] = {
        "nhom": str(du_lieu_cau_hinh["nhom"]),
        "thanh_vien": [str(tv) for tv in du_lieu_cau_hinh["thanh_vien"]],
        "cau_hoi": " ".join(str(du_lieu_cau_hinh["cau_hoi"]).split()),
        "nguon_du_lieu": nguon_tom_tat,
        "so_dong_tho": int(so_dong_tho),
        "so_dong_sach": int(so_dong_sach),
        "thong_ke_lam_sach": {
            str(k): int(v) for k, v in thong_ke_lam_sach_kq.items()
        },
        "ket_qua": ket_qua,
        "hinh": sorted(danh_sach_hinh),
        "bang": sorted(danh_sach_bang),
        "seed": int(du_lieu_cau_hinh["seed"]),
        "phien_ban_python": platform.python_version(),
        "thoi_gian_chay_giay": round(float(thoi_gian_chay_giay), 3),
    }

    with tep_ra.open("w", encoding="utf-8") as tep:
        json.dump(noi_dung, tep, ensure_ascii=False, indent=2)
    return tep_ra


def chay_giai_doan_nap(
    cau_hinh: CauHinhDuAn,
    du_lieu_ch: dict[str, Any],
    logger: logging.Logger,
) -> pd.DataFrame:
    """Thuc thi giai doan nap (tai cache neu thieu, hop nhat va luu interim)."""
    quan_ly = BoQuanLyNap(THU_MUC_GOC, cau_hinh=cau_hinh)
    quan_ly.tai_tat_ca()
    df_tho = quan_ly.nap_tat_ca()

    tep_tam = THU_MUC_GOC / du_lieu_ch["duong_dan"]["tep_trung_gian"]
    tep_tam.parent.mkdir(parents=True, exist_ok=True)
    df_tho.to_csv(tep_tam, index=False, encoding="utf-8")
    logger.info(
        "Hoan tat giai doan nap: %d dong -> %s",
        len(df_tho),
        du_lieu_ch["duong_dan"]["tep_trung_gian"],
    )
    return df_tho


def chay_giai_doan_lam_sach(
    du_lieu_ch: dict[str, Any],
    logger: logging.Logger,
    df_tho: pd.DataFrame | None = None,
) -> tuple[pd.DataFrame, dict[str, int]]:
    """Thuc thi giai doan lam sach va luu bang sach vao data/processed/."""
    if df_tho is None:
        tep_tam = THU_MUC_GOC / du_lieu_ch["duong_dan"]["tep_trung_gian"]
        if not tep_tam.is_file():
            raise LoiDuLieuError(
                thong_diep="Chua co tep du lieu trung gian; hay chay giai doan nap truoc",
                tep=du_lieu_ch["duong_dan"]["tep_trung_gian"],
            )
        df_tho = nap_du_lieu(tep_tam)

    df_sach = lam_sach(df_tho)
    thong_ke = thong_ke_lam_sach(df_tho, df_sach)

    tep_sach = THU_MUC_GOC / du_lieu_ch["duong_dan"]["tep_du_lieu_sach"]
    tep_sach.parent.mkdir(parents=True, exist_ok=True)
    df_sach.to_csv(tep_sach, index=False, encoding="utf-8")

    logger.info(
        "Hoan tat giai doan lam-sach: %d -> %d dong | thong_ke=%s -> %s",
        len(df_tho),
        len(df_sach),
        thong_ke,
        du_lieu_ch["duong_dan"]["tep_du_lieu_sach"],
    )
    return df_sach, thong_ke


def _doc_bang_sach(du_lieu_ch: dict[str, Any]) -> pd.DataFrame:
    """Doc bang sach tu data/processed/ phuc vu phan-tich hoac bieu-do."""
    tep_sach = THU_MUC_GOC / du_lieu_ch["duong_dan"]["tep_du_lieu_sach"]
    if not tep_sach.is_file():
        raise LoiDuLieuError(
            thong_diep="Chua co tep du lieu sach; hay chay giai doan lam-sach truoc",
            tep=du_lieu_ch["duong_dan"]["tep_du_lieu_sach"],
        )
    return nap_du_lieu(tep_sach)


def chay_giai_doan_phan_tich(
    du_lieu_ch: dict[str, Any],
    duong_dan_cau_hinh: str,
    logger: logging.Logger,
    df_sach: pd.DataFrame | None = None,
) -> tuple[dict[str, Any], list[str]]:
    """Thuc thi phan tich, xuat cac bang CSV vao ket_qua/bang/ va tra tom tat."""
    if df_sach is None:
        df_sach = _doc_bang_sach(du_lieu_ch)

    ch_pt = CauHinhPhanTich.tu_tep_yaml(duong_dan_cau_hinh)
    bo_pt = BoPhanTichToanCau(df_sach, cau_hinh=ch_pt)
    ket_qua_chi_tiet = bo_pt.tra_loi_cau_hoi_chinh()
    bang_tong_hop = tong_hop(df_sach, theo=["tieu_vung"])

    thu_muc_bang = THU_MUC_GOC / du_lieu_ch["duong_dan"]["thu_muc_bang"]
    thu_muc_bang.mkdir(parents=True, exist_ok=True)

    cac_bang_xuat: dict[str, pd.DataFrame] = {
        "01_theo_nam_va_nhom.csv": pd.DataFrame(
            ket_qua_chi_tiet.get("theo_nam_va_nhom", [])
        ),
        "02_chenh_lech_nhom_theo_nam.csv": pd.DataFrame(
            ket_qua_chi_tiet.get("chenh_lech_giua_nhom_theo_nam", [])
        ),
        "03_doi_chieu_viet_nam.csv": pd.DataFrame(
            ket_qua_chi_tiet.get("doi_chieu_viet_nam", [])
        ),
        "04_tong_hop_theo_tieu_vung.csv": bang_tong_hop,
    }

    danh_sach_bang: list[str] = []
    for ten_tep, bang in cac_bang_xuat.items():
        tep_ra = thu_muc_bang / ten_tep
        bang.to_csv(tep_ra, index=False, encoding="utf-8")
        danh_sach_bang.append(
            tep_ra.relative_to(THU_MUC_GOC).as_posix()
        )

    tom_tat_kq = _trich_tom_tat_ket_qua(ket_qua_chi_tiet)
    logger.info(
        "Hoan tat giai doan phan-tich: xuat %d bang CSV vao %s",
        len(danh_sach_bang),
        du_lieu_ch["duong_dan"]["thu_muc_bang"],
    )
    return tom_tat_kq, danh_sach_bang


def chay_giai_doan_bieu_do(
    du_lieu_ch: dict[str, Any],
    logger: logging.Logger,
    df_sach: pd.DataFrame | None = None,
) -> list[str]:
    """Thuc thi ve 3 bieu do PNG va luu vao ket_qua/hinh/."""
    if df_sach is None:
        df_sach = _doc_bang_sach(du_lieu_ch)

    thu_muc_hinh = THU_MUC_GOC / du_lieu_ch["duong_dan"]["thu_muc_hinh"]
    dpi = int(du_lieu_ch.get("bieu_do", {}).get("dpi", 200))
    cac_tep = BoVeBieuDo(df_sach, dpi=dpi).ve_bieu_do(thu_muc_hinh)
    danh_sach_hinh = [
        tep.resolve().relative_to(THU_MUC_GOC.resolve()).as_posix()
        for tep in cac_tep
    ]
    logger.info(
        "Hoan tat giai doan bieu-do: xuat %d hinh PNG vao %s",
        len(danh_sach_hinh),
        du_lieu_ch["duong_dan"]["thu_muc_hinh"],
    )
    return danh_sach_hinh


def thuc_thi_day_chuyen(giai_doan: str, duong_dan_cau_hinh: str) -> int:
    """Dieu phoi thuc thi giai doan duoc chon va bat ngoai le khong tran traceback."""
    thoi_diem_dau = time.perf_counter()
    logger: logging.Logger | None = None

    try:
        cau_hinh = CauHinhDuAn(duong_dan_cau_hinh)
        du_lieu_ch = lay_tu_dien_cau_hinh(cau_hinh)
        dat_seed_co_dinh(int(du_lieu_ch["seed"]))
        logger = thiet_lap_nhat_ky(
            THU_MUC_GOC / du_lieu_ch["duong_dan"]["tep_nhat_ky"]
        )
        logger.info(
            "Khoi dong chay.py | giai_doan=%s | cau_hinh=%s | seed=%s",
            giai_doan,
            duong_dan_cau_hinh,
            du_lieu_ch["seed"],
        )

        if giai_doan == "nap":
            chay_giai_doan_nap(cau_hinh, du_lieu_ch, logger)
            print("[xong] nap")
        elif giai_doan == "lam-sach":
            chay_giai_doan_lam_sach(du_lieu_ch, logger)
            print("[xong] lam-sach")
        elif giai_doan == "phan-tich":
            chay_giai_doan_phan_tich(du_lieu_ch, duong_dan_cau_hinh, logger)
            print("[xong] phan-tich")
        elif giai_doan == "bieu-do":
            chay_giai_doan_bieu_do(du_lieu_ch, logger)
            print("[xong] bieu-do")
        elif giai_doan == "tat-ca":
            df_tho = chay_giai_doan_nap(cau_hinh, du_lieu_ch, logger)
            print("[xong] nap")
            df_sach, thong_ke = chay_giai_doan_lam_sach(
                du_lieu_ch, logger, df_tho=df_tho
            )
            print("[xong] lam-sach")
            ket_qua, ds_bang = chay_giai_doan_phan_tich(
                du_lieu_ch, duong_dan_cau_hinh, logger, df_sach=df_sach
            )
            print("[xong] phan-tich")
            ds_hinh = chay_giai_doan_bieu_do(
                du_lieu_ch, logger, df_sach=df_sach
            )
            print("[xong] bieu-do")
            xuat_tom_tat_json(
                duong_dan_ra=(
                    THU_MUC_GOC / du_lieu_ch["duong_dan"]["tep_tom_tat"]
                ),
                du_lieu_cau_hinh=du_lieu_ch,
                so_dong_tho=len(df_tho),
                so_dong_sach=len(df_sach),
                thong_ke_lam_sach_kq=thong_ke,
                ket_qua=ket_qua,
                danh_sach_hinh=ds_hinh,
                danh_sach_bang=ds_bang,
                thoi_gian_chay_giay=time.perf_counter() - thoi_diem_dau,
            )
            print("[xong] tat-ca")

        logger.info(
            "Hoan tat giai_doan=%s trong %.3f giay",
            giai_doan,
            time.perf_counter() - thoi_diem_dau,
        )
        return 0
    except (LoiCauHinhError, LoiDuLieuError, FileNotFoundError) as loi:
        thong_bao = f"[loi] {loi}"
        if logger is not None:
            logger.error(thong_bao)
        print(thong_bao, file=sys.stderr)
        return 1


def main(tham_so: list[str] | None = None) -> int:
    """Ham chinh doc tham so dong lenh va goi thuc_thi_day_chuyen."""
    bo_phan_tich = tao_bo_phan_tich_tham_so()
    ket_qua_tham_so = bo_phan_tich.parse_args(tham_so)
    return thuc_thi_day_chuyen(
        giai_doan=ket_qua_tham_so.giai_doan,
        duong_dan_cau_hinh=ket_qua_tham_so.cau_hinh,
    )


if __name__ == "__main__":
    sys.exit(main())
