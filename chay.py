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

# Dam bao import duoc goi trong thu muc src/ khi chay truc tiep python chay.py
THU_MUC_GOC = Path(__file__).resolve().parent
THU_MUC_SRC = THU_MUC_GOC / "src"
if str(THU_MUC_SRC) not in sys.path:
    sys.path.insert(0, str(THU_MUC_SRC))

from dich_chuyen_lao_dong.cau_hinh import CauHinhDuAn, LoiCauHinhError  # noqa: E402
from dich_chuyen_lao_dong.lop_co_so import LoiDuLieuError  # noqa: E402

CAC_GIAI_DOAN: tuple[str, ...] = (
    "nap",
    "lam-sach",
    "phan-tich",
    "bieu-do",
    "tat-ca",
)


def tao_bo_phan_tich_tham_so() -> argparse.ArgumentParser:
    """Khoi tao bo phan tich tham so dong lenh cho chay.py.

    Tham so:
        Khong nhan tham so.

    Tra ve:
        Doi tuong argparse.ArgumentParser da khai bao --giai-doan va --cau-hinh.

    Ngoai le:
        Khong phat sinh ngoai le.
    """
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
    """Cau hinh logger ghi nhat ky thuc thi ra tep UTF-8.

    Tham so:
        tep_nhat_ky: Duong dan tuong doi toi tep ket_qua/nhat_ky.log.

    Tra ve:
        Doi tuong logging.Logger da gan FileHandler.

    Ngoai le:
        Khong phat sinh ngoai le.
    """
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
    """Trich xuat tu dien tham so tu doi tuong CauHinhDuAn.

    Tham so:
        cau_hinh: Doi tuong CauHinhDuAn da nap tu tep YAML.

    Tra ve:
        Tu dien chua toan bo tham so cua tep cau_hinh.yaml.

    Ngoai le:
        LoiCauHinhError: Khi khong lay duoc du lieu tu dien tu cau_hinh.
    """
    for ten_thuoc_tinh in ("du_lieu", "_du_lieu"):
        gia_tri = getattr(cau_hinh, ten_thuoc_tinh, None)
        if isinstance(gia_tri, dict):
            return gia_tri
    raise LoiCauHinhError(
        thong_diep="Khong doc duoc tu dien tham so tu CauHinhDuAn",
        tep="cau_hinh.yaml",
    )


def dat_seed_co_dinh(seed: int) -> None:
    """Co dinh bo sinh so ngau nhien cho Python va NumPy.

    Tham so:
        seed: Gia tri nguyen lam hat giong ngau nhien.

    Tra ve:
        Khong tra ve gia tri.

    Ngoai le:
        Khong phat sinh ngoai le.
    """
    random.seed(seed)
    np.random.seed(seed)


def xuat_tom_tat_json(
    duong_dan_ra: str | Path,
    du_lieu_cau_hinh: dict[str, Any],
    so_dong_tho: int,
    so_dong_sach: int,
    thong_ke_lam_sach: dict[str, int],
    ket_qua: dict[str, Any],
    danh_sach_hinh: list[str],
    danh_sach_bang: list[str],
    thoi_gian_chay_giay: float,
) -> Path:
    """Xuat tep ket_qua/tom_tat.json chuan UTF-8 du 13 khoa theo Muc 5.4.

    Tham so:
        duong_dan_ra: Duong dan tep JSON dau ra.
        du_lieu_cau_hinh: Tu dien doc tu cau_hinh.yaml.
        so_dong_tho: Tong so dong du lieu tho dau vao.
        so_dong_sach: Tong so dong bang sach sau hop nhat.
        thong_ke_lam_sach: Tu dien 4 khoa dem khuyet tat lam sach.
        ket_qua: Tu dien tra loi cau hoi phan tich.
        danh_sach_hinh: Danh sach duong dan tuong doi cac tep PNG da tao.
        danh_sach_bang: Danh sach duong dan tuong doi cac tep CSV da tao.
        thoi_gian_chay_giay: Tong thoi gian chay tinh bang giay.

    Tra ve:
        Doi tuong Path cua tep tom_tat.json vua ghi.

    Ngoai le:
        Khong phat sinh ngoai le.
    """
    tep_ra = Path(duong_dan_ra)
    tep_ra.parent.mkdir(parents=True, exist_ok=True)

    nguon_wb = du_lieu_cau_hinh["nguon_du_lieu"]["world_bank"]
    nguon_iso = du_lieu_cau_hinh["nguon_du_lieu"]["iso_3166"]
    nguon_tom_tat = [
        {
            "ten": nguon_wb["ten"],
            "url": nguon_wb["url_goc"],
            "giay_phep": nguon_wb["giay_phep"],
            "chi_so": nguon_wb["chi_so"],
        },
        {
            "ten": nguon_iso["ten"],
            "url": nguon_iso["url"],
            "giay_phep": nguon_iso["giay_phep"],
        },
    ]

    noi_dung: dict[str, Any] = {
        "nhom": du_lieu_cau_hinh["nhom"],
        "thanh_vien": du_lieu_cau_hinh["thanh_vien"],
        "cau_hoi": " ".join(str(du_lieu_cau_hinh["cau_hoi"]).split()),
        "nguon_du_lieu": nguon_tom_tat,
        "so_dong_tho": int(so_dong_tho),
        "so_dong_sach": int(so_dong_sach),
        "thong_ke_lam_sach": {
            str(k): int(v) for k, v in thong_ke_lam_sach.items()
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


def _tai_mo_dun_giai_doan(ten_mo_dun: str) -> Any:
    """Nhap dong mo-dun con trong goi dich_chuyen_lao_dong khi giai doan duoc goi.

    Tham so:
        ten_mo_dun: Ten mo-dun con (nap, lam_sach, phan_tich, bieu_do).

    Tra ve:
        Doi tuong module da duoc nap.

    Ngoai le:
        LoiDuLieuError: Khi mo-dun chua duoc cai dat trong goi.
    """
    ten_day_du = f"dich_chuyen_lao_dong.{ten_mo_dun}"
    try:
        return __import__(ten_day_du, fromlist=["*"])
    except ModuleNotFoundError as loi:
        raise LoiDuLieuError(
            thong_diep=f"Chua tim thay mo-dun giai doan '{ten_mo_dun}'",
            tep=f"src/dich_chuyen_lao_dong/{ten_mo_dun}.py",
        ) from loi


def chay_giai_doan_nap(
    cau_hinh: CauHinhDuAn,
    du_lieu_ch: dict[str, Any],
    logger: logging.Logger,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Thuc thi giai doan nap du lieu tu World Bank API/cache va ISO-3166 CSV.

    Tham so:
        cau_hinh: Doi tuong CauHinhDuAn da kiem tra hop le.
        du_lieu_ch: Tu dien tham so tu cau_hinh.yaml.
        logger: Doi tuong logging.Logger ghi nhat ky.

    Tra ve:
        Cap (df_api_tho, df_iso_tho) sau khi nap va luu tam vao data/interim/.

    Ngoai le:
        LoiDuLieuError: Khi mo-dun nap chua san sang hoac du lieu nguon loi.
    """
    _ = cau_hinh
    _tai_mo_dun_giai_doan("nap")
    duong_dan_tam = Path(du_lieu_ch["duong_dan"]["tep_trung_gian"])
    duong_dan_tam.parent.mkdir(parents=True, exist_ok=True)
    logger.info("Bat dau giai doan nap (cho tich hop lop nap.py o T16)")
    raise LoiDuLieuError(
        thong_diep="Giai doan 'nap' se duoc noi day du o T16 sau khi co nap.py",
        tep="src/dich_chuyen_lao_dong/nap.py",
    )


def chay_giai_doan_lam_sach(
    cau_hinh: CauHinhDuAn,
    du_lieu_ch: dict[str, Any],
    logger: logging.Logger,
) -> tuple[pd.DataFrame, dict[str, int]]:
    """Thuc thi giai doan lam sach, hop nhat 4 bang va luu data/processed/.

    Tham so:
        cau_hinh: Doi tuong CauHinhDuAn da kiem tra hop le.
        du_lieu_ch: Tu dien tham so tu cau_hinh.yaml.
        logger: Doi tuong logging.Logger ghi nhat ky.

    Tra ve:
        Cap (df_sach, thong_ke) gom bang sach va tu dien 4 khoa thong ke.

    Ngoai le:
        LoiDuLieuError: Khi mo-dun lam_sach chua san sang hoac thieu cot.
    """
    _ = cau_hinh
    _tai_mo_dun_giai_doan("lam_sach")
    duong_dan_sach = Path(du_lieu_ch["duong_dan"]["tep_du_lieu_sach"])
    duong_dan_sach.parent.mkdir(parents=True, exist_ok=True)
    logger.info("Bat dau giai doan lam-sach (cho tich hop lam_sach.py o T16)")
    raise LoiDuLieuError(
        thong_diep=(
            "Giai doan 'lam-sach' se duoc noi day du o T16 sau khi co lam_sach.py"
        ),
        tep="src/dich_chuyen_lao_dong/lam_sach.py",
    )


def chay_giai_doan_phan_tich(
    cau_hinh: CauHinhDuAn,
    du_lieu_ch: dict[str, Any],
    logger: logging.Logger,
) -> tuple[dict[str, Any], list[str]]:
    """Thuc thi giai doan phan tich so lieu va xuat bang CSV vao ket_qua/bang/.

    Tham so:
        cau_hinh: Doi tuong CauHinhDuAn da kiem tra hop le.
        du_lieu_ch: Tu dien tham so tu cau_hinh.yaml.
        logger: Doi tuong logging.Logger ghi nhat ky.

    Tra ve:
        Cap (ket_qua, danh_sach_bang) phuc vu xuat ket_qua/tom_tat.json.

    Ngoai le:
        LoiDuLieuError: Khi mo-dun phan_tich chua san sang hoac du lieu rong.
    """
    _ = cau_hinh
    _tai_mo_dun_giai_doan("phan_tich")
    thu_muc_bang = Path(du_lieu_ch["duong_dan"]["thu_muc_bang"])
    thu_muc_bang.mkdir(parents=True, exist_ok=True)
    logger.info("Bat dau giai doan phan-tich (cho tich hop phan_tich.py o T16)")
    raise LoiDuLieuError(
        thong_diep=(
            "Giai doan 'phan-tich' se duoc noi day du o T16 sau khi co phan_tich.py"
        ),
        tep="src/dich_chuyen_lao_dong/phan_tich.py",
    )


def chay_giai_doan_bieu_do(
    cau_hinh: CauHinhDuAn,
    du_lieu_ch: dict[str, Any],
    logger: logging.Logger,
) -> list[str]:
    """Thuc thi giai doan ve va luu 3 bieu do PNG vao ket_qua/hinh/.

    Tham so:
        cau_hinh: Doi tuong CauHinhDuAn da kiem tra hop le.
        du_lieu_ch: Tu dien tham so tu cau_hinh.yaml.
        logger: Doi tuong logging.Logger ghi nhat ky.

    Tra ve:
        Danh sach duong dan tuong doi cac tep hinh PNG da luu.

    Ngoai le:
        LoiDuLieuError: Khi mo-dun bieu_do chua san sang hoac du lieu rong.
    """
    _ = cau_hinh
    _tai_mo_dun_giai_doan("bieu_do")
    thu_muc_hinh = Path(du_lieu_ch["duong_dan"]["thu_muc_hinh"])
    thu_muc_hinh.mkdir(parents=True, exist_ok=True)
    logger.info("Bat dau giai doan bieu-do (cho tich hop bieu_do.py o T19)")
    raise LoiDuLieuError(
        thong_diep=(
            "Giai doan 'bieu-do' se duoc noi day du o T19 sau khi co bieu_do.py"
        ),
        tep="src/dich_chuyen_lao_dong/bieu_do.py",
    )


def thuc_thi_day_chuyen(giai_doan: str, duong_dan_cau_hinh: str) -> int:
    """Dieu phoi thuc thi giai doan duoc chon va bat ngoai le gon gang.

    Tham so:
        giai_doan: Mot trong 5 gia tri nap, lam-sach, phan-tich, bieu-do, tat-ca.
        duong_dan_cau_hinh: Duong dan tuong doi toi tep cau_hinh.yaml.

    Tra ve:
        Ma thoat chuong trinh (0 neu thanh cong, 1 neu co loi du lieu/cau hinh).

    Ngoai le:
        Khong de ngoai le nghiep vu thoat ra ngoai lam tran traceback.
    """
    thoi_diem_dau = time.perf_counter()
    logger: logging.Logger | None = None

    try:
        cau_hinh = CauHinhDuAn(duong_dan_cau_hinh)
        du_lieu_ch = lay_tu_dien_cau_hinh(cau_hinh)
        dat_seed_co_dinh(int(du_lieu_ch["seed"]))
        logger = thiet_lap_nhat_ky(du_lieu_ch["duong_dan"]["tep_nhat_ky"])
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
            chay_giai_doan_lam_sach(cau_hinh, du_lieu_ch, logger)
            print("[xong] lam-sach")
        elif giai_doan == "phan-tich":
            chay_giai_doan_phan_tich(cau_hinh, du_lieu_ch, logger)
            print("[xong] phan-tich")
        elif giai_doan == "bieu-do":
            chay_giai_doan_bieu_do(cau_hinh, du_lieu_ch, logger)
            print("[xong] bieu-do")
        elif giai_doan == "tat-ca":
            df_tho, _ = chay_giai_doan_nap(cau_hinh, du_lieu_ch, logger)
            print("[xong] nap")
            df_sach, thong_ke = chay_giai_doan_lam_sach(
                cau_hinh, du_lieu_ch, logger
            )
            print("[xong] lam-sach")
            ket_qua, ds_bang = chay_giai_doan_phan_tich(
                cau_hinh, du_lieu_ch, logger
            )
            print("[xong] phan-tich")
            ds_hinh = chay_giai_doan_bieu_do(cau_hinh, du_lieu_ch, logger)
            print("[xong] bieu-do")
            xuat_tom_tat_json(
                duong_dan_ra=du_lieu_ch["duong_dan"]["tep_tom_tat"],
                du_lieu_cau_hinh=du_lieu_ch,
                so_dong_tho=len(df_tho),
                so_dong_sach=len(df_sach),
                thong_ke_lam_sach=thong_ke,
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
    """Ham chinh doc tham so dong lenh va goi thuc_thi_day_chuyen.

    Tham so:
        tham_so: Danh sach tham so CLI (mac dinh lay tu sys.argv[1:]).

    Tra ve:
        Ma thoat chuong trinh (0 hoac khac 0).

    Ngoai le:
        Khong phat sinh ngoai le nghiep vu ra ngoai.
    """
    bo_phan_tich = tao_bo_phan_tich_tham_so()
    ket_qua_tham_so = bo_phan_tich.parse_args(tham_so)
    return thuc_thi_day_chuyen(
        giai_doan=ket_qua_tham_so.giai_doan,
        duong_dan_cau_hinh=ket_qua_tham_so.cau_hinh,
    )


if __name__ == "__main__":
    sys.exit(main())
