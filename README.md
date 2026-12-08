# STLab03 – Unit Testing & Assertions (EduParking)

Kho lưu trữ mã nguồn, bộ kiểm thử tự động, báo cáo kết quả và tài liệu nộp bài cho học phần **Software Testing – STLab03 (Unit Testing & Assertions)** trên ứng dụng quản lý bãi giữ xe **EduParking**.

* **Công cụ sử dụng:** Python 3, `pytest`, `pytest-cov`, `pytest-html`, `pandas`, `openpyxl`, `matplotlib`

## 1. Tổng quan bài toán & 12 Requirements

**EduParking** (`parking_app.py`) là ứng dụng quản lý bãi giữ xe chạy trong bộ nhớ gồm hai thành phần:

* **Hàm thuần (Stateless):** `is_valid_plate`, `parked_hours`, `parking_fee`, `occupancy_rate`.
* **Lớp có trạng thái (`ParkingLot`):** `can_enter`, `check_in`, `check_out` với các thuộc tính state `occupied`, `inside`, `debts`, `blacklist`, `revenue`.

| REQ ID | Acceptance Criterion |
| ----- | ----- |
| **REQ-01** | Biển số đúng dạng `NNL-NNNNN` (2 số, 1 chữ hoa, gạch nối, 5 số), ví dụ `59A-12345`. |
| **REQ-02** | Giờ gửi làm tròn LÊN theo giờ, tối thiểu 1 giờ; đúng 60 phút tính 1 giờ; giờ ra trước giờ vào báo `INVALID_TIME`. |
| **REQ-03** | `MOTORBIKE`: 5.000đ cho 4 giờ đầu, thêm 2.000đ/giờ, tối đa 30.000đ; số giờ `< 1` báo `INVALID_HOURS`. |
| **REQ-04** | `CAR`: 20.000đ cho 2 giờ đầu, thêm 10.000đ/giờ, tối đa 200.000đ; loại xe khác báo `INVALID_VEHICLE` (cả khi check-in). |
| **REQ-05** | Tỉ lệ lấp đầy = `occupied / capacity * 100`; sức chứa `<= 0` báo `INVALID_CAPACITY`. |
| **REQ-06** | Được vào khi: biển số hợp lệ, không trong danh sách đen, nợ DƯỚI 100.000đ; ngược lại check-in báo `NOT_ALLOWED`. |
| **REQ-07** | Check-in thành công: ghi nhận xe vào `inside`, `occupied` tăng 1. |
| **REQ-08** | Bãi đầy báo `LOT_FULL`; dữ liệu không đổi. |
| **REQ-09** | Xe đang ở trong bãi check-in lại báo `ALREADY_INSIDE`; `occupied` và giờ vào không đổi. |
| **REQ-10** | Check-out: trả về phí, `occupied` giảm 1, xóa xe khỏi `inside`, `revenue` CỘNG DỒN. |
| **REQ-11** | Check-out xe không có trong bãi báo `NOT_INSIDE`. |
| **REQ-12** | Mất vé (`lost_ticket=True`): cộng phụ thu 50.000đ vào phí VÀ vào `revenue`. |

## 2. Cấu trúc thư mục

```text
.
├── README.md
├── MSSV_HoTenSinhVien_STLab03.ipynb   # Notebook đã chạy từ đầu đến cuối, còn đầy đủ output
├── MSSV_HoTenSinhVien_STLab03.pdf     # Báo cáo STLab03 (E01–E12, Phần 1–4)
└── stlab03/
    ├── parking_app.py                 # Ứng dụng EduParking (phiên bản v2 sau khi sửa 4 lỗi)
    ├── parking_app_v1.py              # Bản gốc v1 (chứa lỗi), giữ lại làm bằng chứng
    ├── test_functions.py              # Unit test hàm thuần REQ-01 → REQ-05 (39 test cases)
    ├── test_parking_lot.py            # Unit test lớp ParkingLot REQ-06 → REQ-12 (23 test cases)
    ├── test_isolation.py              # Minh họa mất test isolation khi dùng chung state (cố ý FAIL)
    ├── passed_test.py                 # Minh họa một test PASS theo mô hình AAA
    ├── failed_test.py                 # Minh họa một test FAIL để thực hành đọc log lỗi
    ├── demo_coverage.py               # Minh họa 100% coverage nhưng không có assertion
    ├── test_report.py                 # Script tự động chạy pytest và xuất Test Report
    ├── reports/
    │   ├── v1/                        # Test Report lần 1 trên parking_app.py v1 (56 PASS / 6 FAIL)
    │   └── v2/                        # Test Report lần 2 trên parking_app.py v2 (62 PASS / 0 FAIL)
    └── STLab03_reports.zip            # Gói nén toàn bộ thư mục reports/
```

## 3. Kỹ thuật thiết kế Unit Test

* **Mô hình AAA (Arrange – Act – Assert):** Mỗi hàm test tách bạch rõ 3 bước chuẩn bị dữ liệu, gọi hành động duy nhất và kiểm chứng kết quả/state.
* **Đầy đủ 4 loại Assertion:**
  * Boolean: `assert result is True` / `is False` (`REQ-01`, `REQ-06`).
  * Equality: `assert fee == 9_000`, `assert self.lot.occupied == 1`.
  * Float approximate: `assert rate == pytest.approx(33.3333, rel=1e-4)` (`REQ-05`).
  * Exception + thông điệp: `with pytest.raises(ValueError, match="INVALID_TIME"):`.
* **Test Isolation:** Mọi lớp kiểm thử `ParkingLot` trong `test_parking_lot.py` đều khởi tạo `self.lot` mới trong `setup_method` và dọn dẹp trong `teardown_method` (chạy độc lập 23 lần cho 23 test cases).
* **Parametrize:** Sử dụng `@pytest.mark.parametrize` trên 11 hàm test để kiểm thử các giá trị biên (Boundary Value Analysis) và lớp tương đương (Equivalence Partitioning), tổng cộng **62 test cases thực thi** (`REQ-01`–`REQ-12`, không có `UNMAPPED`).
* **Kiểm tra State sau thao tác bị từ chối:** Xác nhận `occupied`, `inside`, `revenue` không bị thay đổi khi xảy ra lỗi (`NOT_ALLOWED`, `LOT_FULL`, `ALREADY_INSIDE`, `NOT_INSIDE`, `INVALID_TIME`).

## 4. Hướng dẫn cài đặt & chạy từ môi trường sạch

Yêu cầu: **Python 3.9+**

```bash
# 1. Di chuyển vào thư mục làm việc
cd stlab03

# 2. Cài đặt các thư viện cần thiết
pip install pytest pytest-cov pytest-html openpyxl matplotlib pandas

# 3. Chạy toàn bộ bộ Unit Test (62 test cases trên bản v2)
pytest -v test_functions.py test_parking_lot.py

# 4. Chạy kèm đo Line & Branch Coverage trên parking_app.py
pytest --cov=parking_app --cov-branch --cov-report=term-missing test_functions.py test_parking_lot.py
```

### Chạy các tệp minh họa khái niệm kiểm thử

```bash
# Minh họa test PASS / FAIL cơ bản
pytest -v passed_test.py failed_test.py

# Minh họa mất Test Isolation (test thứ 2 FAIL do dùng chung đối tượng lot)
pytest -q --tb=line test_isolation.py

# Minh họa Coverage 100% cho parking_fee nhưng không có assertion
pytest demo_coverage.py --cov=parking_app --cov-branch --cov-report=term-missing -v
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

## 5. Kết quả kiểm thử, Defect & Regression

### So sánh phiên bản v1 và v2 (Regression Testing)

| Phiên bản | Executed | PASS | FAIL | BLOCKED | Pass Rate | REQ Covered | Line Cov | Branch Cov |
| ----- | ----- | ----- | ----- | ----- | ----- | ----- | ----- | ----- |
| **EduParking v1 (gốc)** | 62 | 56 | 6 | 0 | 90.3% | 12/12 | 100.0% | 100.0% |
| **EduParking v2 (đã sửa)** | 62 | 62 | 0 | 0 | 100.0% | 12/12 | 100.0% | 100.0% |

### Danh sách 4 lỗi (Defects) phát hiện trên v1

| Defect ID | REQ | Hàm | Severity | Nguyên nhân gốc (Root Cause) | Bản sửa (v2) |
| ----- | ----- | ----- | ----- | ----- | ----- |
| **DEF-01** | REQ-02 | `parked_hours` | High | Dùng `minutes // 60 + 1` nên đúng 60 phút bị tính thành 2 giờ | Đổi thành `max(1, (minutes + 59) // 60)` |
| **DEF-02** | REQ-06 | `can_enter` | High | Dùng `<= DEBT_LIMIT` nên xe nợ đúng 100.000đ vẫn được vào | Đổi thành `< DEBT_LIMIT` |
| **DEF-03** | REQ-09 | `check_in` | Critical | Tăng `self.occupied += 1` trước khi kiểm tra `plate in self.inside` | Kiểm tra `ALREADY_INSIDE` trước, tăng `occupied` sau |
| **DEF-04** | REQ-12 | `check_out` | Critical | Cộng `self.revenue += fee` trước khi cộng phụ thu `LOST_TICKET` | Cộng `fee += LOST_TICKET` trước khi cộng vào `self.revenue` |

## 6. Đánh giá chất lượng bộ test (Mutation Testing)

Thực hiện cấy **7 đột biến (`M1`–`M7`)** vào `parking_app.py` v2 trong môi trường tạm (`TemporaryDirectory`) và chạy lại toàn bộ 62 test cases:

| Mutant | Mô tả đột biến | Code gốc (v2) | Code đột biến | Trạng thái |
| ----- | ----- | ----- | ----- | ----- |
| **M1** | Bỏ làm tròn lên giờ gửi | `max(1, (minutes + 59) // 60)` | `max(1, minutes // 60)` | **KILLED** |
| **M2** | Sức chứa bằng 0 không báo lỗi | `if capacity <= 0:` | `if capacity < 0:` | **KILLED** |
| **M3** | Nợ bằng mức trần vẫn cho vào | `self.debts.get(plate, 0) < DEBT_LIMIT` | `self.debts.get(plate, 0) <= DEBT_LIMIT` | **KILLED** |
| **M4** | Cho xe vào dư 1 chỗ khi bãi đầy | `if self.occupied >= self.capacity:` | `if self.occupied > self.capacity:` | **KILLED** |
| **M5** | Check-in tăng dư 1 chỗ | `self.occupied += 1` | `self.occupied += 2` | **KILLED** |
| **M6** | Check-out không giảm `occupied` | `self.occupied -= 1` | `self.occupied -= 0` | **KILLED** |
| **M7** | Bỏ mức trần phí gửi | `return min(fee, cap)` | `return fee` | **KILLED** |

**Mutation Score:** `7/7 (100%) KILLED`.

## 7. Tài liệu & Bằng chứng báo cáo

* **Báo cáo PDF đầy đủ (`E01`–`E12`, Phần 1–4):** `MSSV_HoTenSinhVien_STLab03.pdf`
* **Notebook đã thực thi:** `MSSV_HoTenSinhVien_STLab03.ipynb`
* **Dashboard trực quan:** `stlab03/reports/v1/dashboard.html` và `stlab03/reports/v2/dashboard.html`
* **Báo cáo Excel & dữ liệu thô:** `stlab03/reports/v1/test_report.xlsx`, `stlab03/reports/v2/test_report.xlsx` (kèm `junit.xml`, `coverage.json`, `test_execution.csv`, `chart.png`).