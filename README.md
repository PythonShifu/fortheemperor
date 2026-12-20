# Lao dong dich vu, che tao cong nghe va tang truong kinh te giai doan 2000–2024

Do an cuoi ky mon Python cho Khoa hoc Du lieu (MTH10605) cua nhom 34, lop 24KDL. Nhom ghep ba chi tieu cua World Bank voi danh muc dia ly ISO-3166 de so sanh 213 nen kinh te va doi chieu Viet Nam voi Dong Nam A va Dong A.

[Bao cao](tai_lieu/BAO_CAO.pdf) · [Slide thuyet trinh](tai_lieu/SLIDE.pdf) · [Tu dien du lieu](tai_lieu/tu_dien_du_lieu.md) · [Notebook khao sat](notebooks/1.0-khao-sat-ban-dau.ipynb)

## Cau hoi phan tich

Trong 25 nam tu 2000 den 2024, cac nen kinh te co ty trong lao dong dich vu cao hon co ty trong che tao cong nghe va toc do tang truong GDP binh quan dau nguoi cao hon khong? Viet Nam dung o dau so voi cac nen kinh te khac o Dong Nam A va Dong A?

Moi nam, nhom chia cac nen kinh te theo ty le nguoi lam viec trong khu vuc dich vu tren tong so nguoi co viec lam. **Nhom thap** co ty le duoi 40%, **nhom trung binh** tu 40% den 60% va **nhom cao** tren 60%. Mot nen kinh te co the chuyen nhom qua cac nam.

- **Che tao cong nghe** duoc do bang ty trong gia tri gia tang cua cac nganh cong nghe trung binh va cao trong tong gia tri gia tang cua nganh che tao.
- **Tang truong GDP/nguoi** la muc thay doi theo phan tram cua GDP thuc binh quan dau nguoi so voi nam truoc.

Moi nen kinh te co trong so nhu nhau. Voi moi chi tieu, nhom chi tinh trung binh tren cac nen kinh te co so lieu. Khi doi chieu Viet Nam voi Dong Nam A, nhom loai Viet Nam khoi trung binh cua tieu vung.

## Nguon du lieu

Bo du lieu dung trong bao cao gom ba tep JSON tu World Bank va mot tep CSV phan vung dia ly. So dong cua moi tep JSON chi tinh cac quan sat, khong tinh thong tin phan trang.

| Bang | So dong | So cot | Truong dung de ghep | Nguon |
| --- | ---: | ---: | --- | --- |
| Lao dong dich vu (%) | 6.650 | 8 | `countryiso3code`, `date` | [SL.SRV.EMPL.ZS](https://data.worldbank.org/indicator/SL.SRV.EMPL.ZS) |
| Che tao cong nghe (%) | 6.650 | 8 | `countryiso3code`, `date` | [NV.MNF.TECH.ZS.UN](https://data.worldbank.org/indicator/NV.MNF.TECH.ZS.UN) |
| Tang truong GDP/nguoi (%/nam) | 6.650 | 8 | `countryiso3code`, `date` | [NY.GDP.PCAP.KD.ZG](https://data.worldbank.org/indicator/NY.GDP.PCAP.KD.ZG) |
| Quoc gia va vung lanh tho | 249 | 11 | `alpha-3` | [ISO-3166 va UN M49](https://github.com/lukes/ISO-3166-Countries-with-Regional-Codes) |

Chuong trinh ghep ba chi tieu theo ma va nam, giu cac cap co mat o it nhat mot nguon. Sau do, chuong trinh dung ma ba chu cai de tra chau luc va tieu vung. Moi dong trong bang ghep bieu dien mot nen kinh te trong mot nam.

Giay phep ghi trong [cau hinh du an](cau_hinh.yaml) gom [CC BY 4.0 cua World Bank](https://datacatalog.worldbank.org/public-licenses) va [CC BY-SA 4.0 cua danh muc dia ly](https://creativecommons.org/licenses/by-sa/4.0/).

## Cach chay

### Cai dat va chay toan bo

Mo PowerShell tai thu muc chua `chay.py`. Neu chua co moi truong ao, cai Python 3.12 roi chay hai lenh sau.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Chay toan bo quy trinh bang lenh sau.

```powershell
.\.venv\Scripts\python.exe chay.py --giai-doan tat-ca
```

Lan dau chay can ket noi mang neu thieu tep nguon. Chuong trinh tu tao thu muc va tai cac tep con thieu. Khi co du bon tep, ban co the chay lai ngoai tuyen. Neu tai du lieu o thoi diem khac, so lieu co the thay doi do nguon cap nhat.

Khi thay `[xong] tat-ca`, mo `ket_qua/tom_tat.json` de xem ket qua tong hop. Lenh `tat-ca` cap nhat ca tep nay, con cac lenh chay rieng tung giai doan chi cap nhat dau ra cua buoc tuong ung.

<details>
<summary>Tai thu cong bon tep nguon</summary>

Tao hai thu muc roi luu tung tep theo duong dan trong bang. Cac lien ket World Bank yeu cau toan bo giai doan 2000–2024 trong mot trang JSON.

```powershell
New-Item -ItemType Directory -Force -Path data/raw, data/external
```

| Nguon tai | Duong dan luu |
| --- | --- |
| [Lao dong dich vu](https://api.worldbank.org/v2/country/all/indicator/SL.SRV.EMPL.ZS?date=2000:2024&format=json&per_page=10000) | `data/raw/SL.SRV.EMPL.ZS.json` |
| [Che tao cong nghe](https://api.worldbank.org/v2/country/all/indicator/NV.MNF.TECH.ZS.UN?date=2000:2024&format=json&per_page=10000) | `data/raw/NV.MNF.TECH.ZS.UN.json` |
| [Tang truong GDP/nguoi](https://api.worldbank.org/v2/country/all/indicator/NY.GDP.PCAP.KD.ZG?date=2000:2024&format=json&per_page=10000) | `data/raw/NY.GDP.PCAP.KD.ZG.json` |
| [Danh muc dia ly](https://raw.githubusercontent.com/lukes/ISO-3166-Countries-with-Regional-Codes/master/all/all.csv) | `data/external/quoc_gia_khu_vuc.csv` |

</details>

### Chay tung giai doan

Neu muon kiem tra tung buoc, chay lan luot cac lenh duoi day.

```powershell
.\.venv\Scripts\python.exe chay.py --giai-doan nap
.\.venv\Scripts\python.exe chay.py --giai-doan lam-sach
.\.venv\Scripts\python.exe chay.py --giai-doan phan-tich
.\.venv\Scripts\python.exe chay.py --giai-doan bieu-do
```

| Giai doan | Cong viec | Dau ra |
| --- | --- | --- |
| `nap` | Doc va ghep bon bang nguon | `data/interim/du_lieu_api_tho.csv` |
| `lam-sach` | Chuan hoa kieu du lieu, kiem tra khoa va loc dong | `data/processed/du_lieu_sach.csv` |
| `phan-tich` | Doc bang sach, chia nhom va doi chieu Viet Nam | Bon bang CSV trong `ket_qua/bang/` |
| `bieu-do` | Doc bang sach va ve ba bieu do | Ba tep PNG trong `ket_qua/hinh/` |

### Cau hinh

Mac dinh, chuong trinh doc [cau_hinh.yaml](cau_hinh.yaml) o thu muc goc. De chon tep khac, thay ten tep sau `--cau-hinh` bang duong dan tuong doi.

```powershell
.\.venv\Scripts\python.exe chay.py --giai-doan tat-ca --cau-hinh cau_hinh.yaml
```

| Muc trong YAML | Thiet lap |
| --- | --- |
| `duong_dan` | Thu muc du lieu, ket qua va nhat ky |
| `nguon_du_lieu` | Dia chi tai, ma chi tieu, khoang nam va so ban ghi moi trang |
| `cot_chuan`, `lam_sach` | Ten cot, khoa ghep va quy tac loc dong |
| `phan_tich` | Nguong phan nhom, so chu so lam tron, ma Viet Nam va hai tieu vung |
| `bieu_do` | Ten tep hinh va do phan giai 200 dpi |

### Kiem thu va khao sat

Chay bo kiem thu voi du lieu mau trong [tests/du_lieu_mau/](tests/du_lieu_mau/).

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

Sau buoc `nap`, mo [notebook khao sat](notebooks/1.0-khao-sat-ban-dau.ipynb) trong VS Code hoac Jupyter, chon Python cua `.venv` va chay cac o tu tren xuong. Neu moi truong chua co kernel Python, cai them bang lenh sau.

```powershell
.\.venv\Scripts\python.exe -m pip install ipykernel
```

Notebook luu bang gia tri thieu va do phu tung tieu vung trong `data/interim/khao_sat/`, dong thoi xuat nam dong mau vao `ket_qua/bang/mau_du_lieu_tho_5_dong.csv`.

## Cau truc thu muc

| Duong dan | Noi dung |
| --- | --- |
| [chay.py](chay.py) | Dieu phoi cac giai doan va ghi tep tong hop |
| [cau_hinh.yaml](cau_hinh.yaml) | Tham so chay va vi tri luu du lieu |
| [src/dich_chuyen_lao_dong/](src/dich_chuyen_lao_dong/) | Ma nguon cua cac lop va ham xu ly |
| [tests/](tests/) | Du lieu mau va kiem thu tung mo-dun |
| [notebooks/](notebooks/) | Khao sat du lieu truoc khi lam sach |
| [tai_lieu/](tai_lieu/) | Bao cao, slide va tu dien du lieu |
| `data/raw/`, `data/external/` | Ba tep JSON World Bank va danh muc dia ly |
| `data/interim/`, `data/processed/` | Bang ghep, bang khao sat va bang sach |
| `ket_qua/` | Bang phan tich, hinh, JSON tong hop va nhat ky |
| [requirements.txt](requirements.txt) | Phien ban thu vien |
| [PHAN_CONG.md](PHAN_CONG.md) | Phan cong chi tiet cua tung thanh vien |

### Phan cong

| MSSV | Thanh vien | Phan phu trach chinh |
| --- | --- | --- |
| 22110117 | Phan Nguyen Tuan Minh | `cau_hinh.py`, `lop_co_so.py`, `chay.py` va tich hop cac mo-dun |
| 24280083 | Kien To Mon | `nap.py`, `lam_sach.py`, `__init__.py` va tu dien du lieu |
| 24280052 | Le Tien Binh | Notebook khao sat, `phan_tich.py`, `bieu_do.py`, bao cao va slide |

## Danh sach lop

| Ten lop | Tep nguon | Trach nhiem |
| --- | --- | --- |
| `CauHinhDuAn` | `cau_hinh.py` | Doc va kiem tra cau hinh YAML. |
| `BoNapDuLieu` | `lop_co_so.py` | Dinh nghia cach goi chung cho cac bo nap du lieu. |
| `BoNapApiWorldBank` | `nap.py` | Tai tung trang cua mot chi tieu va doc lai JSON da luu. |
| `BoNapCsvKhuVuc` | `nap.py` | Tai va doc danh muc phan vung dia ly. |
| `BoHopNhatDuLieu` | `nap.py` | Ghep ba chi tieu voi danh muc dia ly. |
| `BoQuanLyNap` | `nap.py` | Dieu phoi tai, doc va ghep bon nguon dau vao. |
| `BoChuanHoaDuLieu` | `lam_sach.py` | Chuan hoa chuoi, nam va gia tri so. |
| `BoLamSach` | `lam_sach.py` | Kiem tra khoa, loai dong trung va loc theo dieu kien. |
| `BoThongKeLamSach` | `lam_sach.py` | Thong ke cac van de du lieu truoc va sau xu ly. |
| `CauHinhPhanTich` | `phan_tich.py` | Luu nguong chia nhom va tham so doi chieu. |
| `BoPhanTichToanCau` | `phan_tich.py` | Tinh trung binh, chenh lech giua nhom va vi tri cua Viet Nam. |
| `BoVeBieuDo` | `bieu_do.py` | Ve ba bieu do va luu duoi dang PNG. |
| `LoiCauHinhError` | `cau_hinh.py` | Bao cau hinh khong hop le. |
| `LoiDuLieuError`, `ThieuCotError`, `LoiKhoaGhepError` | `lop_co_so.py` | Bao loi du lieu, thieu cot hoac loi khoa ghep. |
| `LoiNapDuLieu` | `nap.py` | Bao loi tai hoac doc tep nguon. |
| `LoiLamSach` | `lam_sach.py` | Bao loi trong qua trinh lam sach. |
| `LoiDuAnError`, `DuLieuRongError`, `ThieuCotError`, `CotToanGiaTriThieuError` | `phan_tich.py` | Bao loi phan tich khi bang rong, thieu cot hoac cot khong co so lieu. |

## Quyet dinh lam sach du lieu

| Van de | Cach xu ly | Ly do |
| --- | --- | --- |
| Moi tep World Bank co 125 dong thieu ma | Loai truoc khi ghep theo ma va nam. | Khong the xac dinh cac dong trong ma co thuoc cung mot nen kinh te hay khong. |
| Nam va chi tieu co the luu duoi dang chuoi | Chuyen nam sang so nguyen va cac chi tieu sang so thuc. | Can so sanh dung moc thoi gian va tinh duoc trung binh. |
| Trung cap ma va nam | Giu dong dau tien khi lam sach. Bo du lieu nay khong co khoa trung. | Moi nen kinh te chi dong gop mot lan trong mot nam. |
| 1.150 dong thieu tieu vung | Loai cac ma khong ghep duoc voi danh muc dia ly, gom ca ma tong hop nhu `WLD`. | Tranh tinh ca mot vung lan cac quoc gia trong vung. Quy tac nay cung loai cac ma nhu `XKX` va `CHI`. |
| Thieu so lieu o mot hoac nhieu chi tieu | Loai 132 dong thieu ca ba chi tieu. Giu cac o thieu con lai va tinh rieng mau so tung chi tieu. | Thay gia tri thieu bang 0 se lam thay doi trung binh. |

Bang ghep co **6.525 dong** va 6.019 o thieu. Sau khi loc, bang sach con **5.243 dong** cua **213 nen kinh te**. Trong do, 602 dong thieu ty trong lao dong dich vu nen khong the xep vao ba nhom dich vu.

## Ket qua chinh

**Trong ca 25 nam, nhom co ty trong lao dong dich vu cao luon dan dau ve ty trong che tao cong nghe.** Nam 2024, nhom cao hon nhom thap 17,30 diem phan tram ve che tao. Tuy nhien, nhom trung binh co toc do tang truong GDP/nguoi cao nhat nam do.

### So sanh ba nhom nam 2024

So trong ngoac la so nen kinh te co du lieu cho tung chi tieu. Chang han, nhom thap co 32 nen kinh te nhung chi 23 co so lieu ve che tao.

| Nhom dich vu | So nen kinh te | Che tao cong nghe | Tang truong GDP/nguoi |
| --- | ---: | ---: | ---: |
| Thap | 32 | 15,38% (23) | 2,14% (30) |
| Trung binh | 61 | 17,57% (47) | 3,18% (59) |
| Cao | 88 | 32,68% (78) | 1,30% (86) |

### Viet Nam so voi khu vuc nam 2024

Viet Nam co **39,81%** lao dong lam viec trong khu vuc dich vu, thap hon nguong vao nhom trung binh 0,19 diem phan tram. Du thuoc nhom thap, Viet Nam van vuot trung binh cua ca hai tieu vung ve che tao cong nghe va tang truong GDP/nguoi.

| Chi tieu | Viet Nam | Dong Nam A | Dong A | Viet Nam tru Dong Nam A | Viet Nam tru Dong A |
| --- | ---: | ---: | ---: | ---: | ---: |
| Lao dong dich vu | 39,81% | 53,39% | 62,61% | −13,58 | −22,80 |
| Che tao cong nghe | 39,77% | 35,20% | 35,48% | +4,57 | +4,29 |
| Tang truong GDP/nguoi | 6,37% | 1,80% | 3,40% | +4,57 | +2,97 |

Hai cot cuoi tinh bang **diem phan tram**. Nam 2024, ty trong che tao cua Viet Nam cao hon trung binh Dong Nam A 4,57 diem phan tram. Tang truong GDP/nguoi cung co muc chenh lech dung bang 4,57 diem phan tram.

Thanh phan tung nhom thay doi qua cac nam va 1.421 trong 5.243 dong thieu so lieu che tao. Cac so sanh nay chua du de ket luan rang chuyen lao dong sang dich vu lam tang truong GDP/nguoi nhanh hon.

### Tep dau ra

| Duong dan | Noi dung |
| --- | --- |
| `ket_qua/bang/01_theo_nam_va_nhom.csv` | Trung binh va so quan sat cua tung nhom theo nam |
| `ket_qua/bang/02_chenh_lech_nhom_theo_nam.csv` | Chenh lech giua tung cap nhom |
| `ket_qua/bang/03_doi_chieu_viet_nam.csv` | Gia tri, thu hang va chenh lech cua Viet Nam so voi hai tieu vung |
| `ket_qua/bang/04_tong_hop_theo_tieu_vung.csv` | Thong ke tung tieu vung trong toan bo giai doan |
| `ket_qua/hinh/` | Ba bieu do ve che tao, tang truong GDP/nguoi va doi chieu Viet Nam |
| `ket_qua/tom_tat.json` | Thong ke lam sach, ket qua phan tich va danh sach tep dau ra |
| `ket_qua/nhat_ky.log` | Nhat ky cac giai doan va thong bao loi neu co |

## Moi truong

Nhom su dung **Python 3.12.10 tren Windows**. Cac thu vien chinh gom pandas, NumPy, PyYAML, Requests, Matplotlib, Pillow va pytest. Phien ban cua tung thu vien duoc ghi trong [requirements.txt](requirements.txt).
