# Phân tích mối liên hệ giữa các mức độ dịch chuyển lao động sang khu vực dịch vụ với hàm lượng công nghiệp chế tạo công nghệ và tăng trưởng kinh tế trên toàn cầu, đối chiếu cho Việt Nam (2000–2024)

## Câu hỏi phân tích

Trong giai đoạn 2000–2024 trên toàn cầu, tỷ trọng giá trị gia tăng công nghiệp chế tạo công nghệ trung bình – cao (% tổng ngành chế tạo) và tốc độ tăng trưởng GDP bình quân đầu người (%/năm) thay đổi và chênh lệch ra sao giữa ba nhóm quốc gia theo tỷ trọng lao động dịch vụ (thấp < 40%, trung bình 40–60% và cao > 60%), và Việt Nam đang ở vị trí nào khi đối chiếu với các quốc gia Đông Nam Á và Đông Á?

## Chạy notebook khảo sát trên Windows

Từ thư mục gốc dự án, kiểm tra `python --version` và dùng Python 3.12 để tạo môi trường. Nếu máy đang dùng phiên bản khác, thay `python` bằng đường dẫn đầy đủ tới trình thông dịch Python 3.12.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Đặt các tệp chỉ tiêu World Bank vào `data/raw/` và danh mục quốc gia ISO-3166 vào `data/external/`. Có thể đặt tệp trong thư mục con. Nếu lưu kết quả API World Bank thành nhiều trang JSON, hãy đặt tên tệp riêng cho từng trang để notebook đọc được tất cả.

Mở [notebook khảo sát](notebooks/1.0-khao-sat-ban-dau.ipynb) trong VS Code, chọn kernel Python từ `.venv\Scripts\python.exe` rồi bấm **Run All**.

## Chạy phiên bản Python cơ bản

Notebook dùng `csv`, `json`, vòng lặp và từ điển. Chạy **Run All** để lưu tối đa năm dòng vào `ket_qua/bang/mau_du_lieu_tho_5_dong.csv`.

Chạy `.\.venv\Scripts\python.exe chay.py` để phân tích và vẽ. Nếu thiếu dữ liệu nguồn, chương trình liệt kê các tệp cần có và xuất ảnh giả lập vào `ket_qua/hinh_mau`. Để chạy đầy đủ, lưu một phản hồi cho mỗi URL chỉ tiêu bên dưới (đổi `per_page` thành `7000`) với tên `WB_<mã chỉ tiêu>.json` trong `data/raw`.

Phần gom nhóm, tính trung bình và xếp hạng dùng danh sách và từ điển. DataFrame giữ kiểu đầu vào cho các hàm cũ. Matplotlib xuất ba PNG ở 200 dpi.


## Nguồn dữ liệu

### Nguồn dữ liệu 1: World Bank

**Bảng 1 – Tỷ trọng lao động khu vực dịch vụ (%)**
- Mã chỉ tiêu: `SL.SRV.EMPL.ZS`
- Đường dẫn: https://api.worldbank.org/v2/country/all/indicator/SL.SRV.EMPL.ZS?format=json&date=2000:2024&per_page=500

**Bảng 2 – Tỷ trọng công nghiệp chế tạo công nghệ trung bình và cao (%)**
- Mã chỉ tiêu: `NV.MNF.TECH.ZS.UN`
- Đường dẫn: https://api.worldbank.org/v2/country/all/indicator/NV.MNF.TECH.ZS.UN?format=json&date=2000:2024&per_page=500

**Bảng 3 – Tốc độ tăng trưởng GDP bình quân đầu người (%/năm)**
- Mã chỉ tiêu: `NY.GDP.PCAP.KD.ZG`
- Đường dẫn: https://api.worldbank.org/v2/country/all/indicator/NY.GDP.PCAP.KD.ZG?format=json&date=2000:2024&per_page=500

- Giấy phép World Bank – CC BY 4.0.

### Nguồn dữ liệu 2: ISO-3166

**Bảng 4 – Danh mục quốc gia và phân vùng địa lý**
- Tên tệp: `quoc_gia_khu_vuc.csv`
- Nội dung: Mã quốc gia ISO-3, châu lục và tiểu vùng.
- Đường dẫn: https://raw.githubusercontent.com/lukes/ISO-3166-Countries-with-Regional-Codes/master/all/all.csv
- Giấy phép CC BY-SA 4.0.
