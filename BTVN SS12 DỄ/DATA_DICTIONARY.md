# TỪ ĐIỂN DỮ LIỆU & ĐẶC TẢ BÁO CÁO QUẢN TRỊ ĐA TẦNG (DATA DICTIONARY)
## Học phần: DA301 - Kỹ năng phân tích dữ liệu cùng AI Agent
### Session 12: Advanced Reporting & Decision Intelligence
### Doanh nghiệp nghiên cứu: Công ty Cổ phần Vàng bạc Đá quý Phú Nhuận (PNJ)

---

### 1. Danh mục các tệp dữ liệu trong thư mục datasets/
| Tên tệp dữ liệu | Số bản ghi | Định dạng | Mục đích sử dụng |
| :--- | :---: | :---: | :--- |
| **`pnj_store_sales.csv`** | 420 dòng | CSV (UTF-8) | Giao dịch bán lẻ đa chi nhánh PNJ gồm doanh thu thuần (`net_revenue_vnd`), giá vốn (`cogs_vnd`), lợi nhuận gộp (`gross_profit_vnd`), chi phí vận hành (`operating_cost_vnd`), nhân viên tư vấn (`sales_staff_id`) và tồn kho trưng bày (`showcase_inventory_qty`). |
| **`pnj_executive_kpi_snapshot.csv`** | 60 dòng | CSV (UTF-8) | Bảng tổng hợp KPI cấp điều hành theo vùng (`region_code`), kênh bán (`sales_channel`, gồm cả `TT_ThuongMai`), dòng sản phẩm (`product_line`), gồm `revenue_budget_bil`, `revenue_actual_bil`, `gross_profit_bil` và số lượng khách VIP (`vip_customer_count`). |
| **`pnj_product_margins.csv`** | 20 dòng | CSV (UTF-8) | Danh mục chuẩn biên lợi nhuận mục tiêu và giá trị hóa đơn trung bình theo dòng trang sức PNJ. |

---

### 2. Bộ chỉ số đối soát chuẩn (Control Totals)
- **Tệp `pnj_executive_kpi_snapshot.csv` (60 dòng):**
  - Tổng Doanh thu kế hoạch (`SUM(revenue_budget_bil)`): **2,451.88 tỷ VNĐ**
  - Tổng Doanh thu thực tế (`SUM(revenue_actual_bil)`): **2,446.70 tỷ VNĐ**
  - Tổng Lợi nhuận gộp thực tế (`SUM(gross_profit_bil)`): **461.88 tỷ VNĐ**
  - Tổng lượng khách hàng VIP (`SUM(vip_customer_count)`): **88,376 khách hàng**
- **Tệp `pnj_store_sales.csv` (420 giao dịch):**
  - Tổng Doanh thu thuần (`SUM(net_revenue_vnd)`): **5,990,141,295 VNĐ**
  - Tổng Lợi nhuận gộp (`SUM(gross_profit_vnd)`): **1,456,098,306 VNĐ**
