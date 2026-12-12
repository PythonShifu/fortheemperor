"""Đọc dữ liệu World Bank và danh mục địa lý từ các tệp cục bộ."""
import csv
import json
from pathlib import Path


def doc_world_bank(tep):
    """Đọc danh sách bản ghi ở phần thứ hai của phản hồi API."""
    thong_tin, cac_dong = json.loads(Path(tep).read_text(encoding="utf-8-sig"))
    if not isinstance(thong_tin, dict) or not isinstance(cac_dong, list):
        raise ValueError(f"Tệp World Bank sai cấu trúc: {tep}")
    return cac_dong


def doc_dia_ly(tep):
    """Tra tên nước và tiểu vùng theo mã ISO-3."""
    dia_ly = {}
    with Path(tep).open(encoding="utf-8-sig", newline="") as f:
        for dong in csv.DictReader(f):
            dia_ly[dong["alpha-3"]] = (dong["name"], dong["sub-region"])
    return dia_ly
