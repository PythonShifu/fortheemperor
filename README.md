# Phan tich dich chuyen lao dong dich vu toan cau va doi chieu Viet Nam (2000-2024)

## Cau hoi phan tich

Trong giai doan 2000-2024 tren toan cau, ty trong gia tri gia tang cong nghiep che tao cong nghe trung binh - cao (% tong nganh che tao) va toc do tang truong GDP binh quan dau nguoi (%/nam) thay doi va chenh lech ra sao giua ba nhom quoc gia theo ty trong lao dong dich vu (thap < 40%, trung binh 40-60% va cao > 60%), va Viet Nam dang o vi tri nao khi doi chieu voi cac quoc gia Dong Nam A va Dong A?

## Nguon du lieu

- **Nguon 1 — World Bank Open Data REST API v2** (giay phep `CC BY 4.0`):
  - `SL.SRV.EMPL.ZS`: Ty trong lao dong khu vuc dich vu (%).
  - `NV.MNF.TECH.ZS.UN`: Ty trong gia tri gia tang che tao cong nghe trung binh va cao (%).
  - `NY.GDP.PCAP.KD.ZG`: Toc do tang truong GDP binh quan dau nguoi (%/nam).
  - Duong dan goc: `https://api.worldbank.org/v2/country/all/indicator`
- **Nguon 2 — Danh muc Quoc gia va Phan vung dia ly ISO-3166** (giay phep `CC BY-SA 4.0`):
  - Tep cuc bo: `data/external/quoc_gia_khu_vuc.csv`.
  - Duong dan goc: `https://raw.githubusercontent.com/lukes/ISO-3166-Countries-with-Regional-Codes/master/all/all.csv`

## Cach chay

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate | macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python chay.py --giai-doan tat-ca
pytest -q
```

Co the chay rieng tung giai doan: `nap`, `lam-sach`, `phan-tich`, `bieu-do`, `tat-ca` va chi dinh `--cau-hinh cau_hinh.yaml`.

## Cau truc thu muc

```text
fortheemperor/
|-- README.md
|-- PHAN_CONG.md
|-- requirements.txt
|-- cau_hinh.yaml
|-- chay.py
|-- .gitignore
|-- data/
|   |-- raw/
|   |-- external/
|   |-- interim/
|   `-- processed/
|-- src/
|   `-- dich_chuyen_lao_dong/
|       |-- __init__.py
|       |-- cau_hinh.py
|       |-- lop_co_so.py
|       |-- nap.py
|       |-- lam_sach.py
|       |-- phan_tich.py
|       `-- bieu_do.py
|-- tests/
|   |-- du_lieu_mau/
|   |-- test_nap.py
|   |-- test_lam_sach.py
|   |-- test_phan_tich.py
|   `-- test_bieu_do.py
|-- notebooks/
|   `-- 1.0-khao-sat-ban-dau.ipynb
|-- ket_qua/
|   |-- hinh/
|   |-- bang/
|   |-- tom_tat.json
|   `-- nhat_ky.log
`-- tai_lieu/
    |-- BAO_CAO.pdf
    |-- SLIDE.pdf
    `-- tu_dien_du_lieu.md
```

## Danh sach lop

| Lop | Mo-dun | Vai tro va quan he |
| :--- | :--- | :--- |
| `CauHinhDuAn`, `LoiCauHinhError` | `cau_hinh.py` | Doc va kiem tra `cau_hinh.yaml`, chan duong dan tuyet doi |
| `BoNapDuLieu(ABC)`, `LoiDuLieuError`, `ThieuCotError`, `LoiKhoaGhepError` | `lop_co_so.py` | Lop truu tuong co so va he thong ngoai le goc |
| `BoNapApiWorldBank`, `BoNapCsvKhuVuc`, `BoHopNhatDuLieu`, `BoQuanLyNap`, `LoiNapDuLieu` | `nap.py` | Ke thua `BoNapDuLieu`, tai API phan trang + Retry, cache va hop nhat 4 bang |
| `BoChuanHoaDuLieu`, `BoLamSach`, `BoThongKeLamSach`, `LoiLamSach` | `lam_sach.py` | Xu ly 4 khuyet tat, loc ma vung tong hop va thong ke 4 chi so |
| `CauHinhPhanTich`, `BoPhanTichToanCau`, `LoiDuAnError` | `phan_tich.py` | Phan 3 bac dich vu, tinh trung binh/chenh lech va doi chieu Viet Nam |
| `BoVeBieuDo` | `bieu_do.py` | Xuat 3 bieu do PNG >= 150 dpi (200 dpi) khong goi `plt.show()` |

## Quyet dinh lam sach du lieu

| Khuyet tat | Quyet dinh xu ly | Ly do |
| :--- | :--- | :--- |
| Ma ISO-3 rong & ma vung tong hop World Bank | Loai dong thieu khoa `ma_quoc_gia`/`nam` va dong khong co `tieu_vung` sau khi noi ISO-3166 | Tranh ghep chong ma rong va tranh tinh kep vung tong hop (`WLD`, `EAS`, `AFE`...) cung quoc gia |
| Kieu du lieu sai (`date` dang chuoi, gia tri khong hop le) | Chuan hoa `nam` ve `Int64` trong `[2000, 2024]` va 3 chi so ve `float` | Dam bao so sanh, loc thoi gian va tinh toan so hoc chinh xac |
| Ban ghi trung lap theo `(ma_quoc_gia, nam)` | Giu ban ghi dau tien (`keep="first"`), sap xep on dinh | Dam bao moi quoc gia-nam xuat hien duy nhat mot lan |
| Dong thieu dong thoi ca 3 chi so & `NaN` cuc bo | Loai dong thieu ca 3 chi so; giu `NaN` cuc bo tung chi so | Khong bóp meo phan phoi bang noi suy gia tao, tung chi tieu tinh tren tap co so lieu |

## Ket qua chinh

- Trong ca 25 nam (2000-2024), ty trong che tao cong nghe trung binh - cao luon giu thu tu **Cao > Trung binh > Thap**; nam 2024 nhom dich vu cao dat `32,68%`, vuot nhom thap `17,30` diem phan tram.
- Tang truong GDP binh quan dau nguoi bien dong theo chu ky; nam 2024 nhom dich vu trung binh dan dau (`3,18%/nam`), nhom thap dat `2,14%/nam`, nhom cao dat `1,30%/nam`.
- Nam 2024, Viet Nam co `39,81%` lao dong dich vu (sat nguong `40%`), nhung dat `39,77%` che tao cong nghe va `6,37%/nam` tang truong GDP/nguoi — vuot trung binh ca Dong Nam A lan Dong A.
- Chi tiet day du va so lieu tai lap duoc xuat tai `ket_qua/tom_tat.json`, `ket_qua/bang/*.csv` va `ket_qua/hinh/*.png`.

## Moi truong

- Python `3.10+` (khuyen nghi Python `3.12`), quan ly qua `.venv` va `requirements.txt` (ghim phien ban `==`).
- Thu vien chinh: `pandas`, `numpy`, `PyYAML`, `requests`, `matplotlib`, `Pillow`, `pytest`.
