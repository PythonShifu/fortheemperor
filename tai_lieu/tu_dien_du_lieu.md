# Từ điển dữ liệu

Nhóm 34 nghiên cứu mối liên hệ giữa tỷ trọng lao động dịch vụ, tỷ trọng chế tạo công nghệ trung bình và cao, và tăng trưởng GDP thực bình quân đầu người trong giai đoạn 2000–2024.

*Quy ước* — Dấu “—” trong cột đơn vị nghĩa là không có đơn vị đo. Ô trống biểu thị giá trị thiếu. Số 0 là một giá trị quan sát được và vẫn được tính vào trung bình.

---

## 1. Danh mục các bảng dữ liệu

Các đường dẫn tính từ thư mục gốc của dự án. Quy mô được ghi theo số dòng × số cột, không tính hàng tiêu đề CSV và phần thông tin phân trang của JSON.

| Tệp lưu | Giai đoạn | Một dòng biểu diễn | Khóa chính | Quy mô |
| --- | --- | --- | --- | --- |
| `data/raw/SL.SRV.EMPL.ZS.json` | Nguồn World Bank | Lao động dịch vụ theo nền kinh tế và năm | Mã World Bank + năm¹ | 6.650 × 8 |
| `data/raw/NV.MNF.TECH.ZS.UN.json` | Nguồn World Bank | Chế tạo công nghệ theo nền kinh tế và năm | Mã World Bank + năm¹ | 6.650 × 8 |
| `data/raw/NY.GDP.PCAP.KD.ZG.json` | Nguồn World Bank | Tăng trưởng GDP/người theo nền kinh tế và năm | Mã World Bank + năm¹ | 6.650 × 8 |
| `data/external/quoc_gia_khu_vuc.csv` | Danh mục | Một quốc gia hoặc vùng lãnh thổ | `alpha-3` | 249 × 11 |
| `data/interim/du_lieu_api_tho.csv` | Sau ghép | Một nền kinh tế trong một năm | `ma_quoc_gia` + `nam` | 6.525 × 8 |
| `data/processed/du_lieu_sach.csv` | Sau làm sạch | Một nền kinh tế trong một năm | `ma_quoc_gia` + `nam` | 5.243 × 8 |
| `ket_qua/bang/01_theo_nam_va_nhom.csv` | Phân tích | Một nhóm trong một năm | `nam` + `nhom_dich_vu` | 75 × 7 |
| `ket_qua/bang/02_chenh_lech_nhom_theo_nam.csv` | Phân tích | Một cặp nhóm có thứ tự trong một năm | `nam` + `nhom_a` + `nhom_b` | 75 × 5 |
| `ket_qua/bang/03_doi_chieu_viet_nam.csv` | Phân tích | Việt Nam so với một tiểu vùng trong một năm | `nam` + `tieu_vung` | 50 × 19 |
| `ket_qua/bang/04_tong_hop_theo_tieu_vung.csv` | Phân tích | Một tiểu vùng trong toàn kỳ | `tieu_vung` | 17 × 17 |

¹ Mỗi tệp chỉ chứa một chỉ tiêu. Có 125 dòng thiếu mã trong mỗi tệp nên chương trình loại các dòng này trước khi ghép.

---

## 2. Các bảng đầu vào

### 2.1. Ba tệp chỉ tiêu World Bank

Nguồn [World Development Indicators](https://databank.worldbank.org/source/world-development-indicators). Mỗi phản hồi JSON gồm thông tin phân trang và danh sách quan sát. Ba tệp dùng chung tám trường dưới đây.

| Tên cột | Kiểu dữ liệu | Đơn vị | Miền giá trị | Ý nghĩa |
| --- | --- | --- | --- | --- |
| `indicator` | Đối tượng | — | id, value | Mã và tên chỉ tiêu. |
| `country` | Đối tượng | — | id, value | Mã và tên nền kinh tế hoặc vùng tổng hợp. |
| `countryiso3code` | Chuỗi | — | 3 ký tự hoặc trống | Mã dùng để ghép. Có thể là mã tổng hợp như AFE. |
| `date` | Chuỗi | Năm | 2000–2024 | Năm ghi nhận chỉ tiêu. |
| `value` | Số thực hoặc null | Theo chỉ tiêu | Xem bảng dưới | Giá trị quan sát của năm. |
| `unit` | Chuỗi | — | Văn bản hoặc trống | Đơn vị do API trả về. |
| `obs_status` | Chuỗi | — | Mã hoặc trống | Trạng thái quan sát. |
| `decimal` | Số nguyên | Chữ số | ≥ 0 | Số chữ số thập phân API đề xuất khi hiển thị. |

| Mã chỉ tiêu | Tên sau ghép | Đơn vị | Miền giá trị | Ý nghĩa |
| --- | --- | --- | --- | --- |
| `SL.SRV.EMPL.ZS` | `dich_vu` | % | 0–100 | Tỷ lệ người làm việc trong ngành dịch vụ trên tổng số người có việc làm. |
| `NV.MNF.TECH.ZS.UN` | `cn_che_tao` | % | 0–100 | Tỷ trọng giá trị gia tăng của các ngành công nghệ trung bình và cao trong tổng giá trị gia tăng ngành chế tạo. |
| `NY.GDP.PCAP.KD.ZG` | `tang_truong_gdp` | %/năm | Có thể âm | Tốc độ tăng GDP thực bình quân đầu người so với năm trước. |

### 2.2. Danh mục quốc gia và khu vực

Nguồn [ISO-3166 Countries with Regional Codes](https://github.com/lukes/ISO-3166-Countries-with-Regional-Codes). Các mã số được đọc dưới dạng chuỗi để giữ số 0 đầu mã, chẳng hạn 004 của Afghanistan.

| Tên cột | Kiểu dữ liệu | Đơn vị | Miền giá trị | Ý nghĩa |
| --- | --- | --- | --- | --- |
| `name` | Chuỗi | — | Tên tiếng Anh | Tên quốc gia hoặc vùng lãnh thổ |
| `alpha-2` | Chuỗi | — | 2 chữ cái | Mã quốc gia hai chữ cái |
| `alpha-3` | Chuỗi | — | 3 chữ cái | Mã dùng để ghép với World Bank |
| `country-code` | Chuỗi | — | 3 chữ số | Mã số quốc gia |
| `iso_3166-2` | Chuỗi | — | ISO 3166-2:XX | Tham chiếu phân khu hành chính |
| `region` | Chuỗi | — | Tên hoặc trống | Châu lục |
| `sub-region` | Chuỗi | — | Tên hoặc trống | Tiểu vùng dùng để đối chiếu |
| `intermediate-region` | Chuỗi | — | Tên hoặc trống | Vùng trung gian |
| `region-code` | Chuỗi | — | 3 chữ số hoặc trống | Mã châu lục |
| `sub-region-code` | Chuỗi | — | 3 chữ số hoặc trống | Mã tiểu vùng |
| `intermediate-region-code` | Chuỗi | — | 3 chữ số hoặc trống | Mã vùng trung gian |

---

## 3. Bảng sau ghép và các bảng kết quả

### 3.1. Bảng ghép và bảng sạch

Chương trình ghép ba chỉ tiêu theo mã và năm, giữ cặp mã và năm có ở ít nhất một nguồn. Sau đó, chương trình tra thông tin địa lý bằng cột `alpha-3`. Hai bảng có cùng tám cột.

| STT | Tên cột | Cột gốc | Kiểu dữ liệu | Đơn vị | Miền giá trị | Ý nghĩa |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `ma_quoc_gia` | `countryiso3code` | Chuỗi | — | 3 ký tự | Mã nền kinh tế. |
| 2 | `nam` | `date` | Số nguyên | Năm | 2000–2024 | Năm quan sát. |
| 3 | `ten_quoc_gia` | `country.value` | Chuỗi | — | Tên | Tên nền kinh tế theo World Bank. |
| 4 | `chau_luc` | `region` | Chuỗi | — | Tên hoặc trống | Châu lục theo danh mục ISO. |
| 5 | `tieu_vung` | `sub-region` | Chuỗi | — | Tên hoặc trống | Bắt buộc trong bảng sạch. |
| 6 | `dich_vu` | `SL.SRV.EMPL.ZS` | Số thực | % | 0–100 hoặc thiếu | Tỷ lệ người làm việc trong ngành dịch vụ trên tổng số người có việc làm. |
| 7 | `cn_che_tao` | `NV.MNF.TECH.ZS.UN` | Số thực | % | 0–100 hoặc thiếu | Tỷ trọng giá trị gia tăng của các ngành công nghệ trung bình và cao trong tổng giá trị gia tăng ngành chế tạo. |
| 8 | `tang_truong_gdp` | `NY.GDP.PCAP.KD.ZG` | Số thực | %/năm | Có thể âm hoặc thiếu | Tốc độ tăng GDP thực bình quân đầu người so với năm trước. |

Từ 6.525 dòng, chương trình loại 1.150 dòng thiếu tiểu vùng, rồi loại 132 dòng thiếu cả ba chỉ tiêu. Bảng sạch còn 5.243 dòng thuộc 213 nền kinh tế. Trong đó, 602 dòng thiếu tỷ trọng lao động dịch vụ, 1.421 dòng thiếu tỷ trọng chế tạo và 105 dòng thiếu tăng trưởng GDP/người.

### 3.2. Trung bình theo năm và nhóm

`01_theo_nam_va_nhom.csv` — Chương trình tạo `nhom_dich_vu` khi phân tích. Dòng thiếu tỷ trọng lao động dịch vụ không được xếp nhóm. Mỗi nền kinh tế có trọng số như nhau. Mỗi chỉ tiêu có mẫu số riêng.

| Tên cột | Kiểu dữ liệu | Đơn vị | Miền giá trị | Ý nghĩa |
| --- | --- | --- | --- | --- |
| `nam` | Số nguyên | Năm | 2000–2024 | Năm quan sát. |
| `nhom_dich_vu` | Chuỗi | — | Xem mục 4.1 | Nhóm theo tỷ trọng việc làm dịch vụ của năm đó. |
| `so_quoc_gia` | Số nguyên | Nền kinh tế | ≥ 0 | Tổng số nền kinh tế được xếp vào nhóm. |
| `che_tao_trung_binh` | Số thực | % | 0–100 hoặc thiếu | Trung bình nhóm về chế tạo công nghệ. |
| `che_tao_so_quan_sat` | Số nguyên | Nền kinh tế | ≥ 0 | Số nền kinh tế có số liệu chế tạo công nghệ. |
| `gdp_trung_binh` | Số thực | %/năm | Có thể âm hoặc thiếu | Trung bình nhóm về tăng trưởng GDP/người. |
| `gdp_so_quan_sat` | Số nguyên | Nền kinh tế | ≥ 0 | Số nền kinh tế có số liệu tăng trưởng GDP/người. |

Ví dụ, năm 2024 nhóm thấp có 32 nền kinh tế. Chỉ 23 nền kinh tế có số liệu chế tạo nên trung bình 15,38% được tính trên 23 quan sát.

### 3.3. Chênh lệch giữa các nhóm theo năm

`02_chenh_lech_nhom_theo_nam.csv` — Hai cột có hậu tố `_trung_binh` ở đây lưu **chênh lệch**. Mỗi năm có ba phép trừ gồm trung bình trừ thấp, cao trừ trung bình và cao trừ thấp.

| Tên cột | Kiểu dữ liệu | Đơn vị | Miền giá trị | Ý nghĩa |
| --- | --- | --- | --- | --- |
| `nam` | Số nguyên | Năm | 2000–2024 | Năm quan sát. |
| `che_tao_trung_binh` | Số thực | Điểm phần trăm | Âm, 0 hoặc dương hoặc thiếu | Trung bình chế tạo nhóm A trừ nhóm B. |
| `gdp_trung_binh` | Số thực | Điểm phần trăm | Âm, 0 hoặc dương hoặc thiếu | Trung bình tăng trưởng GDP/người nhóm A trừ nhóm B. |
| `nhom_a` | Chuỗi | — | Xem mục 4.1 | Nhóm A trong phép tính A − B. |
| `nhom_b` | Chuỗi | — | Xem mục 4.1 | Nhóm dùng làm mốc so sánh. |

### 3.4. Đối chiếu Việt Nam với hai tiểu vùng

`03_doi_chieu_viet_nam.csv` — Mỗi năm có hai dòng. Việt Nam được loại khỏi tập đối chiếu khi tính trung bình. Hạng của Việt Nam bằng 1 cộng số nền kinh tế có giá trị cao hơn Việt Nam. Các giá trị bằng nhau được xếp cùng hạng.

| Tên cột | Kiểu dữ liệu | Đơn vị | Miền giá trị | Ý nghĩa |
| --- | --- | --- | --- | --- |
| `nam` | Số nguyên | Năm | 2000–2024 | Năm quan sát. |
| `tieu_vung` | Chuỗi | — | Xem mục 4.2 | Tiểu vùng đối chiếu. |
| `nhom_dich_vu` | Chuỗi | — | Xem mục 4.1 | Nhóm lao động dịch vụ của Việt Nam. |
| `so_quoc_gia` | Số nguyên | Nền kinh tế | ≥ 0 | Số nền kinh tế đối chiếu, chưa xét thiếu từng chỉ tiêu. |
| `dich_vu` | Số thực | % | 0–100 hoặc thiếu | Giá trị lao động dịch vụ của Việt Nam. |
| `lao_dong_trung_binh` | Số thực | % | 0–100 hoặc thiếu | Trung bình tiểu vùng về lao động dịch vụ. |
| `lao_dong_so_quan_sat` | Số nguyên | Nền kinh tế | ≥ 0 | Số nền kinh tế có số liệu lao động dịch vụ. |
| `lao_dong_hang_viet_nam` | Số nguyên | Hạng | Từ 1 hoặc thiếu | Hạng của Việt Nam về lao động dịch vụ. |
| `chenh_lech_lao_dong` | Số thực | Điểm phần trăm | Âm, 0 hoặc dương hoặc thiếu | Việt Nam trừ trung bình tiểu vùng về lao động dịch vụ. |
| `cn_che_tao` | Số thực | % | 0–100 hoặc thiếu | Giá trị chế tạo công nghệ của Việt Nam. |
| `che_tao_trung_binh` | Số thực | % | 0–100 hoặc thiếu | Trung bình tiểu vùng về chế tạo công nghệ. |
| `che_tao_so_quan_sat` | Số nguyên | Nền kinh tế | ≥ 0 | Số nền kinh tế có số liệu chế tạo công nghệ. |
| `che_tao_hang_viet_nam` | Số nguyên | Hạng | Từ 1 hoặc thiếu | Hạng của Việt Nam về chế tạo công nghệ. |
| `chenh_lech_che_tao` | Số thực | Điểm phần trăm | Âm, 0 hoặc dương hoặc thiếu | Việt Nam trừ trung bình tiểu vùng về chế tạo công nghệ. |
| `tang_truong_gdp` | Số thực | %/năm | Có thể âm hoặc thiếu | Giá trị tăng trưởng GDP/người của Việt Nam. |
| `gdp_trung_binh` | Số thực | %/năm | Có thể âm hoặc thiếu | Trung bình tiểu vùng về tăng trưởng GDP/người. |
| `gdp_so_quan_sat` | Số nguyên | Nền kinh tế | ≥ 0 | Số nền kinh tế có số liệu tăng trưởng GDP/người. |
| `gdp_hang_viet_nam` | Số nguyên | Hạng | Từ 1 hoặc thiếu | Hạng của Việt Nam về tăng trưởng GDP/người. |
| `chenh_lech_gdp` | Số thực | Điểm phần trăm | Âm, 0 hoặc dương hoặc thiếu | Việt Nam trừ trung bình tiểu vùng về tăng trưởng GDP/người. |

Ví dụ, năm 2024 tỷ trọng chế tạo công nghệ của Việt Nam đạt 39,77%, cao hơn trung bình Đông Nam Á 4,57 điểm phần trăm.

### 3.5. Tổng hợp theo tiểu vùng

`04_tong_hop_theo_tieu_vung.csv` — Mỗi dòng tổng hợp toàn bộ các năm của một tiểu vùng. Một nền kinh tế có thể đóng góp nhiều lần. Tổng các tỷ lệ chỉ là tổng số học, không biểu diễn tỷ lệ chung của tiểu vùng.

| Tên cột | Kiểu dữ liệu | Đơn vị | Miền giá trị | Ý nghĩa |
| --- | --- | --- | --- | --- |
| `tieu_vung` | Chuỗi | — | 17 tiểu vùng | Tên tiểu vùng theo danh mục ISO. |
| `nam_count` | Số nguyên | Quan sát | ≥ 0 | Số dòng có giá trị năm quan sát. |
| `nam_sum` | Số thực | Năm | ≥ 0 hoặc thiếu | Tổng số học của các giá trị năm quan sát. |
| `nam_mean` | Số thực | Năm | 2000–2024 hoặc thiếu | Trung bình của các giá trị năm quan sát. |
| `nam_median` | Số thực | Năm | 2000–2024 hoặc thiếu | Trung vị của các giá trị năm quan sát. |
| `dich_vu_count` | Số nguyên | Quan sát | ≥ 0 | Số dòng có giá trị lao động dịch vụ. |
| `dich_vu_sum` | Số thực | % | ≥ 0 hoặc thiếu | Tổng số học của các giá trị lao động dịch vụ. |
| `dich_vu_mean` | Số thực | % | 0–100 hoặc thiếu | Trung bình của các giá trị lao động dịch vụ. |
| `dich_vu_median` | Số thực | % | 0–100 hoặc thiếu | Trung vị của các giá trị lao động dịch vụ. |
| `cn_che_tao_count` | Số nguyên | Quan sát | ≥ 0 | Số dòng có giá trị chế tạo công nghệ. |
| `cn_che_tao_sum` | Số thực | % | ≥ 0 hoặc thiếu | Tổng số học của các giá trị chế tạo công nghệ. |
| `cn_che_tao_mean` | Số thực | % | 0–100 hoặc thiếu | Trung bình của các giá trị chế tạo công nghệ. |
| `cn_che_tao_median` | Số thực | % | 0–100 hoặc thiếu | Trung vị của các giá trị chế tạo công nghệ. |
| `tang_truong_gdp_count` | Số nguyên | Quan sát | ≥ 0 | Số dòng có giá trị tăng trưởng GDP/người. |
| `tang_truong_gdp_sum` | Số thực | %/năm | Có thể âm hoặc thiếu | Tổng số học của các giá trị tăng trưởng GDP/người. |
| `tang_truong_gdp_mean` | Số thực | %/năm | Có thể âm hoặc thiếu | Trung bình của các giá trị tăng trưởng GDP/người. |
| `tang_truong_gdp_median` | Số thực | %/năm | Có thể âm hoặc thiếu | Trung vị của các giá trị tăng trưởng GDP/người. |

Tệp `ket_qua/tom_tat.json` lưu kết quả tổng hợp của lần chạy. Xem [cấu hình](../cau_hinh.yaml) và [mã phân tích](../src/dich_chuyen_lao_dong/phan_tich.py) để đối chiếu cách tính.

---

## 4. Bảng giải thích mã danh mục

### 4.1. Nhóm lao động dịch vụ

| Mã | Tên nhóm | Tỷ trọng lao động dịch vụ |
| --- | --- | --- |
| `thap` | Thấp | Dưới 40% |
| `trung_binh` | Trung bình | Từ 40% đến 60%, gồm cả hai mốc |
| `cao` | Cao | Trên 60% |

### 4.2. Mã và tên địa lý dùng trong đối chiếu

| Giá trị | Ý nghĩa | Vai trò |
| --- | --- | --- |
| `VNM` | Việt Nam | Nền kinh tế cần đối chiếu |
| `South-eastern Asia` | Đông Nam Á | So sánh với các nền kinh tế khác trong cùng tiểu vùng |
| `Eastern Asia` | Đông Á | Tiểu vùng so sánh thứ hai |
| `AFE`, `WLD` | Đông và Nam Phi, thế giới | Mã tổng hợp của World Bank bị loại khi thiếu tiểu vùng |

### 4.3. Giá trị thiếu

Khi đọc dữ liệu, chương trình bỏ khoảng trắng hai đầu và không phân biệt chữ hoa, chữ thường khi nhận diện các ký hiệu thiếu như `NA`, `N/A`, `NaN`, `None`, `null`, `-` và `--`. Nếu không có quan sát hợp lệ, trung bình để trống. Nếu thiếu giá trị của Việt Nam hoặc thiếu dữ liệu đối chiếu, không tính chênh lệch và thứ hạng.
