
"""Vẽ các chỉ tiêu chế tạo và tăng trưởng theo nhóm lao động dịch vụ."""

from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd
from matplotlib.figure import Figure
from matplotlib.ticker import MaxNLocator

from .phan_tich import (
    COT_BAT_BUOC_LAO_DONG, COT_CHE_TAO, COT_GDP, COT_NHOM_LAO_DONG,
    TIEU_VUNG_DOI_CHIEU, BoPhanTichToanCau,
)


THU_MUC_HINH = Path(__file__).resolve().parents[2] / "ket_qua" / "hinh"


class BoVeBieuDo:
    """Vẽ từ bảng sạch, mỗi dòng là một quốc gia trong một năm."""

    def __init__(self, df: pd.DataFrame, nguon: str = "") -> None:
        bo_phan_tich = BoPhanTichToanCau(df)
        bo_phan_tich.kiem_tra_hop_le(df, COT_BAT_BUOC_LAO_DONG)
        ket_qua = bo_phan_tich.tra_loi_cau_hoi_chinh()
        self.theo_nhom = ket_qua["theo_nam_va_nhom"]
        self.doi_chieu = ket_qua["doi_chieu_viet_nam"]
        self.nguon = nguon

    def _ve_theo_nhom(self, cot, tieu_de, don_vi):
        """Vẽ một đường cho mỗi nhóm, chừa khoảng trống ở năm thiếu."""
        hinh = Figure(figsize=(9, 5))
        ax = hinh.subplots()
        ax.set(title=tieu_de, xlabel="Năm", ylabel=don_vi)
        ax.grid(axis="y", alpha=0.25)
        ax.xaxis.set_major_locator(MaxNLocator(integer=True))
        cac_nhom = [
            ("thap", "Thấp (< 40%)", "#006980", "o"),
            ("trung_binh", "Trung bình (40–60%)", "#a44f00", "s"),
            ("cao", "Cao (> 60%)", "#6942a0", "^"),
        ]
        if self.theo_nhom:
            cac_nam = []
            theo_ma = {}
            for dong in self.theo_nhom:
                nam = dong["nam"]
                cach_gom = dong[COT_NHOM_LAO_DONG]
                theo_ma[cach_gom, nam] = dong[cot]
                cac_nam.append(nam)
            cac_nam = range(min(cac_nam), max(cac_nam) + 1)
            if len(cac_nam) == 1:
                ax.set_xlim(cac_nam[0] - 0.5, cac_nam[0] + 0.5)
                ax.set_xticks([cac_nam[0]])
            for ma, nhan, mau, dau in cac_nhom:
                gia_tri = []
                co_quan_sat = False
                for nam in cac_nam:
                    x = theo_ma.get((ma, nam))
                    if x is not None:
                        co_quan_sat = True
                    gia_tri.append(x)
                if co_quan_sat:
                    ax.plot(cac_nam, gia_tri, marker=dau, color=mau, label=nhan)
        if ax.lines:
            ax.legend(title="Tỷ trọng lao động dịch vụ")
        else:
            ax.text(0.5, 0.5, "Chưa có quan sát cho chỉ tiêu này",
                    transform=ax.transAxes, ha="center")
        return hinh

    def _ve_doi_chieu(self):
        """Vẽ Việt Nam và hai tiểu vùng ở năm cuối có bản ghi Việt Nam."""
        hinh = Figure(figsize=(10, 5))
        if not self.doi_chieu:
            hinh.suptitle("Việt Nam trong tương quan khu vực")
            hinh.text(0.5, 0.5, "Chưa có quan sát cho Việt Nam", ha="center")
            return hinh

        nam = max(dong["nam"] for dong in self.doi_chieu)
        theo_vung = {}
        for dong in self.doi_chieu:
            if dong["nam"] == nam:
                theo_vung[dong["tieu_vung"]] = dong
        hinh.suptitle(f"Việt Nam trong tương quan khu vực · {nam}")
        cac_truc = hinh.subplots(1, 2)
        chi_tieu = [
            (COT_CHE_TAO, "che_tao_trung_binh", "Chế tạo công nghệ trung bình–cao",
             "% giá trị gia tăng ngành chế tạo"),
            (COT_GDP, "gdp_trung_binh", "Tăng trưởng GDP bình quân đầu người", "%/năm"),
        ]
        nhan = ["Việt Nam", "TB Đông Nam Á¹", "TB Đông Á"]
        for ax, (cot_vn, cot_vung, tieu_de, don_vi) in zip(cac_truc, chi_tieu):
            gia_tri = [theo_vung[TIEU_VUNG_DOI_CHIEU[0]][cot_vn]]
            for vung in TIEU_VUNG_DOI_CHIEU:
                gia_tri.append(theo_vung[vung][cot_vung])
            chieu_rong = []
            nhan_cot = []
            for x in gia_tri:
                chieu_rong.append(float("nan") if x is None else x)
                nhan_cot.append("" if x is None else f"{x:.2f}")
            cot = ax.barh(nhan, chieu_rong, color=["#006980", "#cc8446", "#977bb4"])
            ax.bar_label(cot, labels=nhan_cot, padding=3)
            for i, x in enumerate(gia_tri):
                if x is None:
                    ax.text(0, i, "Thiếu dữ liệu", va="center", fontsize=9)
            ax.invert_yaxis()
            ax.axvline(0, color="gray", linewidth=0.7)
            ax.set(title=tieu_de, xlabel=don_vi)
            ax.margins(x=0.2)
        hinh.text(0.02, 0.075, "¹ Trung bình Đông Nam Á chỉ tính các nước khác Việt Nam.",
                  fontsize=9)
        return hinh

    def ve_bieu_do(self, thu_muc: str | Path = THU_MUC_HINH) -> list[Path]:
        """Lưu ba PNG ở 200 dpi và trả về đường dẫn theo thứ tự vẽ."""
        thu_muc = Path(thu_muc)
        thu_muc.mkdir(parents=True, exist_ok=True)
        cac_hinh = {
            "01_che_tao_theo_nhom.png": self._ve_theo_nhom(
                "che_tao_trung_binh", "Tỷ trọng chế tạo công nghệ trung bình–cao theo nhóm",
                "% giá trị gia tăng ngành chế tạo"),
            "02_tang_truong_gdp_theo_nhom.png": self._ve_theo_nhom(
                "gdp_trung_binh", "Tăng trưởng GDP bình quân đầu người theo nhóm", "%/năm"),
            "03_doi_chieu_viet_nam.png": self._ve_doi_chieu(),
        }
        with TemporaryDirectory(dir=thu_muc) as tam:
            for ten, hinh in cac_hinh.items():
                if self.nguon:
                    hinh.text(0.02, 0.025, self.nguon, fontsize=9)
                hinh.tight_layout(rect=(0, 0.12, 1, 0.98))
                hinh.savefig(Path(tam) / ten, dpi=200, facecolor="white")
            for ten in cac_hinh:
                (Path(tam) / ten).replace(thu_muc / ten)
        return [thu_muc / ten for ten in cac_hinh]


def ve_bieu_do(df: pd.DataFrame, thu_muc: str | Path = THU_MUC_HINH,
               nguon: str = "") -> list[Path]:
    """Xuất hai biểu đồ theo nhóm và một biểu đồ đối chiếu khu vực."""
    return BoVeBieuDo(df, nguon=nguon).ve_bieu_do(thu_muc)
