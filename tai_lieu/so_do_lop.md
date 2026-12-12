# Sơ đồ lớp của gói `dich_chuyen_lao_dong`

[Mở hình tổng quan để đưa vào báo cáo](so_do_lop.png).

```mermaid
classDiagram
    direction TB
    class BoVeBieuDo {
        +list theo_nhom
        +list doi_chieu
        +str nguon
        +__init__(df, nguon)
        +ve_bieu_do(thu_muc) list~Path~
        -_ve_theo_nhom(cot, tieu_de, don_vi) Figure
        -_ve_doi_chieu() Figure
    }
    class BoPhanTichToanCau {
        +DataFrame du_lieu
        +CauHinhPhanTich cau_hinh
        +__init__(du_lieu, cau_hinh)
        +__len__() int
        +__repr__() str
        +__getitem__(ten_cot) Series
        +cac_cot_so
        +kiem_tra_hop_le(df, cot_bat_buoc)$
        +thong_ke_mo_ta() dict
        +tong_hop_theo_nhom(theo) DataFrame
        +doi_chieu_viet_nam() DataFrame
        +tra_loi_cau_hoi_chinh() dict
        -_chuan_bi_du_lieu_lao_dong() DataFrame
        -_phan_tich_lao_dong() dict
        -_doi_chieu_viet_nam(du_lieu) DataFrame$
    }
    class CauHinhPhanTich {
        +cot_nhom_chinh
        +cot_chi_so_chinh
        +int so_chu_so_lam_tron
        +tu_tep_yaml(duong_dan) CauHinhPhanTich
    }
    BoVeBieuDo ..> BoPhanTichToanCau : dùng khi khởi tạo
    BoPhanTichToanCau --> "1" CauHinhPhanTich : lưu ở self.cau_hinh
    CauHinhPhanTich ..> LoiDuAnError : phát sinh khi cấu hình sai
    BoPhanTichToanCau ..> LoiDuAnError : dữ liệu không hợp lệ
    BoPhanTichToanCau ..> DuLieuRongError : bảng rỗng
    BoPhanTichToanCau ..> ThieuCotError : thiếu cột
    BoPhanTichToanCau ..> CotToanGiaTriThieuError : cột toàn giá trị thiếu
    Exception <|-- LoiDuAnError
    LoiDuAnError <|-- DuLieuRongError
    LoiDuAnError <|-- ThieuCotError
    LoiDuAnError <|-- CotToanGiaTriThieuError
```

`BoVeBieuDo` tạo bộ phân tích trong hàm khởi tạo và giữ hai danh sách bản ghi để vẽ. `BoPhanTichToanCau` giữ một đối tượng cấu hình, do người gọi truyền vào hoặc do phương thức lớp `CauHinhPhanTich.tu_tep_yaml()` tạo. `cac_cot_so` là thuộc tính tính toán bằng `@property`. Mũi tên tam giác trỏ về lớp cha. `Exception` là lớp có sẵn của Python.

| Hàm cấp mô-đun | Phương thức thực hiện |
|---|---|
| `tong_hop(df, theo)` | `BoPhanTichToanCau.tong_hop_theo_nhom(theo)` |
| `tra_loi_cau_hoi(df)` | `BoPhanTichToanCau.tra_loi_cau_hoi_chinh()` |
| `ve_bieu_do(df, thu_muc, nguon)` | `BoVeBieuDo.ve_bieu_do(thu_muc)` |

Định nghĩa lớp và các lời gọi nằm trong [phan_tich.py](../src/dich_chuyen_lao_dong/phan_tich.py) và [bieu_do.py](../src/dich_chuyen_lao_dong/bieu_do.py).
