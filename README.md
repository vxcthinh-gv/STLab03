# STLab03 – Unit Testing & Assertions (EduParking)

Bài tập thực hành môn **Software Testing**: thiết kế dữ liệu kiểm thử, tự động hóa Unit Test bằng `pytest`, xuất Test Report (Excel, HTML, CSV, XML, biểu đồ), phân tích Defect, chạy Regression và đánh giá chất lượng bộ test bằng Coverage & Mutation Testing trên ứng dụng **EduParking**.

## 1. Thông tin sinh viên
- **Họ và tên:** Võ Xuân Cường Thịnh
- **MSSV:** `<Điền MSSV>`
- **Lớp:** `<Điền Lớp>`
- **Học phần:** Software Testing (STLab03)

---

## 2. Cấu trúc thư mục

```text
.
├── README.md
├── MSSV_HoTenSinhVien_STLab03.ipynb   # Notebook đã chạy, còn đầy đủ output
├── MSSV_HoTenSinhVien_STLab03.pdf     # Báo cáo STLab03 (E01–E12, Phần 1–4)
└── stlab03/
    ├── parking_app.py                 # Ứng dụng EduParking (phiên bản v2 sau khi sửa lỗi)
    ├── parking_app_v1.py              # Bản gốc v1 (chứa lỗi), lưu làm bằng chứng
    ├── test_functions.py              # Unit test hàm thuần REQ-01 → REQ-05 (39 test)
    ├── test_parking_lot.py            # Unit test lớp ParkingLot REQ-06 → REQ-12 (23 test)
    ├── test_isolation.py              # Minh họa mất test isolation (cố ý FAIL)
    ├── passed_test.py                 # Minh họa một test PASS theo AAA
    ├── failed_test.py                 # Minh họa một test FAIL để đọc log lỗi
    ├── demo_coverage.py               # Minh họa 100% coverage nhưng không có assertion
    ├── test_report.py                 # Script chạy pytest và xuất Test Report
    ├── reports/
    │   ├── v1/                        # Test Report chạy trên parking_app.py v1
    │   └── v2/                        # Test Report chạy trên parking_app.py v2 (regression)
    └── STLab03_reports.zip            # Gói nén toàn bộ thư mục reports
```

---

## 3. Cài đặt & chạy từ môi trường sạch

Yêu cầu: Python 3.9+

```bash
# 1. Di chuyển vào thư mục mã nguồn
cd stlab03

# 2. Cài đặt các thư viện cần thiết
pip install pytest pytest-cov pytest-html openpyxl matplotlib pandas

# 3. Chạy toàn bộ bộ Unit Test (62 test cases)
pytest -v test_functions.py test_parking_lot.py

# 4. Chạy kèm đo Line & Branch Coverage
pytest --cov=parking_app --cov-branch --cov-report=term-missing test_functions.py test_parking_lot.py
```

### Xuất lại Test Report (Excel, HTML, CSV, XML, PNG)

```bash
python -c '
from test_report import build_report
REQUIREMENTS = {
    "REQ-01": "Biển số đúng dạng NNL-NNNNN (2 số, 1 chữ hoa, gạch nối, 5 số), ví dụ 59A-12345",
    "REQ-02": "Giờ gửi làm tròn LÊN theo giờ, tối thiểu 1 giờ; đúng 60 phút tính 1 giờ; giờ ra trước giờ vào báo INVALID_TIME",
    "REQ-03": "MOTORBIKE: 5.000đ cho 4 giờ đầu, thêm 2.000đ/giờ, tối đa 30.000đ; số giờ < 1 báo INVALID_HOURS",
    "REQ-04": "CAR: 20.000đ cho 2 giờ đầu, thêm 10.000đ/giờ, tối đa 200.000đ; loại xe khác báo INVALID_VEHICLE (cả khi check-in)",
    "REQ-05": "Tỉ lệ lấp đầy = số xe / sức chứa × 100; sức chứa <= 0 báo INVALID_CAPACITY",
    "REQ-06": "Được vào khi: biển số hợp lệ, không trong danh sách đen, nợ DƯỚI 100.000đ; ngược lại check-in báo NOT_ALLOWED",
    "REQ-07": "Check-in thành công: ghi nhận xe, số xe trong bãi tăng 1",
    "REQ-08": "Bãi đầy báo LOT_FULL; dữ liệu không đổi",
    "REQ-09": "Xe đang ở trong bãi check-in lại báo ALREADY_INSIDE; số xe không đổi",
    "REQ-10": "Check-out: trả về phí, số xe giảm 1, xóa xe khỏi bãi, doanh thu CỘNG DỒN",
    "REQ-11": "Check-out xe không có trong bãi báo NOT_INSIDE",
    "REQ-12": "Mất vé: cộng phụ thu 50.000đ vào phí VÀ vào doanh thu",
}
build_report("EduParking v2", "parking_app", ["test_functions.py", "test_parking_lot.py"], REQUIREMENTS, "reports/v2")
'
```

---

## 4. Tóm tắt kết quả kiểm thử

### So sánh phiên bản v1 và v2 (Regression)

| Phiên bản | Executed | PASS | FAIL | BLOCKED | Pass Rate | REQ Covered |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **EduParking v1** | 62 | 56 | 6 | 0 | 90.3% | 12/12 |
| **EduParking v2** | 62 | 62 | 0 | 0 | 100.0% | 12/12 |

### Danh sách 4 lỗi (Defects) phát hiện trên v1

| Defect ID | REQ | Hàm | Nguyên nhân gốc (Root Cause) | Bản sửa (v2) |
| :--- | :---: | :--- | :--- | :--- |
| **DEF-01** | REQ-02 | `parked_hours` | Dùng `minutes // 60 + 1` nên đúng 60 phút bị tính thành 2 giờ | Đổi thành `max(1, (minutes + 59) // 60)` |
| **DEF-02** | REQ-06 | `can_enter` | Dùng `<= DEBT_LIMIT` nên xe nợ đúng 100.000đ vẫn được vào | Đổi thành `< DEBT_LIMIT` |
| **DEF-03** | REQ-09 | `check_in` | Tăng `self.occupied += 1` trước khi kiểm tra `plate in self.inside` | Kiểm tra `ALREADY_INSIDE` trước, tăng `occupied` sau |
| **DEF-04** | REQ-12 | `check_out` | Cộng `self.revenue += fee` trước khi cộng phụ thu `LOST_TICKET` | Cộng `fee += LOST_TICKET` trước khi cộng vào `self.revenue` |

### Đánh giá chất lượng bộ test
- **Coverage:** Line coverage và Branch coverage trên `parking_app.py` đều đạt ngưỡng yêu cầu ($\ge 95\%$ line, $\ge 90\%$ branch).
- **Mutation Testing:** 7 mutants (`M1`–`M7`) trên `parking_app.py` v2 đều bị phát hiện (**7/7 KILLED – 100%**).

---

## 5. Tài liệu báo cáo
Xem chi tiết các bằng chứng `E01`–`E12`, bảng Test Data, Defect Report, Problem Solving (Phần 3) và Interview & Code Review (Phần 4) tại:
- `MSSV_HoTenSinhVien_STLab03.pdf`
- `stlab03/reports/v1/dashboard.html` và `stlab03/reports/v2/dashboard.html`