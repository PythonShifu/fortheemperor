# Phân tích dịch chuyển lao động khu vực dịch vụ, công nghiệp chế tạo công nghệ và tăng trưởng kinh tế trên toàn cầu, đối chiếu cho Việt Nam (2000–2024)

**Học phần:** MTH10605 — Python cho Khoa học Dữ liệu · **Lớp:** 24KDL · **Nhóm:** Nhóm 34

## Cau hoi phan tich

Trong giai đoạn 2000–2024 trên toàn cầu, tỷ trọng giá trị gia tăng công nghiệp chế tạo công nghệ trung bình – cao (% tổng ngành chế tạo) và tốc độ tăng trưởng GDP bình quân đầu người (%/năm) thay đổi và chênh lệch ra sao giữa ba nhóm quốc gia theo tỷ trọng lao động dịch vụ (thấp `< 40%`, trung bình `40–60%` và cao `> 60%`), và Việt Nam đang ở vị trí nào khi đối chiếu với các quốc gia Đông Nam Á và Đông Á?

## Nguon du lieu

* **Nguồn 1 — World Bank Open Data REST API v2** (giấy phép `CC BY 4.0` — https://datacatalog.worldbank.org/public-licenses):
  * `SL.SRV.EMPL.ZS`: Tỷ trọng lao động khu vực dịch vụ (`%`).
  * `NV.MNF.TECH.ZS.UN`: Tỷ trọng giá trị gia tăng công nghiệp chế tạo công nghệ trung bình và cao (`%`).
  * `NY.GDP.PCAP.KD.ZG`: Tốc độ tăng trưởng GDP thực bình quân đầu người hằng năm (`%/năm`).
  * Đường dẫn gốc: `https://api.worldbank.org/v2/country/all/indicator`
* **Nguồn 2 — Danh mục Quốc gia và Phân vùng địa lý ISO-3166 / UN M49** (giấy phép `CC BY-SA 4.0` — https://creativecommons.org/licenses/by-sa/4.0/):
  * Tệp cục bộ: `data/external/quoc_gia_khu_vuc.csv` (249 dòng, 11 cột).
  * Đường dẫn gốc: `https://raw.githubusercontent.com/lukes/ISO-3166-Countries-with-Regional-Codes/master/all/all.csv`

## Cach chay

Đặt 3 tệp JSON World Bank vào `data/raw/` và `quoc_gia_khu_vuc.csv` vào `data/external/` (hoặc để `chay.py` tự tải về ở lần chạy đầu). Chạy từ thư mục gốc dự án trên terminal:

```bash
python -m venv .venv
# Windows CMD: .venv\Scripts\activate.bat | macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python chay.py --giai-doan tat-ca
pytest -q

Có thể chạy riêng từng giai đoạn (nap, lam-sach, phan-tich, bieu-do, tat-ca) và chỉ định --cau-hinh cau_hinh.yaml

# Cau truc thu muc

```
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

| Lớp | Tệp chứa | Trách nhiệm |
| --- | --- | --- |
| `CauHinhDuAn`, `LoiCauHinhError` | `src/dich_chuyen_lao_dong/cau_hinh.py` | Đọc và kiểm tra `cau_hinh.yaml`, chặn đường dẫn tuyệt đối và tham số sai miền |
| `BoNapDuLieu(ABC)`, `LoiDuLieuError`, `ThieuCotError`, `LoiKhoaGhepError` | `src/dich_chuyen_lao_dong/lop_co_so.py` | Lớp trừu tượng cơ sở cho các bộ nạp và hệ thống ngoại lệ gốc |
| `BoNapApiWorldBank`, `BoNapCsvKhuVuc`, `BoHopNhatDuLieu`, `BoQuanLyNap`, `LoiNapDuLieu` | `src/dich_chuyen_lao_dong/nap.py` | Tải API World Bank phân trang có thử lại, đọc cache và hợp nhất 4 bảng nguồn |
| `BoChuanHoaDuLieu`, `BoLamSach`, `BoThongKeLamSach`, `LoiLamSach` | `src/dich_chuyen_lao_dong/lam_sach.py` | Chuẩn hóa kiểu/chuỗi, lọc mã tổng hợp và thống kê 4 loại khuyết tật |
| `CauHinhPhanTich`, `BoPhanTichToanCau`, `LoiDuAnError`, `DuLieuRongError`, `CotToanGiaTriThieuError` | `src/dich_chuyen_lao_dong/phan_tich.py` | Phân 3 bậc dịch vụ, tổng hợp nhóm và đối chiếu Việt Nam theo năm |
| `BoVeBieuDo` | `src/dich_chuyen_lao_dong/bieu_do.py` | Vẽ và xuất 3 biểu đồ PNG đạt 200 dpi không gọi `plt.show()` |

## Quyet dinh lam sach du lieu

Dữ liệu hợp nhất sau nạp gồm **6.525 dòng thô** (6.019 ô thiếu được nhận diện); sau làm sạch còn **5.243 dòng sạch** (213 nền kinh tế, giai đoạn 2000–2024):

| Khuyết tật gặp phải | Cách xử lý | Lý do chọn |
| --- | --- | --- |
| Mã ISO-3 trống & đơn vị tổng hợp World Bank (`AFE`, `WLD`, `EAS`...) | Loại dòng thiếu khóa `(ma_quoc_gia, nam)` và dòng không có `tieu_vung` sau khi nối ISO-3166 (gồm `CHI`, `XKX`) | Tránh ghép chồng mã trống và tránh tính kép vùng tổng hợp cùng các quốc gia |
| Năm lưu dạng chuỗi & giá trị sai kiểu | Chuẩn hóa `nam` sang `Int64` trong khoảng cấu hình và 3 chỉ số sang `float` | Đảm bảo lọc thời gian và tính toán số học chính xác |
| Bản ghi trùng khóa `(ma_quoc_gia, nam)` | Giữ bản ghi đầu tiên (`keep="first"`), sắp xếp ổn định | Đảm bảo mỗi cặp quốc gia – năm xuất hiện duy nhất một lần |
| Dòng trống cả 3 chỉ số (132 dòng) & thiếu cục bộ | Loại 132 dòng trống cả 3 chỉ số; giữ `NaN` cục bộ không điền 0 hay nội suy | Không làm lệch phân phối; mỗi trung bình tính đúng trên tập nước có quan sát |

## Ket qua chinh

Các chỉ số đối chiếu trực tiếp từ `ket_qua/tom_tat.json` (`so_dong_tho = 6.525`, `so_dong_sach = 5.243`, `pytest -q` đạt `36/36 passed`):

- **Chế tạo công nghệ trung bình – cao (%):** Trong cả 25 năm, thứ tự luôn là `Cao > Trung bình > Thấp`. Năm 2024: nhóm cao đạt **32,68%**, nhóm trung bình **17,57%**, nhóm thấp **15,38%** (cao trừ thấp **17,30 điểm %**).
- **Tăng trưởng GDP bình quân đầu người (%/năm):** Năm 2024, nhóm dịch vụ trung bình dẫn đầu (**3,18%/năm**), tiếp theo là nhóm thấp (**2,14%/năm**) và nhóm cao (**1,30%/năm**).
- **Đối chiếu Việt Nam năm 2024:** Lao động dịch vụ đạt **39,81%** (nhóm thấp, cách ngưỡng 40% đúng 0,19 điểm %), nhưng chế tạo công nghệ đạt **39,77%** và tăng trưởng GDP/người đạt **6,37%/năm** — vượt trung bình Đông Nam Á (**+4,57 điểm %** chế tạo; **+4,57 điểm %** GDP/người) và vượt trung bình Đông Á (**+4,29 điểm %** chế tạo; **+2,97 điểm %** GDP/người).

## Moi truong

- **Python:** `3.12.10` (chạy thử trên Windows 11), quản lý bằng `.venv` và `requirements.txt` ghim phiên bản chính xác (`==`).
- **Thư viện chính:** `pandas`, `numpy`, `PyYAML`, `requests`, `matplotlib`, `Pillow`, `pytest`.