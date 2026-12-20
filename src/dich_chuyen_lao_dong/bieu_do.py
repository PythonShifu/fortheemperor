"""Vẽ ba biểu đồ từ dữ liệu sạch và lưu dưới dạng PNG."""

from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd
from matplotlib.figure import Figure

from .phan_tich import (
    COT_BAT_BUOC_LAO_DONG,
    COT_CHE_TAO,
    COT_GDP,
    COT_NAM,
    COT_NHOM_LAO_DONG,
    COT_TIEU_VUNG,
    TIEU_VUNG_DOI_CHIEU,
    BoPhanTichToanCau,
)

THU_MUC_HINH = Path("ket_qua") / "hinh"
NGUON_MAC_DINH = "Nguồn: World Bank WDI (CC BY 4.0) và ISO-3166 (CC BY-SA 4.0)"
MAU = ["#006980", "#a44f00", "#6942a0"]


class BieuDo(ABC):
    """Mỗi biểu đồ nhận các dòng đã tổng hợp và trả về một hình Matplotlib."""

    @abstractmethod
    def ve(self, bang: list[dict]) -> Figure:
        """Vẽ hình mà chưa ghi ra đĩa."""

    @staticmethod
    def dinh_dang(truc, tieu_de: str, huong_luoi: str) -> None:
        """Đặt tiêu đề và lưới phía sau dữ liệu."""
        truc.set_title(tieu_de, pad=12, fontsize=12, color="#142942", weight="bold")
        truc.set_axisbelow(True)
        truc.grid(axis=huong_luoi, color="#dce3e8", linewidth=0.8)
        truc.spines[["top", "right"]].set_visible(False)
        truc.spines[["left", "bottom"]].set_color("#aebbc6")
        truc.tick_params(length=0, pad=6, labelsize=10)


class BieuDoTheoNhom(BieuDo):
    """Dùng cùng cách vẽ đường cho tỷ trọng chế tạo và tăng trưởng GDP."""

    def __init__(self, cot: str, tieu_de: str, don_vi: str) -> None:
        self.cot = cot
        self.tieu_de = tieu_de
        self.don_vi = don_vi

    def ve(self, bang: list[dict]) -> Figure:
        """Giữ khoảng trống trên đường biểu diễn ở những năm thiếu số liệu."""
        hinh = Figure(figsize=(10, 5.6))
        truc = hinh.subplots()
        hinh.subplots_adjust(left=0.09, right=0.97, top=0.82, bottom=0.21)
        self.dinh_dang(truc, self.tieu_de, "y")
        truc.set(xlabel="Năm", ylabel=self.don_vi)

        theo_nam = {}
        for dong in bang:
            nam = int(dong[COT_NAM])
            nhom = dong[COT_NHOM_LAO_DONG]
            theo_nam[nhom, nam] = dong[self.cot]

        if bang:
            nam_co_du_lieu = [int(dong[COT_NAM]) for dong in bang]
            cac_nam = list(range(min(nam_co_du_lieu), max(nam_co_du_lieu) + 1))
            # Chia đều tối đa 8 khoảng và luôn hiện năm đầu, năm cuối.
            so_khoang = min(8, len(cac_nam) - 1)
            if so_khoang == 0:
                truc.set_xticks(cac_nam)
                truc.set_xlim(cac_nam[0] - 0.5, cac_nam[0] + 0.5)
            else:
                buoc = (len(cac_nam) - 1) / so_khoang
                truc.set_xticks([cac_nam[round(i * buoc)] for i in range(so_khoang + 1)])
                truc.margins(x=0.025, y=0.12)

            cac_nhom = [
                ("thap", "Thấp (< 40%)", "o"),
                ("trung_binh", "Trung bình (40–60%)", "s"),
                ("cao", "Cao (> 60%)", "^"),
            ]
            for (ma, nhan, dau), mau in zip(cac_nhom, MAU):
                gia_tri = [theo_nam.get((ma, nam)) for nam in cac_nam]
                if any(pd.notna(x) for x in gia_tri):
                    truc.plot(cac_nam, gia_tri, label=nhan, color=mau,
                              marker=dau, markersize=5, linewidth=2)

        if truc.lines:
            hinh.legend(loc="upper center", bbox_to_anchor=(0.5, 0.995),
                        ncol=3, frameon=False, title="Tỷ trọng lao động dịch vụ")
        else:
            truc.text(0.5, 0.5, "Chưa có quan sát cho chỉ tiêu này",
                      transform=truc.transAxes, ha="center")
        return hinh


class BieuDoDoiChieu(BieuDo):
    """So sánh Việt Nam với hai tiểu vùng trong năm gần nhất có dữ liệu."""

    def ve(self, bang: list[dict]) -> Figure:
        """Vẽ hai bộ cột ngang với đơn vị và thang đo riêng."""
        hinh = Figure(figsize=(11, 5.5))
        if not bang:
            hinh.suptitle("Việt Nam trong khu vực")
            hinh.text(0.5, 0.5, "Chưa có quan sát cho Việt Nam", ha="center")
            return hinh

        nam = max(int(dong[COT_NAM]) for dong in bang)
        theo_vung = {}
        for dong in bang:
            if int(dong[COT_NAM]) == nam:
                theo_vung[dong[COT_TIEU_VUNG]] = dong

        hinh.suptitle(f"Việt Nam trong khu vực năm {nam}", fontsize=16,
                      weight="bold", color="#142942", y=0.96)
        hai_truc = hinh.subplots(1, 2)
        hinh.subplots_adjust(left=0.15, right=0.975, bottom=0.24, top=0.79, wspace=0.6)
        chi_tieu = [
            (COT_CHE_TAO, "che_tao", "Chế tạo công nghệ trung bình và cao",
             "% giá trị gia tăng ngành chế tạo"),
            (COT_GDP, "gdp", "Tăng trưởng GDP bình quân đầu người", "%/năm"),
        ]
        viet_nam = theo_vung.get(TIEU_VUNG_DOI_CHIEU[0]) or theo_vung[TIEU_VUNG_DOI_CHIEU[1]]
        for truc, (cot, ten, tieu_de, don_vi) in zip(hai_truc, chi_tieu):
            self.dinh_dang(truc, tieu_de, "x")
            truc.set_xlabel(don_vi)
            nhan = ["Việt Nam"]
            gia_tri = [viet_nam[cot]]
            for ma, vung in zip(TIEU_VUNG_DOI_CHIEU, ["Đông Nam Á", "Đông Á"]):
                dong = theo_vung.get(ma, {})
                so_nuoc = dong.get(ten + "_so_quan_sat", 0)
                nhan.append(f"TB {vung}\n(n = {so_nuoc})")
                gia_tri.append(dong.get(ten + "_trung_binh"))

            do_rong = [float(x) if pd.notna(x) else float("nan") for x in gia_tri]
            cac_cot = truc.barh(nhan, do_rong, color=MAU, height=0.58)
            truc.invert_yaxis()
            truc.axvline(0, color="#677889", linewidth=0.8)
            truc.margins(x=0.25)
            for thanh, x in zip(cac_cot, gia_tri):
                y = thanh.get_y() + thanh.get_height() / 2
                if pd.isna(x):
                    truc.text(0.5, y, "Thiếu dữ liệu", ha="center", va="center",
                              transform=truc.get_yaxis_transform(), color="#525d69")
                else:
                    chu = f"{x:.2f}".replace(".", ",")
                    truc.annotate(chu, (x, y), xytext=(5 if x >= 0 else -5, 0),
                                  textcoords="offset points", va="center",
                                  ha="left" if x >= 0 else "right", weight="bold")

        hinh.text(0.035, 0.09, "n là số nền kinh tế có số liệu cho từng chỉ tiêu. "
                  "Trung bình Đông Nam Á không bao gồm Việt Nam.", fontsize=10)
        return hinh


class BoVeBieuDo:
    """Tổng hợp dữ liệu một lần và xuất ba hình theo thứ tự của báo cáo."""

    def __init__(
        self,
        df: pd.DataFrame,
        nguon: str = NGUON_MAC_DINH,
        dpi: int = 200,
    ) -> None:
        bo_phan_tich = BoPhanTichToanCau(df)
        bo_phan_tich.kiem_tra_hop_le(df, COT_BAT_BUOC_LAO_DONG)
        ket_qua = bo_phan_tich.tra_loi_cau_hoi_chinh()
        self.theo_nhom = list(ket_qua["theo_nam_va_nhom"])
        self.doi_chieu = list(ket_qua["doi_chieu_viet_nam"])
        self.nguon = nguon
        self.dpi = max(150, int(dpi))

    def _ve_theo_nhom(self, cot: str, tieu_de: str, don_vi: str) -> Figure:
        """Vẽ một chỉ tiêu theo ba nhóm lao động dịch vụ."""
        return BieuDoTheoNhom(cot, tieu_de, don_vi).ve(self.theo_nhom)

    def _ve_doi_chieu(self) -> Figure:
        """Vẽ hai chỉ tiêu của Việt Nam và hai tiểu vùng."""
        return BieuDoDoiChieu().ve(self.doi_chieu)

    def ve_bieu_do(self, thu_muc_ra: str | Path = THU_MUC_HINH) -> list[Path]:
        """Chỉ thay hình cũ sau khi đã ghi thành công cả ba tệp tạm."""
        thu_muc = Path(thu_muc_ra)
        thu_muc.mkdir(parents=True, exist_ok=True)
        cac_hinh = {
            "01_che_tao_theo_nhom.png": self._ve_theo_nhom(
                "che_tao_trung_binh",
                "Tỷ trọng chế tạo công nghệ trung bình và cao theo năm",
                "% giá trị gia tăng ngành chế tạo",
            ),
            "02_tang_truong_gdp_theo_nhom.png": self._ve_theo_nhom(
                "gdp_trung_binh",
                "Tăng trưởng GDP thực bình quân đầu người theo năm",
                "%/năm",
            ),
            "03_doi_chieu_viet_nam.png": self._ve_doi_chieu(),
        }
        with TemporaryDirectory(dir=thu_muc) as tam:
            for ten, hinh in cac_hinh.items():
                if self.nguon:
                    hinh.text(0.035, 0.035, self.nguon, fontsize=9, color="#525d69")
                hinh.savefig(Path(tam) / ten, dpi=self.dpi, facecolor="white")
            for ten in cac_hinh:
                (Path(tam) / ten).replace(thu_muc / ten)
        return [thu_muc / ten for ten in cac_hinh]


def ve_bieu_do(df: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]:
    """Nhận bảng sạch và trả về đường dẫn của ba hình PNG đã lưu."""
    return BoVeBieuDo(df).ve_bieu_do(thu_muc_ra)


__all__ = ["BieuDo", "BieuDoTheoNhom", "BieuDoDoiChieu", "BoVeBieuDo", "ve_bieu_do"]
