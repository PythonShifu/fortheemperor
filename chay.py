"""Chạy phân tích từ bộ dữ liệu đầy đủ hoặc chạy thử với dữ liệu mẫu."""
import sys
from pathlib import Path

import pandas as pd

GOC = Path(__file__).resolve().parent
sys.path.insert(0, str(GOC / "src"))

from dich_chuyen_lao_dong.bieu_do import ve_bieu_do
from dich_chuyen_lao_dong.lam_sach import CAC_CHI_TIEU, ghep_chi_tieu


def chay():
    raw = GOC / "data" / "raw"
    dia_ly = GOC / "data" / "external" / "quoc_gia_khu_vuc.csv"
    bat_buoc = [raw / f"WB_{ma}.json" for ma in CAC_CHI_TIEU]
    bat_buoc += [raw / "WB_country.json", dia_ly]
    if all(tep.is_file() for tep in bat_buoc):
        bang = pd.DataFrame(ghep_chi_tieu(raw, dia_ly))
        nguon = "World Bank WDI và danh mục ISO-3166"
        thu_muc = GOC / "ket_qua" / "hinh"
    else:
        bang = pd.read_csv(GOC / "tests" / "du_lieu_mau" / "mau_sach.csv")
        nguon = "Dữ liệu giả lập dùng để kiểm thử"
        thu_muc = GOC / "ket_qua" / "hinh_mau"
        print("Thiếu các tệp nguồn sau:")
        for tep in bat_buoc:
            if not tep.is_file():
                print("-", tep.relative_to(GOC))

    print(f"{len(bang)} dòng | {nguon}")
    for tep in ve_bieu_do(bang, thu_muc, nguon):
        print(tep.relative_to(GOC))


if __name__ == "__main__":
    chay()
