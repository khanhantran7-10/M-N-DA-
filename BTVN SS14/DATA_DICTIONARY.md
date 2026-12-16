# TỪ ĐIỂN DỮ LIỆU & ĐẶC TẢ LOGISTICS ANALYTICS MVP (DATA DICTIONARY)
## Học phần: DA301 - Kỹ năng phân tích dữ liệu cùng AI Agent
### Session 14: Thực hành phát triển Advanced Data Analytics Agent MVP
### Doanh nghiệp nghiên cứu: Tổng Công ty Cổ phần Bưu chính Viettel (Viettel Post)

---

### 1. Danh mục các tệp dữ liệu trong thư mục datasets/
| Tên tệp dữ liệu | Số bản ghi | Định dạng | Mục đích sử dụng |
| :--- | :---: | :---: | :--- |
| **`viettelpost_network_volume.csv`** | 600 dòng | CSV (UTF-8) | Dữ liệu vận hành **60 ngày** của 10 kho/bưu cục và tuyến trục trọng điểm (`hub_id`, `route_id`, `parcel_count`, `parcels_delivered`, `late_parcels`, `capacity_utilization_pct`, `parcels_per_courier`, `total_trip_cost_vnd`, gồm cả ngày thường và ngày Siêu Sale `SUPER_SALE_SPIKE`). |
| **`viettelpost_transit_hubs.csv`** | 20 dòng | CSV (UTF-8) | Danh mục các kho trung chuyển và bưu cục trọng điểm gồm diện tích kho (`warehouse_area_m2`), công suất ngày (`daily_parcel_capacity`) và quân số bưu tá (`active_couriers_count`). |
| **`viettelpost_route_costs.csv`** | 45 dòng | CSV (UTF-8) | Định mức chi phí cầu đường, chi phí vận tải cơ sở và chuẩn SLA của 45 tuyến vận chuyển. |
| **`vtp_enterprise_analytics_mvp_data.csv`** | 380 dòng | CSV (UTF-8) | Dữ liệu vận đơn cấp chi tiết gồm doanh thu (`revenue_vnd`), chi phí vận hành (`operating_cost_vnd`), cờ giao đúng hạn (`on_time_flag`) và điểm hài lòng (`customer_satisfaction_csat`). |

---

### 2. Bộ chỉ số đối soát chuẩn (Control Totals)
- **Tệp `viettelpost_network_volume.csv` (600 dòng — 60 ngày × 10 bưu cục/tuyến):**
  - Tổng sản lượng bưu kiện tiếp nhận (`SUM(parcel_count)`): **3,764,022 bưu kiện**
  - Tổng sản lượng giao thành công (`SUM(parcels_delivered)`): **3,576,406 bưu kiện**
  - Tỷ lệ giao đúng hẹn toàn mạng lưới (`SUM(on_time_parcels) / SUM(parcels_delivered)`): **96.64%**
  - Tổng chi phí vận chuyển chuyến (`SUM(total_trip_cost_vnd)`): **1,315,002,100 VNĐ**
- **Tệp `vtp_enterprise_analytics_mvp_data.csv` (380 vận đơn):**
  - Tổng doanh thu cước (`SUM(revenue_vnd)`): **32,867,523 VNĐ**
  - Tổng chi phí vận hành (`SUM(operating_cost_vnd)`): **25,346,500 VNĐ**
  - Tỷ lệ vận đơn đúng hạn (`MEAN(on_time_flag)`): **86.84%**
