"""Cac lop co so va he thong ngoai le rieng cho goi dich_chuyen_lao_dong."""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Iterable
from pathlib import Path

import pandas as pd


class LoiDuLieuError(Exception):
    """Ngoai le goc cho moi loi lien quan den du lieu dau vao va xu ly.

    Tham so:
        thong_diep: Mo ta ngan gon nguyen nhan loi.
        tep: Duong dan tep xay ra loi (neu co).
        cot: Ten cot lien quan den loi (neu co).

    Tra ve:
        Khong tra ve gia tri.

    Ngoai le:
        Khong phat sinh ngoai le khac.
    """

    def __init__(
        self,
        thong_diep: str,
        tep: str | Path | None = None,
        cot: str | list[str] | None = None,
    ) -> None:
        self.thong_diep: str = thong_diep
        self.tep: str = str(tep) if tep is not None else ""
        self.cot: str = (
            ", ".join(cot) if isinstance(cot, list) else (cot or "")
        )
        chi_tiet: list[str] = []
        if self.tep:
            chi_tiet.append(f"tep='{self.tep}'")
        if self.cot:
            chi_tiet.append(f"cot='{self.cot}'")
        hau_to = f" ({', '.join(chi_tiet)})" if chi_tiet else ""
        super().__init__(f"{self.thong_diep}{hau_to}")


class ThieuCotError(LoiDuLieuError):
    """Ngoai le phat sinh khi bang du lieu thieu cot bat buoc.

    Tham so:
        tep: Duong dan tep hoac ten bang bi thieu cot.
        cot: Ten mot cot hoac danh sach cac cot bi thieu.

    Tra ve:
        Khong tra ve gia tri.

    Ngoai le:
        Khong phat sinh ngoai le khac.
    """

    def __init__(
        self,
        tep: str | Path,
        cot: str | list[str],
    ) -> None:
        super().__init__(
            thong_diep="Thieu cot bat buoc trong du lieu",
            tep=tep,
            cot=cot,
        )


class LoiKhoaGhepError(LoiDuLieuError):
    """Ngoai le phat sinh khi khoa ghep rong, trung lap hoac khong khop.

    Tham so:
        tep: Duong dan tep hoac ten bang xay ra loi khoa ghep.
        cot: Ten cot khoa ghep bi loi.
        chi_tiet: Mo ta bo sung ve loi khoa ghep.

    Tra ve:
        Khong tra ve gia tri.

    Ngoai le:
        Khong phat sinh ngoai le khac.
    """

    def __init__(
        self,
        tep: str | Path,
        cot: str | list[str],
        chi_tiet: str = "Khoa ghep khong hop le",
    ) -> None:
        super().__init__(thong_diep=chi_tiet, tep=tep, cot=cot)


class BoNapDuLieu(ABC):
    """Lop truu tuong co so cho cac bo nap du lieu tu nhieu nguon khac nhau.

    Tham so:
        duong_dan: Duong dan tuong doi toi tep du lieu hoac bo dem cuc bo.
        ten_nguon: Ten mo ta nguon du lieu phuc vu ghi nhat ky.

    Tra ve:
        Khong tra ve gia tri.

    Ngoai le:
        LoiDuLieuError: Khi duong dan truyen vao rong.
    """

    def __init__(
        self,
        duong_dan: str | Path,
        ten_nguon: str = "",
    ) -> None:
        duong_dan_chuoi = str(duong_dan).strip()
        if not duong_dan_chuoi:
            raise LoiDuLieuError(
                thong_diep="Duong dan nguon du lieu khong duoc rong",
                tep=duong_dan_chuoi,
            )
        self._duong_dan: Path = Path(duong_dan_chuoi)
        self._ten_nguon: str = ten_nguon.strip() or self._duong_dan.name
        self._so_dong_cuoi: int = 0

    @property
    def duong_dan(self) -> Path:
        """Tra ve doi tuong Path cua tep du lieu hoac bo dem cuc bo.

        Tham so:
            Khong nhan tham so bo sung.

        Tra ve:
            Doi tuong Path cua nguon du lieu.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        return self._duong_dan

    @property
    def ten_nguon(self) -> str:
        """Tra ve ten mo ta cua nguon du lieu.

        Tham so:
            Khong nhan tham so bo sung.

        Tra ve:
            Chuoi ten nguon du lieu.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        return self._ten_nguon

    @abstractmethod
    def nap(self) -> pd.DataFrame:
        """Nap du lieu tu nguon thanh bang pandas.DataFrame.

        Tham so:
            Khong nhan tham so bo sung.

        Tra ve:
            Bang pandas.DataFrame chua du lieu da nap.

        Ngoai le:
            LoiDuLieuError: Khi khong doc duoc tep hoac du lieu khong hop le.
        """

    @staticmethod
    def kiem_tra_cot_bat_buoc(
        df: pd.DataFrame,
        cot_bat_buoc: Iterable[str],
        tep: str | Path = "",
    ) -> None:
        """Kiem tra bang du lieu co du toan bo cac cot bat buoc hay khong.

        Tham so:
            df: Bang du lieu can kiem tra.
            cot_bat_buoc: Tap hop ten cac cot phai ton tai trong df.
            tep: Ten tep hoac nguon du lieu de ghi ro trong thong bao loi.

        Tra ve:
            None neu du cot.

        Ngoai le:
            ThieuCotError: Khi mot hoac nhieu cot bat buoc khong co trong df.
        """
        cot_hien_co = set(df.columns)
        cot_thieu = [cot for cot in cot_bat_buoc if cot not in cot_hien_co]
        if cot_thieu:
            raise ThieuCotError(tep=tep, cot=cot_thieu)

    def __len__(self) -> int:
        """Tra ve so dong da nap trong lan goi nap() gan nhat.

        Tham so:
            Khong nhan tham so bo sung.

        Tra ve:
            So nguyen khong am bieu thi so dong da nap.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        return self._so_dong_cuoi

    def __repr__(self) -> str:
        """Tra ve chuoi bieu dien doi tuong bo nap phuc vu ghi nhat ky.

        Tham so:
            Khong nhan tham so bo sung.

        Tra ve:
            Chuoi mo ta ten lop, nguon, duong dan va so dong da nap.

        Ngoai le:
            Khong phat sinh ngoai le.
        """
        return (
            f"{self.__class__.__name__}("
            f"ten_nguon={self._ten_nguon!r}, "
            f"duong_dan={str(self._duong_dan)!r}, "
            f"so_dong={self._so_dong_cuoi})"
        )