# Từ Điển Dữ Liệu

Tài liệu mô tả ý nghĩa, đơn vị đo và miền giá trị của các trường dữ liệu trong dự án.

---

## 1. Dữ liệu chỉ số kinh tế World Bank (JSON)

| Tên trường / Chỉ số | Ý nghĩa | Đơn vị đo | Miền giá trị |
| :--- | :--- | :--- | :--- |
| `countryiso3code` | Mã quốc gia chuẩn ISO-3166 Alpha-3 | Không có (mã định danh) | Chuỗi 3 chữ cái in hoa (ví dụ: `"VNM"`, `"THA"`, `"JPN"`), không rỗng |
| `country.value` | Tên quốc gia hoặc vùng lãnh thổ | Không có (văn bản) | Chuỗi ký tự khác rỗng (ví dụ: `"Viet Nam"`, `"Japan"`) |
| `date` | Năm quan sát của dữ liệu | Năm (`year`) | Số nguyên trong khoảng `[2000, 2024]` |
| `SL.SRV.EMPL.ZS` | Tỷ trọng lao động làm việc trong khu vực dịch vụ trên tổng số lao động | Phần trăm (`%`) | Số thực trong khoảng `[0.0, 100.0]` hoặc `null`|
| `NV.MNF.TECH.ZS.UN` | Tỷ trọng giá trị gia tăng của ngành chế biến, chế tạo công nghệ trung bình và cao | Phần trăm (`%`) | Số thực trong khoảng `[0.0, 100.0]` hoặc `null`|
| `NY.GDP.PCAP.KD.ZG` | Tốc độ tăng trưởng GDP bình quân đầu người hằng năm (theo giá cố định) | Phần trăm/năm (`%/năm`) | Số thực âm, dương hoặc bằng `0` (thực tế thường trong `[-50.0, 50.0]`) hoặc `null` |

---

## 2. Dữ liệu phân vùng địa lý (CSV)

| Tên cột | Ý nghĩa | Đơn vị đo | Miền giá trị |
| :--- | :--- | :--- | :--- |
| `name` | Tên quốc gia/vùng lãnh thổ chuẩn quốc tế | Không có (văn bản) | Chuỗi ký tự khác rỗng (ví dụ: `"Viet Nam"`, `"Korea, Republic of"`) |
| `alpha-2` | Mã quốc gia 2 ký tự | Không có (mã định danh) | Chuỗi 2 chữ cái in hoa (ví dụ: `"VN"`, `"JP"`) |
| `alpha-3` | Mã quốc gia 3 ký tự (dùng để nối với `countryiso3code`) | Không có (mã định danh) | Chuỗi 3 chữ cái in hoa (ví dụ: `"VNM"`, `"JPN"`) |
| `region` | Tên châu lục | Không có (phân loại) | `"Asia"`, `"Europe"`, `"Americas"`, `"Africa"`, `"Oceania"` |
| `sub-region` | Tên tiểu vùng địa lý | Không có (phân loại) | `"South-eastern Asia"`, `"Eastern Asia"`, và các tiểu vùng chuẩn UN M49 khác |

