"""Ghép ba chỉ tiêu theo mã nước và năm."""
from .nap import doc_dia_ly, doc_world_bank
from .phan_tich import COT_CHE_TAO, COT_GDP, COT_LAO_DONG

CAC_CHI_TIEU = {
    "SL.SRV.EMPL.ZS": COT_LAO_DONG,
    "NV.MNF.TECH.ZS.UN": COT_CHE_TAO,
    "NY.GDP.PCAP.KD.ZG": COT_GDP,
}


def ghep_chi_tieu(thu_muc_raw, tep_dia_ly):
    """Giữ các nền kinh tế có danh mục địa lý và ít nhất một giá trị."""
    dia_ly = doc_dia_ly(tep_dia_ly)
    ma_quoc_gia = set()
    for quoc_gia in doc_world_bank(thu_muc_raw / "WB_country.json"):
        if quoc_gia["region"]["value"] != "Aggregates":
            ma_quoc_gia.add(quoc_gia["id"])

    theo_nuoc_nam = {}
    for ma_chi_tieu, cot in CAC_CHI_TIEU.items():
        tep = thu_muc_raw / f"WB_{ma_chi_tieu}.json"
        for dong in doc_world_bank(tep):
            ma = dong["countryiso3code"]
            if ma not in ma_quoc_gia or ma not in dia_ly or dong["value"] is None:
                continue
            nam = int(dong["date"])
            if not 2000 <= nam <= 2024:
                continue
            khoa = (ma, nam)
            if khoa not in theo_nuoc_nam:
                ten, vung = dia_ly[ma]
                theo_nuoc_nam[khoa] = {
                    "ma_iso3": ma, "quoc_gia": ten, "nam": nam,
                    "tieu_vung": vung, COT_LAO_DONG: None,
                    COT_CHE_TAO: None, COT_GDP: None,
                }
            if theo_nuoc_nam[khoa][cot] is not None:
                raise ValueError(f"Trùng bản ghi {ma_chi_tieu} cho {ma}, năm {nam}.")
            theo_nuoc_nam[khoa][cot] = dong["value"]
    return [theo_nuoc_nam[khoa] for khoa in sorted(theo_nuoc_nam)]
