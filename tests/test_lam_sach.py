import json

from dich_chuyen_lao_dong.lam_sach import CAC_CHI_TIEU, ghep_chi_tieu
from dich_chuyen_lao_dong.phan_tich import COT_CHE_TAO, COT_GDP, COT_LAO_DONG


def test_ghep_chi_tieu_giu_dong_co_gia_tri_va_bo_tong_hop(tmp_path):
    danh_muc = [
        {"id": "VNM", "region": {"value": "East Asia & Pacific"}},
        {"id": "WLD", "region": {"value": "Aggregates"}},
    ]
    (tmp_path / "WB_country.json").write_text(
        json.dumps([{}, danh_muc]), encoding="utf-8"
    )
    geo = tmp_path / "quoc_gia_khu_vuc.csv"
    geo.write_text(
        "alpha-3,name,sub-region\nVNM,Viet Nam,South-eastern Asia\nWLD,World,World\n",
        encoding="utf-8",
    )
    gia_tri = {COT_LAO_DONG: 45, COT_CHE_TAO: None, COT_GDP: 6}
    for ma, cot in CAC_CHI_TIEU.items():
        cac_dong = [
            {"countryiso3code": "VNM", "date": "2024", "value": gia_tri[cot]},
            {"countryiso3code": "VNM", "date": "2023", "value": None},
            {"countryiso3code": "WLD", "date": "2024", "value": 60},
        ]
        (tmp_path / f"WB_{ma}.json").write_text(
            json.dumps([{}, cac_dong]), encoding="utf-8"
        )
    assert ghep_chi_tieu(tmp_path, geo) == [{
        "ma_iso3": "VNM", "quoc_gia": "Viet Nam", "nam": 2024,
        "tieu_vung": "South-eastern Asia",
        COT_LAO_DONG: 45, COT_CHE_TAO: None, COT_GDP: 6,
    }]
