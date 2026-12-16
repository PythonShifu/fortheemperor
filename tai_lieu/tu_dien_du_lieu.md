# Từ điển dữ liệu

Tài liệu mô tả đầy đủ ý nghĩa, đơn vị đo và miền giá trị hợp lệ cho cả dữ liệu thô đầu vào và bảng sạch chuẩn hóa sau hợp nhất.

## 1. Dữ liệu thô nguồn 1 — World Bank Open Data REST API v2 (JSON)

| Tên trường / Chỉ số | Ý nghĩa | Đơn vị đo | Miền giá trị hợp lệ |
| :--- | :--- | :--- | :--- |
| `countryiso3code` | Mã quốc gia ISO-3166 Alpha-3 | Mã định danh | Chuỗi 3 ký tự in hoa (`VNM`, `THA`, `JPN`...); có 125 dòng trống cần loại |
| `country.value` | Tên quốc gia hoặc nhóm vùng | Văn bản | Chuỗi ký tự khác rỗng |
| `date` | Năm quan sát (lưu dạng chuỗi trong JSON) | Năm (`year`) | Chuỗi số nguyên từ `"2000"` đến `"2024"` |
| `SL.SRV.EMPL.ZS` | Tỷ trọng lao động khu vực dịch vụ trên tổng việc làm | Phần trăm (`%`) | Số thực `[0.0, 100.0]` hoặc `null` |
| `NV.MNF.TECH.ZS.UN` | Tỷ trọng giá trị gia tăng công nghiệp chế tạo công nghệ trung bình – cao | Phần trăm (`%`) | Số thực `[0.0, 100.0]` hoặc `null` |
| `NY.GDP.PCAP.KD.ZG` | Tốc độ tăng trưởng GDP thực bình quân đầu người hằng năm | Phần trăm/năm (`%/năm`) | Số thực hữu hạn hoặc `null` |

## 2. Dữ liệu thô nguồn 2 — Danh mục Quốc gia và Phân vùng ISO-3166 (CSV)

| Tên cột | Ý nghĩa | Đơn vị đo | Miền giá trị hợp lệ |
| :--- | :--- | :--- | :--- |
| `alpha-3` | Mã quốc gia 3 ký tự (khóa nối với `countryiso3code`) | Mã định danh | Chuỗi 3 ký tự in hoa (`VNM`, `JPN`...) |
| `name` | Tên quốc gia/vùng lãnh thổ chuẩn quốc tế | Văn bản | Chuỗi khác rỗng |
| `region` | Châu lục theo chuẩn UN M49 | Phân loại | `Asia`, `Europe`, `Americas`, `Africa`, `Oceania` |
| `sub-region` | Tiểu vùng địa lý theo chuẩn UN M49 | Phân loại | `South-eastern Asia`, `Eastern Asia`, và các tiểu vùng khác |

## 3. Bảng sạch hợp nhất (`data/processed/du_lieu_sach.csv`)

| Tên cột chuẩn (`cau_hinh.yaml`) | Ý nghĩa | Đơn vị đo | Miền giá trị hợp lệ |
| :--- | :--- | :--- | :--- |
| `ma_quoc_gia` | Mã quốc gia ISO-3166 Alpha-3 chuẩn hóa in hoa | Mã định danh | 3 ký tự in hoa duy nhất theo từng năm |
| `nam` | Năm quan sát (kiểu nguyên `Int64`) | Năm | Số nguyên trong `[2000, 2024]` |
| `ten_quoc_gia` | Tên quốc gia chuẩn hóa khoảng trắng | Văn bản | Chuỗi ký tự khác rỗng |
| `chau_luc` | Châu lục (ánh xạ từ `region`) | Phân loại | 5 châu lục chuẩn UN M49 |
| `tieu_vung` | Tiểu vùng địa lý (ánh xạ từ `sub-region`) | Phân loại | Không rỗng (đã loại mã tổng hợp World Bank) |
| `dich_vu` | Tỷ trọng lao động dịch vụ (`SL.SRV.EMPL.ZS`) | `%` | `[0.0, 100.0]` hoặc `NaN` |
| `cn_che_tao` | Tỷ trọng giá trị gia tăng chế tạo công nghệ trung bình – cao (`NV.MNF.TECH.ZS.UN`) | `%` | `[0.0, 100.0]` hoặc `NaN` |
| `tang_truong_gdp` | Tốc độ tăng trưởng GDP bình quân đầu người (`NY.GDP.PCAP.KD.ZG`) | `%/năm` | Số thực hữu hạn hoặc `NaN` |
| `nhom_dich_vu` | Phân bậc dịch vụ sinh trong pha phân tích | Phân loại | `thap` (`<40%`), `trung_binh` (`40-60%`), `cao` (`>60%`) |
