from __future__ import annotations

from pathlib import Path

import pandas as pd
import yaml


# Phần 1. Các loại lỗi và tên cột dùng trong đồ án
class LoiDuAnError(Exception):
    """Ngoai le co so cho toan bo chuong trinh phan tich du lieu."""


class DuLieuRongError(LoiDuAnError):
    """Ngoai le phat ra khi bang du lieu dau vao rong."""


class ThieuCotError(LoiDuAnError):
    """Ngoai le phat ra khi thieu mot hoac nhieu cot bat buoc."""


class CotToanGiaTriThieuError(LoiDuAnError):
    """Ngoai le phat ra khi mot cot chi chua gia tri thieu (NaN)."""


COT_LAO_DONG = "ty_trong_lao_dong_dich_vu"
COT_CHE_TAO = "ty_trong_che_tao_cong_nghe"
COT_GDP = "tang_truong_gdp_binh_quan"
CHI_TIEU_LAO_DONG = [COT_LAO_DONG, COT_CHE_TAO, COT_GDP]
COT_BAT_BUOC_LAO_DONG = ["ma_iso3", "nam", "tieu_vung", *CHI_TIEU_LAO_DONG]
COT_NHOM_LAO_DONG = "nhom_lao_dong_dich_vu"
NHOM_LAO_DONG = ["thap", "trung_binh", "cao"]
TIEU_VUNG_DOI_CHIEU = ("South-eastern Asia", "Eastern Asia")


# Phần 2. Hàm phụ để tính trung bình, trung vị và thứ hạng
def doc_cac_dong(bang):
    """Chuyển DataFrame thành danh sách từ điển, dùng None cho ô thiếu."""
    bang = bang.astype(object)
    return bang.where(bang.notna(), None).to_dict("records")


def tinh_trung_binh(ds):
    if len(ds) == 0:
        return None
    return sum(ds) / len(ds)


def tinh_trung_vi(ds):
    if len(ds) == 0:
        return None
    da_sap = sorted(ds)
    giua = len(ds) // 2
    if len(ds) % 2:
        return da_sap[giua]
    return (da_sap[giua - 1] + da_sap[giua]) / 2


def lay_chenh_lech(a, b):
    if a is None or b is None:
        return None
    return a - b


def tinh_hang(gia_tri, ds):
    if gia_tri is None or len(ds) == 0:
        return None
    hang = 1
    for x in ds:
        if x > gia_tri:
            hang += 1
    return hang


def tinh_theo_nam_va_nhom(cac_dong, cac_nam):
    """Mỗi nhóm giữ số quốc gia và các giá trị của hai chỉ tiêu."""
    cac_nhom = {}
    for dong in cac_dong:
        nhom = dong[COT_NHOM_LAO_DONG]
        if nhom is None:
            continue
        khoa = (dong["nam"], nhom)
        if khoa not in cac_nhom:
            cac_nhom[khoa] = {"so_quoc_gia": 0, "che_tao": [], "gdp": []}
        tong_hop_nhom = cac_nhom[khoa]
        tong_hop_nhom["so_quoc_gia"] += 1
        for ten, cot in [("che_tao", COT_CHE_TAO), ("gdp", COT_GDP)]:
            if dong[cot] is not None:
                tong_hop_nhom[ten].append(dong[cot])

    bang = []
    for nam in cac_nam:
        for nhom in NHOM_LAO_DONG:
            if (nam, nhom) not in cac_nhom:
                continue
            g = cac_nhom[nam, nhom]
            bang.append({"nam": nam, COT_NHOM_LAO_DONG: nhom,
                         "so_quoc_gia": g["so_quoc_gia"],
                         "che_tao_trung_binh": tinh_trung_binh(g["che_tao"]),
                         "che_tao_so_quan_sat": len(g["che_tao"]),
                         "gdp_trung_binh": tinh_trung_binh(g["gdp"]),
                         "gdp_so_quan_sat": len(g["gdp"])})
    return bang


# Phần 3. Cấu hình nhóm, chỉ tiêu và số chữ số làm tròn
class CauHinhPhanTich:
    """Luu tru tham so phan tich doc tu tep cau_hinh.yaml."""

    def __init__(self, cot_nhom_chinh=None, cot_chi_so_chinh=None, so_chu_so_lam_tron=2):
        self.cot_nhom_chinh = cot_nhom_chinh
        self.cot_chi_so_chinh = cot_chi_so_chinh
        self.so_chu_so_lam_tron = so_chu_so_lam_tron

    @classmethod
    def tu_tep_yaml(cls, duong_dan: str | Path = "cau_hinh.yaml") -> CauHinhPhanTich:
        """Nap cau hinh phan tich tu tep YAML neu tep ton tai."""
        tep = Path(duong_dan)
        if not tep.exists():
            return cls()

        noi_dung = yaml.safe_load(tep.read_text(encoding="utf-8")) or {}
        if not isinstance(noi_dung, dict):
            raise LoiDuAnError("Noi dung cau_hinh.yaml phai la mot tu dien.")

        muc_pt = noi_dung.get("phan_tich", {})
        if not isinstance(muc_pt, dict):
            raise LoiDuAnError("Muc 'phan_tich' trong cau_hinh.yaml phai la tu dien.")

        return cls(
            cot_nhom_chinh=muc_pt.get("cot_nhom_chinh"),
            cot_chi_so_chinh=muc_pt.get("cot_chi_so_chinh"),
            so_chu_so_lam_tron=int(muc_pt.get("so_chu_so_lam_tron", 2)),
        )


# Phần 4. Tạo bộ phân tích và kiểm tra bảng đầu vào
class BoPhanTichToanCau:
    """Thong ke mo ta, tong hop theo nhom va phan tich dich chuyen lao dong.

    Bang lao dong co mot dong cho moi cap ma_iso3 va nam, cot tieu_vung theo
    danh muc ISO-3166 va ba cot chi tieu tinh theo phan tram.
    """

    def __init__(
        self,
        du_lieu: pd.DataFrame,
        cau_hinh: CauHinhPhanTich | None = None,
    ) -> None:
        """Khoi tao bo phan tich voi bang du lieu sach va doi tuong cau hinh."""
        self.cau_hinh = cau_hinh or CauHinhPhanTich.tu_tep_yaml()
        cot_bat_buoc = None
        if set(COT_BAT_BUOC_LAO_DONG).issubset(du_lieu.columns):
            cot_bat_buoc = COT_BAT_BUOC_LAO_DONG
        self.kiem_tra_hop_le(du_lieu, cot_bat_buoc)
        self.du_lieu = du_lieu.copy()

    def __len__(self) -> int:
        """Tra ve tong so ban ghi trong bang du lieu dang phan tich."""
        return len(self.du_lieu)

    def __repr__(self) -> str:
        """Tra ve chuoi mo ta tom tat trang thai cua BoPhanTichToanCau."""
        return (
            f"BoPhanTichToanCau(so_dong={len(self)}, "
            f"so_cot={len(self.du_lieu.columns)})"
        )

    def __getitem__(self, ten_cot: str) -> pd.Series:
        """Truy xuat nhanh mot cot du lieu theo ten cot."""
        if ten_cot not in self.du_lieu.columns:
            raise ThieuCotError(
                f"Khong tim thay cot '{ten_cot}' trong {repr(self)}."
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
        """Kiem tra tinh hop le cua bang du lieu cho cac ca bien bat buoc."""
        if df.empty:
            raise DuLieuRongError("Bang du lieu dau vao rong, khong the phan tich.")
        if not df.columns.is_unique:
            trung = df.columns[df.columns.duplicated()].unique()
            raise LoiDuAnError(f"Ten cot bi trung: {', '.join(map(str, trung))}")

        if cot_bat_buoc:
            thieu = [cot for cot in cot_bat_buoc if cot not in df.columns]
            if thieu:
                raise ThieuCotError(f"Thieu cac cot bat buoc: {', '.join(thieu)}")
            cac_cot_kiem = cot_bat_buoc
        else:
            cac_cot_kiem = list(df.columns)

        for cot in cac_cot_kiem:
            if df[cot].isna().all():
                raise CotToanGiaTriThieuError(
                    f"Cot '{cot}' chi chua gia tri thieu (NaN)."
                )

    # Phần 5. Tính thống kê mô tả và tổng hợp theo nhóm
    def thong_ke_mo_ta(self) -> dict[str, dict[str, float]]:
        """Tinh cac chi so thong ke mo ta cho toan bo cot du lieu so."""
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

    def tong_hop_theo_nhom(self, theo):
        """Gom nhóm rồi tính số lượng, tổng, trung bình và trung vị."""
        if not theo:
            raise ThieuCotError("Danh sach cot phan nhom 'theo' khong duoc rong.")
        self.kiem_tra_hop_le(self.du_lieu, cot_bat_buoc=theo)
        cot_so = [cot for cot in self.cac_cot_so if cot not in theo]
        if not cot_so:
            raise ThieuCotError("Khong tim thay cot du lieu so nao de tong hop.")

        nhom = {}
        for dong in doc_cac_dong(self.du_lieu):
            khoa = tuple(dong[cot] for cot in theo)
            if khoa not in nhom:
                nhom[khoa] = []
            nhom[khoa].append(dong)

        def khoa_sap_xep(khoa):
            return tuple((gia_tri is None, gia_tri) for gia_tri in khoa)

        ket_qua = []
        for khoa in sorted(nhom, key=khoa_sap_xep):
            dong = dict(zip(theo, khoa))
            for cot in cot_so:
                ds = []
                for ban_ghi in nhom[khoa]:
                    if ban_ghi[cot] is not None:
                        ds.append(ban_ghi[cot])
                dong[cot + "_count"] = len(ds)
                dong[cot + "_sum"] = sum(ds)
                dong[cot + "_mean"] = tinh_trung_binh(ds)
                dong[cot + "_median"] = tinh_trung_vi(ds)
            ket_qua.append(dong)
        return pd.DataFrame(ket_qua).round(self.cau_hinh.so_chu_so_lam_tron)

    # Phần 6. Chia nhóm lao động và tính chênh lệch theo năm
    def _chuan_bi_du_lieu_lao_dong(self):
        """Kiểm tra từng dòng và phân nhóm lao động dịch vụ."""
        self.kiem_tra_hop_le(self.du_lieu, COT_BAT_BUOC_LAO_DONG)
        bang = self.du_lieu[COT_BAT_BUOC_LAO_DONG]
        for cot in ["nam"] + CHI_TIEU_LAO_DONG:
            if not pd.api.types.is_float_dtype(bang[cot]) and not pd.api.types.is_integer_dtype(bang[cot]):
                raise LoiDuAnError(f"Cot '{cot}' phai chua cac gia tri so thuc huu han.")

        ket_qua = []
        da_gap = set()
        for dong in doc_cac_dong(bang):
            ma = dong["ma_iso3"]
            if not isinstance(ma, str) or len(ma) != 3:
                raise LoiDuAnError("Moi dong phai co ma quoc gia ISO-3 gom ba chu cai in hoa.")
            for chu in ma:
                if chu < "A" or chu > "Z":
                    raise LoiDuAnError("Moi dong phai co ma quoc gia ISO-3 gom ba chu cai in hoa.")

            for cot in ["nam"] + CHI_TIEU_LAO_DONG:
                x = dong[cot]
                if x is not None and not float("-inf") < x < float("inf"):
                    raise LoiDuAnError(f"Cot '{cot}' phai chua cac gia tri so thuc huu han.")

            nam = dong["nam"]
            if nam is None or nam % 1 != 0:
                raise LoiDuAnError("Cot 'nam' phai co nam nguyen tren moi dong.")
            if not 2000 <= nam <= 2024:
                continue

            nam = int(nam)
            if (ma, nam) in da_gap:
                raise LoiDuAnError("Moi cap ma quoc gia va nam chi duoc xuat hien mot lan.")
            da_gap.add((ma, nam))
            for cot in [COT_LAO_DONG, COT_CHE_TAO]:
                x = dong[cot]
                if x is not None and not 0 <= x <= 100:
                    raise LoiDuAnError(f"Cot '{cot}' phai nam trong khoang 0–100%.")

            dong["nam"] = nam
            x = dong[COT_LAO_DONG]
            if x is None:
                nhom = None
            elif x < 40:
                nhom = "thap"
            elif x <= 60:
                nhom = "trung_binh"
            else:
                nhom = "cao"
            dong[COT_NHOM_LAO_DONG] = nhom
            ket_qua.append(dong)
        if len(ket_qua) == 0:
            raise DuLieuRongError("Khong co du lieu trong giai doan 2000–2024.")
        return pd.DataFrame(ket_qua)

    def _phan_tich_lao_dong(self):
        """Tính trung bình theo năm và nhóm, rồi đối chiếu Việt Nam."""
        du_lieu = self._chuan_bi_du_lieu_lao_dong()
        cac_dong = doc_cac_dong(du_lieu)
        cac_nam = sorted(du_lieu["nam"].unique().tolist())
        bang_nhom = tinh_theo_nam_va_nhom(cac_dong, cac_nam)
        theo_nam_nhom = {}
        for dong in bang_nhom:
            theo_nam_nhom[dong["nam"], dong[COT_NHOM_LAO_DONG]] = dong

        chenh_lech = []
        cao_tru_thap = []
        cac_cap = [("trung_binh", "thap"), ("cao", "trung_binh"), ("cao", "thap")]
        for nam in cac_nam:
            for nhom_a, nhom_b in cac_cap:
                a = theo_nam_nhom.get((nam, nhom_a), {})
                b = theo_nam_nhom.get((nam, nhom_b), {})
                dong = {"nam": nam}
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
        ket_qua = {"so_ban_ghi_phan_tich": len(cac_dong)}
        for ten, bang in cac_bang.items():
            ket_qua[ten] = doc_cac_dong(bang.round(self.cau_hinh.so_chu_so_lam_tron))
        return ket_qua

    # Phần 7. Đối chiếu Việt Nam với Đông Nam Á và Đông Á
    def doi_chieu_viet_nam(self) -> pd.DataFrame:
        """Tra ve bang doi chieu Viet Nam voi Dong Nam A va Dong A.

        Moi dong ung voi mot nam va mot tieu vung. Trung binh tinh tu cac
        nuoc khac co du lieu. Chenh lech la gia tri Viet Nam tru trung binh
        cua tieu vung, tinh theo diem phan tram.
        """
        du_lieu = self._chuan_bi_du_lieu_lao_dong()
        bang = self._doi_chieu_viet_nam(du_lieu)
        return bang.round(self.cau_hinh.so_chu_so_lam_tron)

    @staticmethod
    def _doi_chieu_viet_nam(du_lieu):
        """So sánh Việt Nam với các nước cùng năm trong từng tiểu vùng."""
        viet_nam = {}
        theo_vung = {}
        for dong in doc_cac_dong(du_lieu):
            nam = dong["nam"]
            if dong["ma_iso3"] == "VNM":
                viet_nam[nam] = dong
            else:
                khoa = (nam, dong["tieu_vung"])
                if khoa not in theo_vung:
                    theo_vung[khoa] = []
                theo_vung[khoa].append(dong)

        chi_tieu = {"lao_dong": COT_LAO_DONG, "che_tao": COT_CHE_TAO, "gdp": COT_GDP}
        cot_bang = ["nam", "tieu_vung", COT_NHOM_LAO_DONG, "so_quoc_gia"]
        for ten, cot in chi_tieu.items():
            cot_bang.extend([cot, f"{ten}_trung_binh", f"{ten}_so_quan_sat",
                             f"{ten}_hang_viet_nam", f"chenh_lech_{ten}"])
        ket_qua = []
        for nam in sorted(viet_nam):
            for vung in sorted(TIEU_VUNG_DOI_CHIEU):
                ban_ghi = viet_nam[nam]
                cac_nuoc = theo_vung.get((nam, vung), [])
                dong = {"nam": nam, "tieu_vung": vung,
                        COT_NHOM_LAO_DONG: ban_ghi[COT_NHOM_LAO_DONG],
                        "so_quoc_gia": len(cac_nuoc)}
                for ten, cot in chi_tieu.items():
                    gia_tri = ban_ghi[cot]
                    ds = []
                    for nuoc in cac_nuoc:
                        if nuoc[cot] is not None:
                            ds.append(nuoc[cot])
                    trung_binh = tinh_trung_binh(ds)
                    dong[cot] = gia_tri
                    dong[f"{ten}_trung_binh"] = trung_binh
                    dong[f"{ten}_so_quan_sat"] = len(ds)
                    dong[f"{ten}_hang_viet_nam"] = tinh_hang(gia_tri, ds)
                    dong[f"chenh_lech_{ten}"] = lay_chenh_lech(gia_tri, trung_binh)
                ket_qua.append(dong)

        bang = pd.DataFrame(ket_qua, columns=cot_bang)
        for ten in chi_tieu:
            cot = f"{ten}_hang_viet_nam"
            bang[cot] = bang[cot].astype("Int64")
        return bang

    # Phần 8. Chọn cách trả lời câu hỏi phân tích
    def tra_loi_cau_hoi_chinh(self) -> dict[str, object]:
        """Tra ve so lieu theo nhom va doi chieu Viet Nam theo tung nam.

        Chenh lech tinh theo diem phan tram. Khi doi chieu, so quan sat
        dem cac nuoc co du lieu trong tieu vung, tru Viet Nam.
        """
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

        tong_theo_nhom = (
            self.du_lieu.groupby(cot_nhom)[cot_chi_so]
            .sum()
            .sort_values(ascending=False)
        )
        nhom_cao_nhat = str(tong_theo_nhom.index[0])
        nhom_thap_nhat = str(tong_theo_nhom.index[-1])
        gia_tri_cao_nhat = round(float(tong_theo_nhom.iloc[0]), le)
        gia_tri_thap_nhat = round(float(tong_theo_nhom.iloc[-1]), le)
        ty_so = (
            round(gia_tri_cao_nhat / gia_tri_thap_nhat, le)
            if gia_tri_thap_nhat != 0
            else 0.0
        )

        return {
            "so_ban_ghi_phan_tich": len(self),
            "nhom_cao_nhat": nhom_cao_nhat,
            "gia_tri_cao_nhat": gia_tri_cao_nhat,
            "nhom_thap_nhat": nhom_thap_nhat,
            "gia_tri_thap_nhat": gia_tri_thap_nhat,
            "ty_so_cao_tren_thap": ty_so,
        }


# Phần 9. Hai hàm gọi từ bên ngoài lớp
def tong_hop(df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
    """Gom nhom theo cac cot trong `theo` va tra ve mot DataFrame.

    Moi cot so co bon thong ke: so gia tri hop le, tong, trung binh va trung vi.
    """
    bo_phan_tich = BoPhanTichToanCau(df)
    return bo_phan_tich.tong_hop_theo_nhom(theo=theo)


def tra_loi_cau_hoi(df: pd.DataFrame) -> dict[str, object]:
    """Tra ve ket qua theo nam, chenh lech giua nhom va doi chieu Viet Nam.

    Voi du lieu lao dong, ket qua la cac danh sach ban ghi co the luu vao JSON.
    """
    bo_phan_tich = BoPhanTichToanCau(df)
    return bo_phan_tich.tra_loi_cau_hoi_chinh()
