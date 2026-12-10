# NHẬT KÝ MINH CHỨNG PHỐI HỢP AI AGENT & KIỂM TOÁN DỮ LIỆU (BT2 AUDIT LOG)

- **Học phần:** DA301 – Kỹ năng phân tích dữ liệu cùng AI Agent (Session 10 – M2 – BT2)
- **Doanh nghiệp nghiên cứu:** Chuỗi Bán lẻ WinCommerce (WinMart / WinMart+)
- **Vai trò đóng vai:** Chuyên viên Phân tích Dự báo (Forecasting Analyst)
- **Nguồn dữ liệu đầu vào:** `DATA_DICTIONARY.md`, `wincommerce_seasonal_sales_series.csv`
- **Môi trường thực thi kiểm chứng:** Python 3.12.10 (`pandas 3.1.1`, `numpy 2.5.5`, `matplotlib 3.11.2`) trong Sandbox — 100% số liệu tính trực tiếp bằng code, không ước lượng thủ công.

---

## 1. Nhật ký 3 Prompt đã sử dụng

### Prompt 1 — Kiểm định cấu trúc dữ liệu & Đối soát Control Totals (Bước 1)
> Đóng vai Chuyên viên Phân tích Dự báo (Forecasting Analyst) tại WinCommerce.
> Thực thi 100% bằng code Python trong Sandbox (cấm tự ước lượng số liệu) và lưu script tại `outputs/bt2_step1_audit.py`:
> 1. Đọc tệp `DATA_DICTIONARY.md` và `wincommerce_seasonal_sales_series.csv`.
> 2. In báo cáo kiểm định cấu trúc đầy đủ: số dòng (416), số cột (11), danh sách toàn bộ tên cột và kiểu dữ liệu (dtype), tỷ lệ khuyết thiếu (Null/NaN), số bản ghi trùng lặp, giá trị âm/bất thường (Outliers theo IQR).
> 3. Kiểm tra cấu trúc khóa thời gian: xác nhận chính xác mỗi tuần (`week_id` / `week_seq` từ 1 đến 52) gồm những nhóm/ngành hàng nào tạo thành 8 dòng/tuần.
> 4. Đối chiếu bắt buộc với Chỉ số đối soát chuẩn (Control Totals) và in kết quả PASS/FAIL:
>    - Tổng sản lượng toàn chuỗi `SUM(actual_sales_volume)` == 1,524,294 đơn vị.
>    - Trung bình tuần lễ/Tết (`is_holiday_week == 1`) == 3,781.8 đơn vị/dòng.
>    - Trung bình tuần thường (`is_holiday_week == 0`) == 3,645.9 đơn vị/dòng.
> 5. Xuất bảng tổng hợp đối soát ra `outputs/bt2_control_totals.csv`.

### Prompt 2 — Tổng hợp chuỗi tuần & So sánh 4 mô hình dự báo 1 bước (Bước 2)
> Từ tệp `wincommerce_seasonal_sales_series.csv`, hãy viết và thực thi code Python trong Sandbox (`outputs/bt2_step2_forecast_comparison.py`) để thực hiện trọn vẹn Nhiệm vụ 2:
> 1. Tổng hợp chuỗi thời gian theo đúng thứ tự tuần (`week_seq` từ 1 đến 52):
>    - Tính chuỗi tổng sản lượng toàn chuỗi theo từng tuần (`weekly_total_volume`) và kiểm tra đối soát: `SUM(weekly_total_volume)` phải khớp tuyệt đối 1,524,294 đơn vị.
> 2. Triển khai đồng thời 4 mô hình dự báo (dự báo 1 bước - 1-step-ahead forecast cho tuần t dựa hoàn toàn vào dữ liệu đến tuần t-1, không rò rỉ dữ liệu tương lai):
>    - **Naive Baseline:** F(t) = Y(t-1)
>    - **WMA(3):** F(t) = 0.5 * Y(t-1) + 0.3 * Y(t-2) + 0.2 * Y(t-3)
>    - **SES (alpha = 0.3):** F(1) = Y(1); F(t) = 0.3 * Y(t-1) + 0.7 * F(t-1)
>    - **SES (alpha = 0.6):** F(1) = Y(1); F(t) = 0.6 * Y(t-1) + 0.4 * F(t-1)
> 3. Đánh giá hiệu năng công bằng trên cùng cửa sổ kiểm thử từ tuần `week_seq >= 4` đến tuần 52 (49 tuần):
>    - Tính chính xác **MAE**, **RMSE**, **MAPE (%)** cho cả 4 mô hình.
>    - Tính mức độ cải thiện (%) về MAE, RMSE, MAPE của WMA(3), SES(0.3), SES(0.6) so với Naive Baseline và gắn cờ rõ mô hình nào **Vượt chuẩn Naive (Beat Naive)**.
> 4. Chạy kiểm tra bổ sung cùng 4 mô hình trên theo từng nhóm `category_name` (đã tổng hợp đúng theo tuần cho từng ngành hàng) để xác định ngành hàng nào biến động mạnh hoặc nhạy với tham số alpha cao hơn.
> 5. Xuất các sản phẩm kỹ thuật:
>    - Bảng so sánh hiệu năng toàn chuỗi: `outputs/bt2_model_benchmark.csv`
>    - Bảng dự báo chi tiết 52 tuần: `outputs/bt2_weekly_forecasts.csv`
>    - Bảng so sánh theo ngành hàng: `outputs/bt2_category_benchmark.csv`
>    - Biểu đồ so sánh đường thực tế vs 4 đường dự báo và biểu đồ cột MAE/MAPE: `outputs/bt2_forecast_comparison.png` (nền trắng, độ tương phản cao, ghi nhãn rõ ràng).

### Prompt 3 — Xuất báo cáo quản trị chuẩn 500–650 từ & Audit Log (Bước 3)
> Sử dụng 100% số liệu đã kiểm chứng từ Python Sandbox ở Bước 1 và Bước 2 để tạo 2 tệp bàn giao:
> 1. Tệp báo cáo chính: `outputs/DA301_S10_BTVN_M2_BT2_Report.md` (đúng 3 phần, tư duy quản trị kinh doanh số, ràng buộc dung lượng bắt buộc 500–650 từ được đếm và tinh chỉnh bằng Python).
> 2. Tệp minh chứng phối hợp AI Agent: `outputs/DA301_S10_BTVN_M2_BT2_Audit_Log.md` (ghi đầy đủ 3 Prompt đã sử dụng, kết quả bảng đối soát Control Totals PASS 100% và bảng tổng hợp theo ngành hàng).

---

## 2. Kết quả đối soát Control Totals (PASS 100%)

Nguồn xác thực: `outputs/bt2_step1_audit.py` → `outputs/bt2_control_totals.csv`.

| Mã kiểm định | Chỉ tiêu đối soát | Công thức / Điều kiện lọc | Giá trị chuẩn | Giá trị thực tế (chính xác) | Giá trị làm tròn | Chênh lệch | Đơn vị | Trạng thái |
| :---: | :--- | :--- | --: | --: | --: | --: | :--- | :---: |
| `CT_01` | Row count (Số dòng dữ liệu) | `COUNT(*)` | 416 | 416 | 416 | 0 | dòng | **PASS** |
| `CT_02` | Column count (Số cột dữ liệu) | `COUNT(columns)` | 11 | 11 | 11 | 0 | cột | **PASS** |
| `CT_03` | Unique weeks (Số tuần chuẩn 1..52) | `COUNT(DISTINCT week_seq)` | 52 | 52 | 52 | 0 | tuần | **PASS** |
| `CT_04` | Tổng sản lượng toàn chuỗi | `SUM(actual_sales_volume)` | 1,524,294 | 1,524,294 | 1,524,294 | 0 | đơn vị | **PASS** |
| `CT_05` | Trung bình tuần lễ/Tết | `MEAN(actual_sales_volume) WHERE is_holiday_week == 1` | 3,781.8 | 3,781.785714 | 3,781.8 | 0.0 | đơn vị/dòng | **PASS** |
| `CT_06` | Trung bình tuần thường | `MEAN(actual_sales_volume) WHERE is_holiday_week == 0` | 3,645.9 | 3,645.872222 | 3,645.9 | 0.0 | đơn vị/dòng | **PASS** |

**Ghi nhận bổ sung từ kiểm định chất lượng dữ liệu:**
- **Khuyết thiếu (Null/NaN):** `0 / 4,576` ô (`0.0000%`).
- **Trùng lặp:** `0` dòng trùng hoàn toàn; `0` dòng trùng khóa chính `['week_id', 'category_name', 'store_cluster']`.
- **Giá trị âm:** `0` trên cả 7 cột số.
- **Cấu trúc Panel cân bằng:** Đúng `52` tuần liên tục (`W2024_01` → `W2024_52`, từ `2023-10-01` đến `2024-09-22`, bước nhảy 7 ngày) × `4` ngành hàng × `2` cụm cửa hàng (`Urban_High_Density`, `Suburban_Residential`) = `8` dòng/tuần = `416` dòng (**PASS**).
- **Outliers theo 1.5×IQR (`actual_sales_volume`):** `4` điểm vượt ngưỡng trên (`7,092–7,138`) thuộc `Thuc pham tuoi song` × `Urban_High_Density` tại 4 tuần cận Tết `W2024_15`–`W2024_18` (`seasonal_index = 1.35`) — xác nhận là cao điểm mùa vụ thật.
- **Cảnh báo chất lượng nghiệp vụ:** Phát hiện `24` dòng có `promotion_active == 0` nhưng `promotional_discount_pct > 0` (`10.1%–19.8%`), cần chuẩn hóa trên hệ thống POS.

---

## 3. Bảng tổng hợp hiệu năng toàn chuỗi (Cửa sổ `W04–W52`, N = 49 tuần)

Nguồn xác thực: `outputs/bt2_step2_forecast_comparison.py` → `outputs/bt2_model_benchmark.csv` (đối soát `SUM(weekly_total_volume) = 1,524,294` → **PASS**).

| Mô hình | MAE | RMSE | MAPE (%) | Bias | Cải thiện MAE vs Naive (%) | Cải thiện RMSE vs Naive (%) | Cải thiện MAPE vs Naive (%) | Trạng thái Beat Naive | Xếp hạng |
| :--- | --: | --: | --: | --: | --: | --: | --: | :--- | :-: |
| **Naive** | **974.37** | **2,264.99** | **3.1899** | -7.39 | 0.00% | 0.00% | 0.00% | BASELINE | #1 |
| **SES(0.6)** | 1,294.25 | 2,522.80 | 4.2270 | -10.35 | -32.83% | -11.38% | -32.52% | FAIL - BELOW NAIVE | #2 |
| **WMA(3)** | 1,401.46 | 2,672.74 | 4.5771 | -10.03 | -43.83% | -18.00% | -43.49% | FAIL - BELOW NAIVE | #3 |
| **SES(0.3)** | 1,792.40 | 2,909.77 | 5.8007 | -22.31 | -83.95% | -28.47% | -81.85% | FAIL - BELOW NAIVE | #4 |

---

## 4. Bảng tổng hợp theo ngành hàng (`category_name`, đối soát tổng = 1,524,294 → PASS)

Nguồn xác thực: `outputs/bt2_category_benchmark.csv`.

### 4.1. Tóm tắt độ biến động (`CV%`) & độ nhạy tham số `alpha` cao (`SES 0.6` vs `SES 0.3`)

| Ngành hàng (`category_name`) | TB tuần (đơn vị) | Std tuần (đơn vị) | CV (%) | Tỷ lệ Đỉnh/Đáy | Mô hình tốt nhất | MAE tốt nhất | MAPE tốt nhất (%) | Giảm MAE `SES(0.6)` vs `SES(0.3)` | Giảm MAPE `SES(0.6)` vs `SES(0.3)` | Mô hình vượt Naive |
| :--- | --: | --: | --: | --: | :---: | --: | --: | --: | --: | :---: |
| **Thuc pham che bien** | 8,157.13 | 910.76 | **11.17%** | **1.608×** | Naive | 334.96 | 4.0074 | **+23.53%** | **+22.51%** | Không có |
| **Hoa my pham & Cham soc nha** | 4,848.50 | 520.07 | 10.73% | 1.505× | Naive | 243.20 | 4.8272 | +19.45% | +18.49% | Không có |
| **Do uong & Banh keo** | 6,504.67 | 694.26 | 10.67% | 1.552× | Naive | 316.29 | 4.7162 | +19.38% | +18.54% | Không có |
| **Thuc pham tuoi song** | **9,803.04** | **1,034.36** | 10.55% | 1.520× | Naive | 426.69 | 4.2397 | **+20.88%** | **+19.90%** | Không có |

### 4.2. Chi tiết hiệu năng 4 mô hình trên từng ngành hàng (Cửa sổ `W04–W52`, N = 49 tuần)

| Ngành hàng (`category_name`) | Mô hình | MAE | RMSE | MAPE (%) | Cải thiện MAE vs Naive (%) | Cải thiện RMSE vs Naive (%) | Cải thiện MAPE vs Naive (%) | Trạng thái Beat Naive |
| :--- | :--- | --: | --: | --: | --: | --: | --: | :--- |
| Do uong & Banh keo | Naive | 316.29 | 584.74 | 4.7162 | 0.00% | 0.00% | 0.00% | BASELINE |
| Do uong & Banh keo | WMA(3) | 363.48 | 619.66 | 5.4177 | -14.92% | -5.97% | -14.88% | FAIL - BELOW NAIVE |
| Do uong & Banh keo | SES(0.3) | 436.33 | 660.13 | 6.4423 | -37.95% | -12.89% | -36.60% | FAIL - BELOW NAIVE |
| Do uong & Banh keo | SES(0.6) | 351.77 | 598.34 | 5.2478 | -11.22% | -2.33% | -11.27% | FAIL - BELOW NAIVE |
| Hoa my pham & Cham soc nha | Naive | 243.20 | 387.61 | 4.8272 | 0.00% | 0.00% | 0.00% | BASELINE |
| Hoa my pham & Cham soc nha | WMA(3) | 264.87 | 434.33 | 5.2507 | -8.91% | -12.05% | -8.77% | FAIL - BELOW NAIVE |
| Hoa my pham & Cham soc nha | SES(0.3) | 319.86 | 479.91 | 6.2666 | -31.52% | -23.81% | -29.82% | FAIL - BELOW NAIVE |
| Hoa my pham & Cham soc nha | SES(0.6) | 257.65 | 417.17 | 5.1081 | -5.94% | -7.62% | -5.82% | FAIL - BELOW NAIVE |
| Thuc pham che bien | Naive | 334.96 | 643.84 | 4.0074 | 0.00% | 0.00% | 0.00% | BASELINE |
| Thuc pham che bien | WMA(3) | 456.80 | 778.58 | 5.4294 | -36.37% | -20.93% | -35.48% | FAIL - BELOW NAIVE |
| Thuc pham che bien | SES(0.3) | 554.39 | 852.31 | 6.5101 | -65.51% | -32.38% | -62.45% | FAIL - BELOW NAIVE |
| Thuc pham che bien | SES(0.6) | 423.92 | 730.81 | 5.0444 | -26.56% | -13.51% | -25.88% | FAIL - BELOW NAIVE |
| Thuc pham tuoi song | Naive | 426.69 | 798.27 | 4.2397 | 0.00% | 0.00% | 0.00% | BASELINE |
| Thuc pham tuoi song | WMA(3) | 543.50 | 928.79 | 5.3527 | -27.38% | -16.35% | -26.25% | FAIL - BELOW NAIVE |
| Thuc pham tuoi song | SES(0.3) | 632.33 | 987.94 | 6.1668 | -48.19% | -23.76% | -45.45% | FAIL - BELOW NAIVE |
| Thuc pham tuoi song | SES(0.6) | 500.31 | 875.44 | 4.9397 | -17.25% | -9.67% | -16.51% | FAIL - BELOW NAIVE |

---

## 5. Danh mục Sản phẩm Bàn giao & Kiểm định Ràng buộc Số từ

| STT | Tệp bàn giao (`outputs/`) | Vai trò | Trạng thái kiểm định |
| :-: | :--- | :--- | :--- |
| 1 | `outputs/bt2_step1_audit.py` | Script kiểm định cấu trúc & Control Totals | Exit code 0 (PASS) |
| 2 | `outputs/bt2_control_totals.csv` | Bảng tổng hợp đối soát chuẩn (6/6 chỉ tiêu) | PASS 100% |
| 3 | `outputs/bt2_step2_forecast_comparison.py` | Script tổng hợp tuần & chạy 4 mô hình dự báo | Exit code 0 (PASS) |
| 4 | `outputs/bt2_model_benchmark.csv` | Bảng so sánh hiệu năng 4 mô hình toàn chuỗi | Verified (49 tuần `W04–W52`) |
| 5 | `outputs/bt2_weekly_forecasts.csv` | Bảng dự báo chi tiết 52 tuần | Verified (`SUM = 1,524,294`) |
| 6 | `outputs/bt2_category_benchmark.csv` | Bảng so sánh 4 mô hình theo 4 ngành hàng | Verified (`SUM = 1,524,294`) |
| 7 | `outputs/bt2_forecast_comparison.png` | Biểu đồ thực tế vs 4 mô hình & cột MAE/MAPE | High-contrast PNG verified |
| 8 | `outputs/DA301_S10_BTVN_M2_BT2_Report.md` | Báo cáo phân tích quản trị 3 phần | **PASS (600 từ raw / 557 từ chuẩn ∈ [500, 650])** |
| 9 | `outputs/DA301_S10_BTVN_M2_BT2_Audit_Log.md` | Nhật ký 3 Prompt & minh chứng kiểm toán | Complete |
