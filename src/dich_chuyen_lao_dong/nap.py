from pathlib import Path
import requests
import time
import json

INDICATORS = [
    "SL.SRV.EMPL.ZS",
    "NV.MNF.TECH.ZS.UN",
    "NY.GDP.PCAP.KD.ZG",
]

ISO_3166_URL = "https://raw.githubusercontent.com/lukes/ISO-3166-Countries-with-Regional-Codes/master/all/all.csv"


def da_co_file(duong_dan: Path):
    if duong_dan.exists() and duong_dan.stat().st_size > 0:
        print(f"File da co san, bo qua: {duong_dan}")
        return True
    return False


def goi_api_thu_lai(url: str, params: dict | None = None, so_lan_thu_toi_da: int = 3):
    for lan_thu in range(1, so_lan_thu_toi_da + 1):
        try:
            resp = requests.get(url, params=params, timeout=30)
            resp.raise_for_status()
            return resp
        except requests.RequestException as loi:
            if lan_thu == so_lan_thu_toi_da:
                raise
            thoi_gian_cho = 2 ** (lan_thu - 1)
            print(f"[RETRY] url lan {lan_thu}/{so_lan_thu_toi_da}: {loi} -> cho {thoi_gian_cho}s")
            time.sleep(thoi_gian_cho)


def luu_json(duong_dan: Path, du_lieu: list | dict):
    duong_dan.parent.mkdir(parents=True, exist_ok=True)
    with duong_dan.open("w", encoding="utf-8") as f:
        json.dump(du_lieu, f, ensure_ascii=False, indent=2)



def tai_world_bank(indicator: str, file_luu: Path, per_page: int = 500,
                    date_range: str = "2000:2024"):
    url = f"https://api.worldbank.org/v2/country/all/indicator/{indicator}"
    page = 1
    tong_trang = 1
    tat_ca_ban_ghi = []

    while page <= tong_trang:
        params = {"format": "json",
                  "per_page": per_page,
                  "page": page,
                  "date": date_range}
        resp = goi_api_thu_lai(url, params=params)
        du_lieu = resp.json()
        if not isinstance(du_lieu, list) or len(du_lieu) < 2 or not isinstance(du_lieu[0], dict):
            raise ValueError(f"JSON khong dung cau truc mong doi cho '{indicator}' trang {page}.")

        tong_trang = int(du_lieu[0]["pages"])
        tat_ca_ban_ghi.extend(du_lieu[1] or [])
        print(f"[WB] {indicator}: trang {page}/{tong_trang} (tich luy {len(tat_ca_ban_ghi)} dong)")
        page += 1

    luu_json(file_luu, tat_ca_ban_ghi)
    print(f"[XONG] Da luu {file_luu} ({len(tat_ca_ban_ghi)} dong)")


def tai_iso_3166(url: str, file_luu: Path, ep_tai_lai: bool = False):
    if da_co_file(file_luu) and not ep_tai_lai:
        return
    
    resp = goi_api_thu_lai(url)
    resp.encoding = "utf-8"
    file_luu.parent.mkdir(parents=True, exist_ok=True)

    with file_luu.open("w", encoding="utf-8", newline="") as f:
        f.write(resp.text)
    print(f"[XONG] Da luu {file_luu}")


if __name__ == "__main__":
    for indicator in INDICATORS:
        file_json = Path("data/raw") / f"{indicator}.json"
        if da_co_file(file_json):
            continue
        tai_world_bank(indicator, file_json)

    file_iso = Path("data/external") / "quoc_gia_khu_vuc.csv"
    tai_iso_3166(ISO_3166_URL, file_iso)

