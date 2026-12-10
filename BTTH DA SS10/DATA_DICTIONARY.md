# TỪ ĐIỂN DỮ LIỆU & ĐẶC TẢ DỰ BÁO CHUỖI THỜI GIAN (DATA DICTIONARY)
## Học phần: DA301 - Kỹ năng phân tích dữ liệu cùng AI Agent
### Session 10: Tư duy xây dựng Predictive & Decision Support Agent
### Doanh nghiệp nghiên cứu: Chuỗi Bán lẻ WinCommerce (WinMart / WinMart+)

---

### 1. Danh mục các tệp dữ liệu trong thư mục datasets/
| Tên tệp dữ liệu | Số bản ghi | Định dạng | Mục đích sử dụng |
| :--- | :---: | :---: | :--- |
| **`wincommerce_pos_daily_demand.csv`** | 365 dòng | CSV (UTF-8) | Chuỗi thời gian nhu cầu tiêu thụ theo ngày xuyên suốt năm 2024 (có 5 ngày khuyết dữ liệu cần nội suy, cột `inventory_units`, `unit_price_vnd`, `promotion_active`, `is_weekend`, và giai đoạn cao điểm giáp Tết `is_tet_peak`). |
| **`wincommerce_seasonal_sales_series.csv`** | 416 dòng | CSV (UTF-8) | Chuỗi doanh số 52 tuần × 4 ngành hàng × 2 cụm cửa hàng, gồm `week_id`, `actual_sales_volume`, `price_index`, `is_holiday_week`, `promotional_discount_pct` và `seasonal_index`. |
| **`wincommerce_store_cluster.csv`** | 40 dòng | CSV (UTF-8) | Danh mục phân cụm 40 điểm bán WinMart / WinMart+. |

---

### 2. Bộ chỉ số đối soát chuẩn (Control Totals)
- **Tệp `wincommerce_seasonal_sales_series.csv` (416 dòng / 52 tuần):**
  - Tổng sản lượng tiêu thụ toàn chuỗi (`SUM(actual_sales_volume)`): **1,524,294 đơn vị**
  - Sản lượng trung bình tuần lễ/Tết (`is_holiday_week == 1`): **3,781.8 đơn vị/dòng** vs tuần thường (`is_holiday_week == 0`): **3,645.9 đơn vị/dòng**
- **Tệp `wincommerce_pos_daily_demand.csv` (365 ngày):**
  - Số dòng hợp lệ: **360 ngày** *(5 ngày khuyết `daily_units_sold` cần nội suy làm sạch)*
  - Tổng sản lượng bán của 360 ngày hợp lệ: **126,800 đơn vị**
