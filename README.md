# Lao động dịch vụ, chế tạo công nghệ và tăng trưởng kinh tế giai đoạn 2000–2024

Đồ án cuối kỳ môn Python cho Khoa học Dữ liệu (MTH10605) của nhóm 34, lớp 24KDL. Nhóm ghép ba chỉ tiêu của World Bank với danh mục địa lý ISO-3166 để so sánh 213 nền kinh tế và đối chiếu Việt Nam với Đông Nam Á và Đông Á.

[Báo cáo](tai_lieu/BAO_CAO.pdf) · [Slide thuyết trình](tai_lieu/SLIDE.pdf) · [Từ điển dữ liệu](tai_lieu/tu_dien_du_lieu.md) · [Notebook khảo sát](notebooks/1.0-khao-sat-ban-dau.ipynb)

## Câu hỏi phân tích

Trong 25 năm từ 2000 đến 2024, các nền kinh tế có tỷ trọng lao động dịch vụ cao hơn có tỷ trọng chế tạo công nghệ và tốc độ tăng trưởng GDP bình quân đầu người cao hơn không? Việt Nam đứng ở đâu so với các nền kinh tế khác ở Đông Nam Á và Đông Á?

Mỗi năm, nhóm chia các nền kinh tế theo tỷ lệ người làm việc trong khu vực dịch vụ trên tổng số người có việc làm. **Nhóm thấp** có tỷ lệ dưới 40%, **nhóm trung bình** từ 40% đến 60% và **nhóm cao** trên 60%. Một nền kinh tế có thể chuyển nhóm qua các năm.

- **Chế tạo công nghệ** được đo bằng tỷ trọng giá trị gia tăng của các ngành công nghệ trung bình và cao trong tổng giá trị gia tăng của ngành chế tạo.
- **Tăng trưởng GDP/người** là mức thay đổi theo phần trăm của GDP thực bình quân đầu người so với năm trước.

Mỗi nền kinh tế có trọng số như nhau. Với mỗi chỉ tiêu, nhóm chỉ tính trung bình trên các nền kinh tế có số liệu. Khi đối chiếu Việt Nam với Đông Nam Á, nhóm loại Việt Nam khỏi trung bình của tiểu vùng.

## Nguồn dữ liệu

Bộ dữ liệu dùng trong báo cáo gồm ba tệp JSON từ World Bank và một tệp CSV phân vùng địa lý. Số dòng của mỗi tệp JSON chỉ tính các quan sát, không tính thông tin phân trang.

| Bảng | Số dòng | Số cột | Trường dùng để ghép | Nguồn |
| --- | ---: | ---: | --- | --- |
| Lao động dịch vụ (%) | 6.650 | 8 | `countryiso3code`, `date` | [SL.SRV.EMPL.ZS](https://data.worldbank.org/indicator/SL.SRV.EMPL.ZS) |
| Chế tạo công nghệ (%) | 6.650 | 8 | `countryiso3code`, `date` | [NV.MNF.TECH.ZS.UN](https://data.worldbank.org/indicator/NV.MNF.TECH.ZS.UN) |
| Tăng trưởng GDP/người (%/năm) | 6.650 | 8 | `countryiso3code`, `date` | [NY.GDP.PCAP.KD.ZG](https://data.worldbank.org/indicator/NY.GDP.PCAP.KD.ZG) |
| Quốc gia và vùng lãnh thổ | 249 | 11 | `alpha-3` | [ISO-3166 và UN M49](https://github.com/lukes/ISO-3166-Countries-with-Regional-Codes) |

Chương trình ghép ba chỉ tiêu theo mã và năm, giữ các cặp có mặt ở ít nhất một nguồn. Sau đó, chương trình dùng mã ba chữ cái để tra châu lục và tiểu vùng. Mỗi dòng trong bảng ghép biểu diễn một nền kinh tế trong một năm.

Giấy phép ghi trong [cấu hình dự án](cau_hinh.yaml) gồm [CC BY 4.0 của World Bank](https://datacatalog.worldbank.org/public-licenses) và [CC BY-SA 4.0 của danh mục địa lý](https://creativecommons.org/licenses/by-sa/4.0/).

## Cách chạy

### Cài đặt và chạy toàn bộ

Mở PowerShell tại thư mục chứa `chay.py`. Nếu chưa có môi trường ảo, cài Python 3.12 rồi chạy hai lệnh sau.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Chạy toàn bộ quy trình bằng lệnh sau.

```powershell
.\.venv\Scripts\python.exe chay.py --giai-doan tat-ca
```

Lần đầu chạy cần kết nối mạng nếu thiếu tệp nguồn. Chương trình tự tạo thư mục và tải các tệp còn thiếu. Khi có đủ bốn tệp, bạn có thể chạy lại ngoại tuyến. Nếu tải dữ liệu ở thời điểm khác, số liệu có thể thay đổi do nguồn cập nhật.

Khi thấy `[xong] tat-ca`, mở `ket_qua/tom_tat.json` để xem kết quả tổng hợp. Lệnh `tat-ca` cập nhật cả tệp này, còn các lệnh chạy riêng từng giai đoạn chỉ cập nhật đầu ra của bước tương ứng.

<details>
<summary>Tải thủ công bốn tệp nguồn</summary>

Tạo hai thư mục rồi lưu từng tệp theo đường dẫn trong bảng. Các liên kết World Bank yêu cầu toàn bộ giai đoạn 2000–2024 trong một trang JSON.

```powershell
New-Item -ItemType Directory -Force -Path data/raw, data/external
```

| Nguồn tải | Đường dẫn lưu |
| --- | --- |
| [Lao động dịch vụ](https://api.worldbank.org/v2/country/all/indicator/SL.SRV.EMPL.ZS?date=2000:2024&format=json&per_page=10000) | `data/raw/SL.SRV.EMPL.ZS.json` |
| [Chế tạo công nghệ](https://api.worldbank.org/v2/country/all/indicator/NV.MNF.TECH.ZS.UN?date=2000:2024&format=json&per_page=10000) | `data/raw/NV.MNF.TECH.ZS.UN.json` |
| [Tăng trưởng GDP/người](https://api.worldbank.org/v2/country/all/indicator/NY.GDP.PCAP.KD.ZG?date=2000:2024&format=json&per_page=10000) | `data/raw/NY.GDP.PCAP.KD.ZG.json` |
| [Danh mục địa lý](https://raw.githubusercontent.com/lukes/ISO-3166-Countries-with-Regional-Codes/master/all/all.csv) | `data/external/quoc_gia_khu_vuc.csv` |

</details>

### Chạy từng giai đoạn

Nếu muốn kiểm tra từng bước, chạy lần lượt các lệnh dưới đây.

```powershell
.\.venv\Scripts\python.exe chay.py --giai-doan nap
.\.venv\Scripts\python.exe chay.py --giai-doan lam-sach
.\.venv\Scripts\python.exe chay.py --giai-doan phan-tich
.\.venv\Scripts\python.exe chay.py --giai-doan bieu-do
```

| Giai đoạn | Công việc | Đầu ra |
| --- | --- | --- |
| `nap` | Đọc và ghép bốn bảng nguồn | `data/interim/du_lieu_api_tho.csv` |
| `lam-sach` | Chuẩn hóa kiểu dữ liệu, kiểm tra khóa và lọc dòng | `data/processed/du_lieu_sach.csv` |
| `phan-tich` | Đọc bảng sạch, chia nhóm và đối chiếu Việt Nam | Bốn bảng CSV trong `ket_qua/bang/` |
| `bieu-do` | Đọc bảng sạch và vẽ ba biểu đồ | Ba tệp PNG trong `ket_qua/hinh/` |

### Cấu hình

Mặc định, chương trình đọc [cau_hinh.yaml](cau_hinh.yaml) ở thư mục gốc. Để chọn tệp khác, thay tên tệp sau `--cau-hinh` bằng đường dẫn tương đối.

```powershell
.\.venv\Scripts\python.exe chay.py --giai-doan tat-ca --cau-hinh cau_hinh.yaml
```

| Mục trong YAML | Thiết lập |
| --- | --- |
| `duong_dan` | Thư mục dữ liệu, kết quả và nhật ký |
| `nguon_du_lieu` | Địa chỉ tải, mã chỉ tiêu, khoảng năm và số bản ghi mỗi trang |
| `cot_chuan`, `lam_sach` | Tên cột, khóa ghép và quy tắc lọc dòng |
| `phan_tich` | Ngưỡng phân nhóm, số chữ số làm tròn, mã Việt Nam và hai tiểu vùng |
| `bieu_do` | Tên tệp hình và độ phân giải 200 dpi |

### Kiểm thử và khảo sát

Chạy bộ kiểm thử với dữ liệu mẫu trong [tests/du_lieu_mau/](tests/du_lieu_mau/).

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

Sau bước `nap`, mở [notebook khảo sát](notebooks/1.0-khao-sat-ban-dau.ipynb) trong VS Code hoặc Jupyter, chọn Python của `.venv` và chạy các ô từ trên xuống. Nếu môi trường chưa có kernel Python, cài thêm bằng lệnh sau.

```powershell
.\.venv\Scripts\python.exe -m pip install ipykernel
```

Notebook lưu bảng giá trị thiếu và độ phủ từng tiểu vùng trong `data/interim/khao_sat/`, đồng thời xuất năm dòng mẫu vào `ket_qua/bang/mau_du_lieu_tho_5_dong.csv`.

## Cấu trúc thư mục

| Đường dẫn | Nội dung |
| --- | --- |
| [chay.py](chay.py) | Điều phối các giai đoạn và ghi tệp tổng hợp |
| [cau_hinh.yaml](cau_hinh.yaml) | Tham số chạy và vị trí lưu dữ liệu |
| [src/dich_chuyen_lao_dong/](src/dich_chuyen_lao_dong/) | Mã nguồn của các lớp và hàm xử lý |
| [tests/](tests/) | Dữ liệu mẫu và kiểm thử từng mô-đun |
| [notebooks/](notebooks/) | Khảo sát dữ liệu trước khi làm sạch |
| [tai_lieu/](tai_lieu/) | Báo cáo, slide và từ điển dữ liệu |
| `data/raw/`, `data/external/` | Ba tệp JSON World Bank và danh mục địa lý |
| `data/interim/`, `data/processed/` | Bảng ghép, bảng khảo sát và bảng sạch |
| `ket_qua/` | Bảng phân tích, hình, JSON tổng hợp và nhật ký |
| [requirements.txt](requirements.txt) | Phiên bản thư viện |
| [PHAN_CONG.md](PHAN_CONG.md) | Phân công chi tiết của từng thành viên |

### Phân công

| MSSV | Thành viên | Phần phụ trách chính |
| --- | --- | --- |
| 22110117 | Phan Nguyễn Tuấn Minh | `cau_hinh.py`, `lop_co_so.py`, `chay.py` và tích hợp các mô-đun |
| 24280083 | Kiên Tô Mon | `nap.py`, `lam_sach.py`, `__init__.py` và từ điển dữ liệu |
| 24280052 | Lê Tiến Bình | Notebook khảo sát, `phan_tich.py`, `bieu_do.py`, báo cáo và slide |

## Danh sách lớp

| Tên lớp | Tệp nguồn | Trách nhiệm |
| --- | --- | --- |
| `CauHinhDuAn` | `cau_hinh.py` | Đọc và kiểm tra cấu hình YAML. |
| `BoNapDuLieu` | `lop_co_so.py` | Định nghĩa cách gọi chung cho các bộ nạp dữ liệu. |
| `BoNapApiWorldBank` | `nap.py` | Tải từng trang của một chỉ tiêu và đọc lại JSON đã lưu. |
| `BoNapCsvKhuVuc` | `nap.py` | Tải và đọc danh mục phân vùng địa lý. |
| `BoHopNhatDuLieu` | `nap.py` | Ghép ba chỉ tiêu với danh mục địa lý. |
| `BoQuanLyNap` | `nap.py` | Điều phối tải, đọc và ghép bốn nguồn đầu vào. |
| `BoChuanHoaDuLieu` | `lam_sach.py` | Chuẩn hóa chuỗi, năm và giá trị số. |
| `BoLamSach` | `lam_sach.py` | Kiểm tra khóa, loại dòng trùng và lọc theo điều kiện. |
| `BoThongKeLamSach` | `lam_sach.py` | Thống kê các vấn đề dữ liệu trước và sau xử lý. |
| `CauHinhPhanTich` | `phan_tich.py` | Lưu ngưỡng chia nhóm và tham số đối chiếu. |
| `BoPhanTichToanCau` | `phan_tich.py` | Tính trung bình, chênh lệch giữa nhóm và vị trí của Việt Nam. |
| `BoVeBieuDo` | `bieu_do.py` | Vẽ ba biểu đồ và lưu dưới dạng PNG. |
| `LoiCauHinhError` | `cau_hinh.py` | Báo cấu hình không hợp lệ. |
| `LoiDuLieuError`, `ThieuCotError`, `LoiKhoaGhepError` | `lop_co_so.py` | Báo lỗi dữ liệu, thiếu cột hoặc lỗi khóa ghép. |
| `LoiNapDuLieu` | `nap.py` | Báo lỗi tải hoặc đọc tệp nguồn. |
| `LoiLamSach` | `lam_sach.py` | Báo lỗi trong quá trình làm sạch. |
| `LoiDuAnError`, `DuLieuRongError`, `ThieuCotError`, `CotToanGiaTriThieuError` | `phan_tich.py` | Báo lỗi phân tích khi bảng rỗng, thiếu cột hoặc cột không có số liệu. |

## Quyết định làm sạch dữ liệu

| Vấn đề | Cách xử lý | Lý do |
| --- | --- | --- |
| Mỗi tệp World Bank có 125 dòng thiếu mã | Loại trước khi ghép theo mã và năm. | Không thể xác định các dòng trống mã có thuộc cùng một nền kinh tế hay không. |
| Năm và chỉ tiêu có thể lưu dưới dạng chuỗi | Chuyển năm sang số nguyên và các chỉ tiêu sang số thực. | Cần so sánh đúng mốc thời gian và tính được trung bình. |
| Trùng cặp mã và năm | Giữ dòng đầu tiên khi làm sạch. Bộ dữ liệu này không có khóa trùng. | Mỗi nền kinh tế chỉ đóng góp một lần trong một năm. |
| 1.150 dòng thiếu tiểu vùng | Loại các mã không ghép được với danh mục địa lý, gồm cả mã tổng hợp như `WLD`. | Tránh tính cả một vùng lẫn các quốc gia trong vùng. Quy tắc này cũng loại các mã như `XKX` và `CHI`. |
| Thiếu số liệu ở một hoặc nhiều chỉ tiêu | Loại 132 dòng thiếu cả ba chỉ tiêu. Giữ các ô thiếu còn lại và tính riêng mẫu số từng chỉ tiêu. | Thay giá trị thiếu bằng 0 sẽ làm thay đổi trung bình. |

Bảng ghép có **6.525 dòng** và 6.019 ô thiếu. Sau khi lọc, bảng sạch còn **5.243 dòng** của **213 nền kinh tế**. Trong đó, 602 dòng thiếu tỷ trọng lao động dịch vụ nên không thể xếp vào ba nhóm dịch vụ.

## Kết quả chính

**Trong cả 25 năm, nhóm có tỷ trọng lao động dịch vụ cao luôn dẫn đầu về tỷ trọng chế tạo công nghệ.** Năm 2024, nhóm cao hơn nhóm thấp 17,30 điểm phần trăm về chế tạo. Tuy nhiên, nhóm trung bình có tốc độ tăng trưởng GDP/người cao nhất năm đó.

### So sánh ba nhóm năm 2024

Số trong ngoặc là số nền kinh tế có dữ liệu cho từng chỉ tiêu. Chẳng hạn, nhóm thấp có 32 nền kinh tế nhưng chỉ 23 có số liệu về chế tạo.

| Nhóm dịch vụ | Số nền kinh tế | Chế tạo công nghệ | Tăng trưởng GDP/người |
| --- | ---: | ---: | ---: |
| Thấp | 32 | 15,38% (23) | 2,14% (30) |
| Trung bình | 61 | 17,57% (47) | 3,18% (59) |
| Cao | 88 | 32,68% (78) | 1,30% (86) |

### Việt Nam so với khu vực năm 2024

Việt Nam có **39,81%** lao động làm việc trong khu vực dịch vụ, thấp hơn ngưỡng vào nhóm trung bình 0,19 điểm phần trăm. Dù thuộc nhóm thấp, Việt Nam vẫn vượt trung bình của cả hai tiểu vùng về chế tạo công nghệ và tăng trưởng GDP/người.

| Chỉ tiêu | Việt Nam | Đông Nam Á | Đông Á | Việt Nam trừ Đông Nam Á | Việt Nam trừ Đông Á |
| --- | ---: | ---: | ---: | ---: | ---: |
| Lao động dịch vụ | 39,81% | 53,39% | 62,61% | −13,58 | −22,80 |
| Chế tạo công nghệ | 39,77% | 35,20% | 35,48% | +4,57 | +4,29 |
| Tăng trưởng GDP/người | 6,37% | 1,80% | 3,40% | +4,57 | +2,97 |

Hai cột cuối tính bằng **điểm phần trăm**. Năm 2024, tỷ trọng chế tạo của Việt Nam cao hơn trung bình Đông Nam Á 4,57 điểm phần trăm. Tăng trưởng GDP/người cũng có mức chênh lệch đúng bằng 4,57 điểm phần trăm.

Thành phần từng nhóm thay đổi qua các năm và 1.421 trong 5.243 dòng thiếu số liệu chế tạo. Các so sánh này chưa đủ để kết luận rằng chuyển lao động sang dịch vụ làm tăng trưởng GDP/người nhanh hơn.

### Tệp đầu ra

| Đường dẫn | Nội dung |
| --- | --- |
| `ket_qua/bang/01_theo_nam_va_nhom.csv` | Trung bình và số quan sát của từng nhóm theo năm |
| `ket_qua/bang/02_chenh_lech_nhom_theo_nam.csv` | Chênh lệch giữa từng cặp nhóm |
| `ket_qua/bang/03_doi_chieu_viet_nam.csv` | Giá trị, thứ hạng và chênh lệch của Việt Nam so với hai tiểu vùng |
| `ket_qua/bang/04_tong_hop_theo_tieu_vung.csv` | Thống kê từng tiểu vùng trong toàn bộ giai đoạn |
| `ket_qua/hinh/` | Ba biểu đồ về chế tạo, tăng trưởng GDP/người và đối chiếu Việt Nam |
| `ket_qua/tom_tat.json` | Thống kê làm sạch, kết quả phân tích và danh sách tệp đầu ra |
| `ket_qua/nhat_ky.log` | Nhật ký các giai đoạn và thông báo lỗi nếu có |

## Môi trường

Nhóm sử dụng **Python 3.12.10 trên Windows**. Các thư viện chính gồm pandas, NumPy, PyYAML, Requests, Matplotlib, Pillow và pytest. Phiên bản của từng thư viện được ghi trong [requirements.txt](requirements.txt).
