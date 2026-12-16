"""Phan tich thong ke, phan nhom dich vu va doi chieu Viet Nam."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd
import yaml

from .lop_co_so import LoiDuLieuError
from .lop_co_so import ThieuCotError as _ThieuCotCoSoError

COT_MA_QUOC_GIA = "ma_quoc_gia"
COT_TEN_QUOC_GIA = "ten_quoc_gia"
COT_NAM = "nam"
COT_TIEU_VUNG = "tieu_vung"
COT_LAO_DONG = "dich_vu"
COT_CHE_TAO = "cn_che_tao"
COT_GDP = "tang_truong_gdp"
COT_NHOM_LAO_DONG = "nhom_dich_vu"

CHI_TIEU_LAO_DONG: list[str] = [COT_LAO_DONG, COT_CHE_TAO, COT_GDP]
COT_BAT_BUOC_LAO_DONG: list[str] = [
    COT_MA_QUOC_GIA,
    COT_NAM,
    COT_TIEU_VUNG,
    *CHI_TIEU_LAO_DONG,
]
NHOM_LAO_DONG: list[str] = ["thap", "trung_binh", "cao"]
TIEU_VUNG_DOI_CHIEU: tuple[str, str] = ("South-eastern Asia", "Eastern Asia")


class LoiDuAnError(LoiDuLieuError):
    """Ngoai le co so cua tang phan tich, ke thua LoiDuLieuError."""


class DuLieuRongError(LoiDuAnError):
    """Ngoai le phat sinh khi bang du lieu dau vao rong."""


class ThieuCotError(_ThieuCotCoSoError, LoiDuAnError):
    """Ngoai le phat sinh khi bang thieu mot hoac nhieu cot bat buoc."""

    def __init__(
        self,
        thong_bao: str,
        tep: str | Path = "",
        cot: str | list[str] = "",
    ) -> None:
        LoiDuLieuError.__init__(
            self, thong_diep=thong_bao, tep=tep, cot=cot
        )


class CotToanGiaTriThieuError(LoiDuAnError):
    """Ngoai le phat sinh khi mot cot chi chua gia tri thieu (NaN)."""


def doc_cac_dong(bang: pd.DataFrame) -> list[dict[str, Any]]:
    """Chuyen DataFrame thanh danh sach tu dien, thay gia tri thieu bang None."""
    bang_obj = bang.astype(object)
    return bang_obj.where(bang_obj.notna(), None).to_dict("records")


def tinh_trung_binh(ds: list[float]) -> float | None:
    """Tinh trung binh cong cua danh sach so thuc."""
    if not ds:
        return None
    return sum(ds) / len(ds)


def tinh_trung_vi(ds: list[float]) -> float | None:
    """Tinh trung vi cua danh sach so thuc."""
    if not ds:
        return None
    da_sap = sorted(ds)
    giua = len(da_sap) // 2
    if len(da_sap) % 2:
        return da_sap[giua]
    return (da_sap[giua - 1] + da_sap[giua]) / 2


def lay_chenh_lech(a: float | None, b: float | None) -> float | None:
    """Tinh hieu a - b neu ca hai gia tri deu khong rong."""
    if a is None or b is None:
        return None
    return a - b


def tinh_hang(gia_tri: float | None, ds: list[float]) -> int | None:
    """Tinh thu hang giam dan (hang 1 la cao nhat) so voi tap ds."""
    if gia_tri is None or not ds:
        return None
    hang = 1
    for x in ds:
        if x > gia_tri:
            hang += 1
    return hang


def tinh_theo_nam_va_nhom(
    cac_dong: list[dict[str, Any]],
    cac_nam: list[int],
) -> list[dict[str, Any]]:
    """Tinh trung binh hai chi tieu theo tung nam va 3 nhom lao dong dich vu."""
    cac_nhom: dict[tuple[int, str], dict[str, Any]] = {}
    for dong in cac_dong:
        nhom = dong[COT_NHOM_LAO_DONG]
        if nhom is None:
            continue
        khoa = (int(dong[COT_NAM]), str(nhom))
        if khoa not in cac_nhom:
            cac_nhom[khoa] = {"so_quoc_gia": 0, "che_tao": [], "gdp": []}
        nhom_hien_tai = cac_nhom[khoa]
        nhom_hien_tai["so_quoc_gia"] += 1
        for ten, cot in [("che_tao", COT_CHE_TAO), ("gdp", COT_GDP)]:
            if dong[cot] is not None:
                nhom_hien_tai[ten].append(float(dong[cot]))

    bang: list[dict[str, Any]] = []
    for nam in cac_nam:
        for nhom in NHOM_LAO_DONG:
            if (nam, nhom) not in cac_nhom:
                continue
            g = cac_nhom[(nam, nhom)]
            bang.append(
                {
                    COT_NAM: nam,
                    COT_NHOM_LAO_DONG: nhom,
                    "so_quoc_gia": g["so_quoc_gia"],
                    "che_tao_trung_binh": tinh_trung_binh(g["che_tao"]),
                    "che_tao_so_quan_sat": len(g["che_tao"]),
                    "gdp_trung_binh": tinh_trung_binh(g["gdp"]),
                    "gdp_so_quan_sat": len(g["gdp"]),
                }
            )
    return bang


class CauHinhPhanTich:
    """Luu cac tham so phan tich doc tu muc phan_tich trong cau_hinh.yaml."""

    def __init__(
        self,
        cot_nhom_chinh: str | None = None,
        cot_chi_so_chinh: str | None = None,
        so_chu_so_lam_tron: int = 2,
        nguong_thap: float = 40.0,
        nguong_cao: float = 60.0,
        quoc_gia_muc_tieu: str = "VNM",
        tieu_vung_doi_chieu: tuple[str, ...] = TIEU_VUNG_DOI_CHIEU,
        nam_bat_dau: int = 2000,
        nam_ket_thuc: int = 2024,
    ) -> None:
        self.cot_nhom_chinh = cot_nhom_chinh
        self.cot_chi_so_chinh = cot_chi_so_chinh
        self.so_chu_so_lam_tron = int(so_chu_so_lam_tron)
        self.nguong_thap = float(nguong_thap)
        self.nguong_cao = float(nguong_cao)
        self.quoc_gia_muc_tieu = str(quoc_gia_muc_tieu)
        self.tieu_vung_doi_chieu = tuple(tieu_vung_doi_chieu)
        self.nam_bat_dau = int(nam_bat_dau)
        self.nam_ket_thuc = int(nam_ket_thuc)

    @classmethod
    def tu_tep_yaml(
        cls, duong_dan: str | Path = "cau_hinh.yaml"
    ) -> CauHinhPhanTich:
        """Nap tham so phan tich tu tep cau_hinh.yaml neu tep ton tai."""
        tep = Path(duong_dan)
        if not tep.exists():
            return cls()

        noi_dung = yaml.safe_load(tep.read_text(encoding="utf-8")) or {}
        if not isinstance(noi_dung, dict):
            raise LoiDuAnError("Noi dung cau_hinh.yaml phai la mot tu dien.")

        muc_pt = noi_dung.get("phan_tich", {})
        if not isinstance(muc_pt, dict):
            raise LoiDuAnError(
                "Muc 'phan_tich' trong cau_hinh.yaml phai la tu dien."
            )

        nguong = muc_pt.get("nguong_dich_vu", [0.0, 40.0, 60.0, 100.0])
        nguong_thap = float(nguong[1]) if len(nguong) >= 3 else 40.0
        nguong_cao = float(nguong[2]) if len(nguong) >= 3 else 60.0
        vung_raw = muc_pt.get("tieu_vung_doi_chieu", TIEU_VUNG_DOI_CHIEU)
        wb = noi_dung.get("nguon_du_lieu", {}).get("world_bank", {})
        nam_dau = int(wb.get("nam_bat_dau", 2000))
        nam_cuoi = int(wb.get("nam_ket_thuc", 2024))
        if isinstance(vung_raw, str):
            vung = (vung_raw, "Eastern Asia")
        else:
            vung = tuple(vung_raw)

        return cls(
            cot_nhom_chinh=muc_pt.get("cot_nhom_chinh"),
            nam_bat_dau=nam_dau,
            nam_ket_thuc=nam_cuoi,
            cot_chi_so_chinh=muc_pt.get("cot_chi_so_chinh"),
            so_chu_so_lam_tron=int(muc_pt.get("so_chu_so_lam_tron", 2)),
            nguong_thap=nguong_thap,
            nguong_cao=nguong_cao,
            quoc_gia_muc_tieu=str(muc_pt.get("quoc_gia_muc_tieu", "VNM")),
            tieu_vung_doi_chieu=vung,
        )


class BoPhanTichToanCau:
    """Tinh thong ke mo ta, tong hop theo nhom va doi chieu Viet Nam."""

    def __init__(
        self,
        du_lieu: pd.DataFrame,
        cau_hinh: CauHinhPhanTich | None = None,
    ) -> None:
        self.cau_hinh: CauHinhPhanTich = (
            cau_hinh or CauHinhPhanTich.tu_tep_yaml()
        )
        cot_bat_buoc = None
        if set(COT_BAT_BUOC_LAO_DONG).issubset(du_lieu.columns):
            cot_bat_buoc = COT_BAT_BUOC_LAO_DONG
        self.kiem_tra_hop_le(du_lieu, cot_bat_buoc)
        self.du_lieu: pd.DataFrame = du_lieu.copy()

    def __len__(self) -> int:
        """Tra ve so dong trong bang dang phan tich."""
        return len(self.du_lieu)

    def __repr__(self) -> str:
        """Tra ve chuoi mo ta ngan gon doi tuong phan tich."""
        return (
            f"BoPhanTichToanCau(so_dong={len(self)}, "
            f"so_cot={len(self.du_lieu.columns)})"
        )

    def __getitem__(self, ten_cot: str) -> pd.Series:
        """Truy xuat mot cot du lieu theo ten cot."""
        if ten_cot not in self.du_lieu.columns:
            raise ThieuCotError(
                f"Khong tim thay cot '{ten_cot}' trong {repr(self)}.",
                cot=ten_cot,
            )
        return self.du_lieu[ten_cot]

    @property
    def cac_cot_so(self) -> list[str]:
        """Lay danh sach ten cac cot co kieu du lieu so."""
        return list(self.du_lieu.select_dtypes(include="number").columns)

    @staticmethod
    def kiem_tra_hop_le(
        df: pd.DataFrame,
        cot_bat_buoc: list[str] | None = None,
    ) -> None:
        """Kiem tra bang khong rong, ten cot duy nhat va khong toan NaN."""
        if df.empty:
            raise DuLieuRongError(
                "Bang du lieu dau vao rong, khong the phan tich."
            )
        if not df.columns.is_unique:
            trung = df.columns[df.columns.duplicated()].unique()
            raise LoiDuAnError(
                f"Ten cot bi trung: {', '.join(map(str, trung))}"
            )

        if cot_bat_buoc:
            thieu = [cot for cot in cot_bat_buoc if cot not in df.columns]
            if thieu:
                raise ThieuCotError(
                    f"Thieu cac cot bat buoc: {', '.join(thieu)}",
                    cot=thieu,
                )
            cac_cot_kiem = cot_bat_buoc
        else:
            cac_cot_kiem = list(df.columns)

        for cot in cac_cot_kiem:
            if df[cot].isna().all():
                raise CotToanGiaTriThieuError(
                    f"Cot '{cot}' chi chua gia tri thieu (NaN).",
                    cot=cot,
                )

    def thong_ke_mo_ta(self) -> dict[str, dict[str, float]]:
        """Tinh thong ke mo ta cho toan bo cac cot so."""
        le = self.cau_hinh.so_chu_so_lam_tron
        ket_qua: dict[str, dict[str, float]] = {}
        for cot in self.cac_cot_so:
            chuoi = self[cot].dropna()
            if chuoi.empty:
                continue
            do_lech = float(chuoi.std(ddof=1)) if len(chuoi) > 1 else 0.0
            ket_qua[cot] = {
                "tong": round(float(chuoi.sum()), le),
                "trung_binh": round(float(chuoi.mean()), le),
                "trung_vi": round(float(chuoi.median()), le),
                "do_lech_chuan": round(do_lech, le),
                "nho_nhat": round(float(chuoi.min()), le),
                "lon_nhat": round(float(chuoi.max()), le),
            }
        return ket_qua

    def tong_hop_theo_nhom(self, theo: list[str]) -> pd.DataFrame:
        """Gom nhom theo danh sach cot `theo` va tinh count, sum, mean, median."""
        if not theo:
            raise ThieuCotError(
                "Danh sach cot phan nhom 'theo' khong duoc rong."
            )
        self.kiem_tra_hop_le(self.du_lieu, cot_bat_buoc=theo)
        cot_so = [cot for cot in self.cac_cot_so if cot not in theo]
        if not cot_so:
            raise ThieuCotError(
                "Khong tim thay cot du lieu so nao de tong hop."
            )

        nhom: dict[tuple[Any, ...], list[dict[str, Any]]] = {}
        for dong in doc_cac_dong(self.du_lieu):
            khoa = tuple(dong[cot] for cot in theo)
            nhom.setdefault(khoa, []).append(dong)

        def khoa_sap_xep(khoa: tuple[Any, ...]) -> tuple[Any, ...]:
            return tuple((gia_tri is None, gia_tri) for gia_tri in khoa)

        ket_qua: list[dict[str, Any]] = []
        for khoa in sorted(nhom, key=khoa_sap_xep):
            dong = dict(zip(theo, khoa))
            for cot in cot_so:
                ds = [
                    float(ban_ghi[cot])
                    for ban_ghi in nhom[khoa]
                    if ban_ghi[cot] is not None
                ]
                dong[f"{cot}_count"] = len(ds)
                dong[f"{cot}_sum"] = sum(ds)
                dong[f"{cot}_mean"] = tinh_trung_binh(ds)
                dong[f"{cot}_median"] = tinh_trung_vi(ds)
            ket_qua.append(dong)
        return pd.DataFrame(ket_qua).round(self.cau_hinh.so_chu_so_lam_tron)

    def _chuan_bi_du_lieu_lao_dong(self) -> pd.DataFrame:
        """Kiem tra tung dong, loc 2000-2024 va gan nhan 3 bac dich vu."""
        self.kiem_tra_hop_le(self.du_lieu, COT_BAT_BUOC_LAO_DONG)
        bang = self.du_lieu[COT_BAT_BUOC_LAO_DONG]
        for cot in [COT_NAM, *CHI_TIEU_LAO_DONG]:
            if not (
                pd.api.types.is_float_dtype(bang[cot])
                or pd.api.types.is_integer_dtype(bang[cot])
            ):
                raise LoiDuAnError(
                    f"Cot '{cot}' phai chua cac gia tri so thuc huu han.",
                    cot=cot,
                )

        ket_qua: list[dict[str, Any]] = []
        da_gap: set[tuple[str, int]] = set()
        nguong_thap = self.cau_hinh.nguong_thap
        nguong_cao = self.cau_hinh.nguong_cao

        for dong in doc_cac_dong(bang):
            ma = dong[COT_MA_QUOC_GIA]
            if (
                not isinstance(ma, str)
                or len(ma) != 3
                or not ma.isascii()
                or not ma.isalpha()
                or not ma.isupper()
            ):
                raise LoiDuAnError(
                    "Moi dong phai co ma quoc gia ISO-3 gom ba chu cai in hoa.",
                    cot=COT_MA_QUOC_GIA,
                )

            for cot in [COT_NAM, *CHI_TIEU_LAO_DONG]:
                x = dong[cot]
                if x is not None and not float("-inf") < float(x) < float("inf"):
                    raise LoiDuAnError(
                        f"Cot '{cot}' phai chua cac gia tri so thuc huu han.",
                        cot=cot,
                    )

            nam = dong[COT_NAM]
            if nam is None or nam % 1 != 0:
                raise LoiDuAnError(
                    "Cot 'nam' phai co nam nguyen tren moi dong.",
                    cot=COT_NAM,
                )
            if not self.cau_hinh.nam_bat_dau <= int(nam) <= self.cau_hinh.nam_ket_thuc:
                continue

            nam_int = int(nam)
            if (ma, nam_int) in da_gap:
                raise LoiDuAnError(
                    "Moi cap ma quoc gia va nam chi duoc xuat hien mot lan.",
                    cot=[COT_MA_QUOC_GIA, COT_NAM],
                )
            da_gap.add((ma, nam_int))

            for cot in [COT_LAO_DONG, COT_CHE_TAO]:
                x = dong[cot]
                if x is not None and not 0 <= float(x) <= 100:
                    raise LoiDuAnError(
                        f"Cot '{cot}' phai nam trong khoang 0-100%.",
                        cot=cot,
                    )

            dong[COT_NAM] = nam_int
            x_dv = dong[COT_LAO_DONG]
            if x_dv is None:
                nhom = None
            elif float(x_dv) < nguong_thap:
                nhom = "thap"
            elif float(x_dv) <= nguong_cao:
                nhom = "trung_binh"
            else:
                nhom = "cao"
            dong[COT_NHOM_LAO_DONG] = nhom
            ket_qua.append(dong)

        if not ket_qua:
            raise DuLieuRongError(
                "Khong co du lieu trong giai doan 2000-2024."
            )
        return pd.DataFrame(ket_qua)

    def _phan_tich_lao_dong(self) -> dict[str, object]:
        """Tinh trung binh theo nam va nhom, chenh lech va doi chieu Viet Nam."""
        du_lieu = self._chuan_bi_du_lieu_lao_dong()
        cac_dong = doc_cac_dong(du_lieu)
        cac_nam = sorted(du_lieu[COT_NAM].unique().tolist())
        bang_nhom = tinh_theo_nam_va_nhom(cac_dong, cac_nam)

        theo_nam_nhom = {
            (dong[COT_NAM], dong[COT_NHOM_LAO_DONG]): dong
            for dong in bang_nhom
        }

        chenh_lech: list[dict[str, Any]] = []
        cao_tru_thap: list[dict[str, Any]] = []
        cac_cap = [
            ("trung_binh", "thap"),
            ("cao", "trung_binh"),
            ("cao", "thap"),
        ]
        for nam in cac_nam:
            for nhom_a, nhom_b in cac_cap:
                a = theo_nam_nhom.get((nam, nhom_a), {})
                b = theo_nam_nhom.get((nam, nhom_b), {})
                dong: dict[str, Any] = {COT_NAM: nam}
                for cot in ["che_tao_trung_binh", "gdp_trung_binh"]:
                    dong[cot] = lay_chenh_lech(a.get(cot), b.get(cot))
                if nhom_a == "cao" and nhom_b == "thap":
                    cao_tru_thap.append(dong.copy())
                dong["nhom_a"] = nhom_a
                dong["nhom_b"] = nhom_b
                chenh_lech.append(dong)

        cac_bang = {
            "theo_nam_va_nhom": pd.DataFrame(bang_nhom),
            "chenh_lech_giua_nhom_theo_nam": pd.DataFrame(chenh_lech),
            "chenh_lech_cao_tru_thap_theo_nam": pd.DataFrame(cao_tru_thap),
            "doi_chieu_viet_nam": self._doi_chieu_viet_nam(du_lieu),
        }
        le = self.cau_hinh.so_chu_so_lam_tron
        ket_qua: dict[str, object] = {"so_ban_ghi_phan_tich": len(cac_dong)}
        for ten, bang in cac_bang.items():
            ket_qua[ten] = doc_cac_dong(bang.round(le))
        return ket_qua

    def doi_chieu_viet_nam(self) -> pd.DataFrame:
        """Tra ve bang doi chieu Viet Nam voi Dong Nam A va Dong A."""
        du_lieu = self._chuan_bi_du_lieu_lao_dong()
        bang = self._doi_chieu_viet_nam(du_lieu)
        return bang.round(self.cau_hinh.so_chu_so_lam_tron)

    def _doi_chieu_viet_nam(self, du_lieu: pd.DataFrame) -> pd.DataFrame:
        """So sanh quoc gia muc tieu voi cac nuoc cung nam theo tung tieu vung."""
        ma_muc_tieu = self.cau_hinh.quoc_gia_muc_tieu
        vung_doi_chieu = sorted(self.cau_hinh.tieu_vung_doi_chieu)

        viet_nam: dict[int, dict[str, Any]] = {}
        theo_vung: dict[tuple[int, str], list[dict[str, Any]]] = {}
        for dong in doc_cac_dong(du_lieu):
            nam = int(dong[COT_NAM])
            if dong[COT_MA_QUOC_GIA] == ma_muc_tieu:
                viet_nam[nam] = dong
            else:
                khoa = (nam, str(dong[COT_TIEU_VUNG]))
                theo_vung.setdefault(khoa, []).append(dong)

        chi_tieu = {
            "lao_dong": COT_LAO_DONG,
            "che_tao": COT_CHE_TAO,
            "gdp": COT_GDP,
        }
        cot_bang = [COT_NAM, COT_TIEU_VUNG, COT_NHOM_LAO_DONG, "so_quoc_gia"]
        for ten, cot in chi_tieu.items():
            cot_bang.extend(
                [
                    cot,
                    f"{ten}_trung_binh",
                    f"{ten}_so_quan_sat",
                    f"{ten}_hang_viet_nam",
                    f"chenh_lech_{ten}",
                ]
            )

        ket_qua: list[dict[str, Any]] = []
        for nam in sorted(viet_nam):
            for vung in vung_doi_chieu:
                ban_ghi = viet_nam[nam]
                cac_nuoc = theo_vung.get((nam, vung), [])
                dong: dict[str, Any] = {
                    COT_NAM: nam,
                    COT_TIEU_VUNG: vung,
                    COT_NHOM_LAO_DONG: ban_ghi[COT_NHOM_LAO_DONG],
                    "so_quoc_gia": len(cac_nuoc),
                }
                for ten, cot in chi_tieu.items():
                    gia_tri = ban_ghi[cot]
                    ds = [
                        float(nuoc[cot])
                        for nuoc in cac_nuoc
                        if nuoc[cot] is not None
                    ]
                    trung_binh = tinh_trung_binh(ds)
                    dong[cot] = gia_tri
                    dong[f"{ten}_trung_binh"] = trung_binh
                    dong[f"{ten}_so_quan_sat"] = len(ds)
                    dong[f"{ten}_hang_viet_nam"] = tinh_hang(gia_tri, ds)
                    dong[f"chenh_lech_{ten}"] = lay_chenh_lech(
                        gia_tri, trung_binh
                    )
                ket_qua.append(dong)

        bang = pd.DataFrame(ket_qua, columns=cot_bang)
        for ten in chi_tieu:
            cot_hang = f"{ten}_hang_viet_nam"
            bang[cot_hang] = bang[cot_hang].astype("Int64")
        return bang

    def tra_loi_cau_hoi_chinh(self) -> dict[str, object]:
        """Tra ve ket qua phan tich theo nhom dich vu va doi chieu Viet Nam."""
        if self.du_lieu.columns.intersection(CHI_TIEU_LAO_DONG).size:
            return self._phan_tich_lao_dong()

        cot_phan_loai = list(
            self.du_lieu.select_dtypes(exclude=["number", "datetime"]).columns
        )
        cot_nhom = self.cau_hinh.cot_nhom_chinh or (
            cot_phan_loai[-1] if cot_phan_loai else None
        )
        cot_chi_so = self.cau_hinh.cot_chi_so_chinh or (
            self.cac_cot_so[0] if self.cac_cot_so else None
        )
        if not cot_nhom or not cot_chi_so:
            raise ThieuCotError(
                "Thieu cot phan nhom hoac cot chi so de tra loi cau hoi."
            )

        self.kiem_tra_hop_le(self.du_lieu, cot_bat_buoc=[cot_nhom, cot_chi_so])
        le = self.cau_hinh.so_chu_so_lam_tron
        tong_nhom = (
            self.du_lieu.groupby(cot_nhom)[cot_chi_so]
            .sum()
            .sort_values(ascending=False)
        )
        cao_nhat = round(float(tong_nhom.iloc[0]), le)
        thap_nhat = round(float(tong_nhom.iloc[-1]), le)
        ty_so = round(cao_nhat / thap_nhat, le) if thap_nhat != 0 else 0.0
        return {
            "so_ban_ghi_phan_tich": len(self),
            "nhom_cao_nhat": str(tong_nhom.index[0]),
            "gia_tri_cao_nhat": cao_nhat,
            "nhom_thap_nhat": str(tong_nhom.index[-1]),
            "gia_tri_thap_nhat": thap_nhat,
            "ty_so_cao_tren_thap": ty_so,
        }


def tong_hop(df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
    """Gom nhom theo danh sach cot `theo` va tinh count, sum, mean, median.

    Tham so:
        df: DataFrame du lieu sach dau vao.
        theo: Danh sach ten cot dung de gom nhom.

    Tra ve:
        DataFrame ket qua tong hop da lam tron.

    Ngoai le:
        ThieuCotError: Khi `theo` rong hoac co cot khong ton tai.
    """
    return BoPhanTichToanCau(df).tong_hop_theo_nhom(theo=theo)


def tra_loi_cau_hoi(df: pd.DataFrame) -> dict[str, object]:
    """Tra ve tu dien ket qua phan tich theo nhom va doi chieu Viet Nam.

    Tham so:
        df: DataFrame du lieu sach dau vao.

    Tra ve:
        Tu dien ket qua phan tich gom it nhat 3 khoa co the xuat JSON.

    Ngoai le:
        LoiDuAnError: Khi bang rong, thieu cot hoac sai mien gia tri.
    """
    return BoPhanTichToanCau(df).tra_loi_cau_hoi_chinh()


__all__ = [
    "COT_MA_QUOC_GIA",
    "COT_TEN_QUOC_GIA",
    "COT_NAM",
    "COT_TIEU_VUNG",
    "COT_LAO_DONG",
    "COT_CHE_TAO",
    "COT_GDP",
    "COT_NHOM_LAO_DONG",
    "CHI_TIEU_LAO_DONG",
    "COT_BAT_BUOC_LAO_DONG",
    "NHOM_LAO_DONG",
    "TIEU_VUNG_DOI_CHIEU",
    "LoiDuAnError",
    "DuLieuRongError",
    "ThieuCotError",
    "CotToanGiaTriThieuError",
    "CauHinhPhanTich",
    "BoPhanTichToanCau",
    "tong_hop",
    "tra_loi_cau_hoi",
]
