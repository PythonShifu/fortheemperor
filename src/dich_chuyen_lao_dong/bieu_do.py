"""Ve va xuat 3 bieu do PNG dat chuan >= 150 dpi (khong plt.show)."""

from __future__ import annotations

from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd
from matplotlib.figure import Figure
from matplotlib.ticker import MaxNLocator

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
NGUON_MAC_DINH = "Nguon: World Bank WDI (CC BY 4.0) & ISO-3166 (CC BY-SA 4.0)"


class BoVeBieuDo:
    """Xay dung va luu 3 bieu do tu bang du lieu sach quoc gia-nam."""

    def __init__(
        self,
        df: pd.DataFrame,
        nguon: str = NGUON_MAC_DINH,
        dpi: int = 200,
    ) -> None:
        bo_phan_tich = BoPhanTichToanCau(df)
        bo_phan_tich.kiem_tra_hop_le(df, COT_BAT_BUOC_LAO_DONG)
        ket_qua = bo_phan_tich.tra_loi_cau_hoi_chinh()
        self.theo_nhom: list[dict] = list(ket_qua["theo_nam_va_nhom"])  # type: ignore[arg-type]
        self.doi_chieu: list[dict] = list(ket_qua["doi_chieu_viet_nam"])  # type: ignore[arg-type]
        self.nguon: str = nguon
        self.dpi: int = max(150, int(dpi))

    def _ve_theo_nhom(
        self, cot: str, tieu_de: str, don_vi: str
    ) -> Figure:
        """Ve duong trung binh theo nam cho 3 nhom lao dong dich vu."""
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
            cac_nam_raw: list[int] = []
            theo_ma: dict[tuple[str, int], float | None] = {}
            for dong in self.theo_nhom:
                nam = int(dong[COT_NAM])
                cach_gom = str(dong[COT_NHOM_LAO_DONG])
                theo_ma[(cach_gom, nam)] = dong[cot]
                cac_nam_raw.append(nam)
            day_nam = list(range(min(cac_nam_raw), max(cac_nam_raw) + 1))
            if len(day_nam) == 1:
                ax.set_xlim(day_nam[0] - 0.5, day_nam[0] + 0.5)
                ax.set_xticks([day_nam[0]])
            for ma, nhan, mau, dau in cac_nhom:
                gia_tri: list[float | None] = []
                co_quan_sat = False
                for nam in day_nam:
                    x = theo_ma.get((ma, nam))
                    if x is not None:
                        co_quan_sat = True
                    gia_tri.append(x)
                if co_quan_sat:
                    ax.plot(
                        day_nam, gia_tri, marker=dau, color=mau, label=nhan
                    )
        if ax.lines:
            ax.legend(title="Tỷ trọng lao động dịch vụ")
        else:
            ax.text(
                0.5,
                0.5,
                "Chưa có quan sát cho chỉ tiêu này",
                transform=ax.transAxes,
                ha="center",
            )
        return hinh

    def _ve_doi_chieu(self) -> Figure:
        """Ve bieu do cot ngang doi chieu Viet Nam voi Dong Nam A va Dong A."""
        hinh = Figure(figsize=(10, 5))
        if not self.doi_chieu:
            hinh.suptitle("Việt Nam trong tương quan khu vực")
            hinh.text(0.5, 0.5, "Chưa có quan sát cho Việt Nam", ha="center")
            return hinh

        nam = max(int(dong[COT_NAM]) for dong in self.doi_chieu)
        theo_vung = {
            str(dong[COT_TIEU_VUNG]): dong
            for dong in self.doi_chieu
            if int(dong[COT_NAM]) == nam
        }
        hinh.suptitle(f"Việt Nam trong tương quan khu vực · {nam}")
        cac_truc = hinh.subplots(1, 2)
        chi_tieu = [
            (
                COT_CHE_TAO,
                "che_tao_trung_binh",
                "Chế tạo công nghệ trung bình–cao",
                "% giá trị gia tăng ngành chế tạo",
            ),
            (
                COT_GDP,
                "gdp_trung_binh",
                "Tăng trưởng GDP bình quân đầu người",
                "%/năm",
            ),
        ]
        nhan = ["Việt Nam", "TB Đông Nam Á¹", "TB Đông Á"]
        for ax, (cot_vn, cot_vung, tieu_de, don_vi) in zip(
            cac_truc, chi_tieu
        ):
            gia_tri = [theo_vung[TIEU_VUNG_DOI_CHIEU[0]][cot_vn]]
            for vung in TIEU_VUNG_DOI_CHIEU:
                gia_tri.append(theo_vung[vung][cot_vung])
            chieu_rong = [
                float("nan") if x is None else float(x) for x in gia_tri
            ]
            nhan_cot = [
                "" if x is None else f"{float(x):.2f}" for x in gia_tri
            ]
            cot_bar = ax.barh(
                nhan, chieu_rong, color=["#006980", "#cc8446", "#977bb4"]
            )
            ax.bar_label(cot_bar, labels=nhan_cot, padding=3)
            for idx, x in enumerate(gia_tri):
                if x is None:
                    ax.text(0, idx, "Thiếu dữ liệu", va="center", fontsize=9)
            ax.invert_yaxis()
            ax.axvline(0, color="gray", linewidth=0.7)
            ax.set(title=tieu_de, xlabel=don_vi)
            ax.margins(x=0.2)
        hinh.text(
            0.02,
            0.075,
            "¹ Trung bình Đông Nam Á chỉ tính các nước khác Việt Nam.",
            fontsize=9,
        )
        return hinh

    def ve_bieu_do(self, thu_muc_ra: str | Path = THU_MUC_HINH) -> list[Path]:
        """Luu ba tep PNG (>= 150 dpi) va tra ve danh sach duong dan."""
        thu_muc = Path(thu_muc_ra)
        thu_muc.mkdir(parents=True, exist_ok=True)
        cac_hinh = {
            "01_che_tao_theo_nhom.png": self._ve_theo_nhom(
                "che_tao_trung_binh",
                "Tỷ trọng chế tạo công nghệ trung bình–cao theo nhóm",
                "% giá trị gia tăng ngành chế tạo",
            ),
            "02_tang_truong_gdp_theo_nhom.png": self._ve_theo_nhom(
                "gdp_trung_binh",
                "Tăng trưởng GDP bình quân đầu người theo nhóm",
                "%/năm",
            ),
            "03_doi_chieu_viet_nam.png": self._ve_doi_chieu(),
        }
        with TemporaryDirectory(dir=thu_muc) as tam:
            for ten, hinh in cac_hinh.items():
                if self.nguon:
                    hinh.text(0.02, 0.025, self.nguon, fontsize=9)
                hinh.tight_layout(rect=(0, 0.12, 1, 0.98))
                hinh.savefig(Path(tam) / ten, dpi=self.dpi, facecolor="white")
            for ten in cac_hinh:
                (Path(tam) / ten).replace(thu_muc / ten)
        return [thu_muc / ten for ten in cac_hinh]


def ve_bieu_do(df: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]:
    """Xuat 3 bieu do PNG tu bang du lieu sach vao thu muc chi dinh.

    Tham so:
        df: DataFrame du lieu sach gom cac cot chuan.
        thu_muc_ra: Duong dan thu muc luu cac tep PNG dau ra.

    Tra ve:
        Danh sach doi tuong Path cua 3 tep PNG da tao.

    Ngoai le:
        ThieuCotError: Khi df thieu cot bat buoc.
    """
    return BoVeBieuDo(df).ve_bieu_do(thu_muc_ra)


__all__ = ["BoVeBieuDo", "ve_bieu_do"]
