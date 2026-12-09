# TỪ ĐIỂN DỮ LIỆU & ĐẶC TẢ PIPELINE TỰ ĐỘNG (DATA DICTIONARY)
## Học phần: DA301 - Kỹ năng phân tích dữ liệu cùng AI Agent
### Session 09: Thực hành xây dựng Automated Data Pipeline Agent
### Doanh nghiệp nghiên cứu: Chuyển phát nhanh J&T Express Việt Nam

---

### 1. Danh mục các tệp dữ liệu trong thư mục datasets/
| Tên tệp dữ liệu | Số bản ghi | Định dạng | Mục đích sử dụng |
| :--- | :---: | :---: | :--- |
| **`jtexpress_waybills_day1.csv`** | 450 dòng | CSV (UTF-8) | Vận đơn giao nhận ngày gồm `Origin_Hub`, `Destination_Hub`, `Service_Type`, `Weight_Kg`, `COD_Amount`, `Shipping_Fee`, `Transit_Time_Hours`, `SLA_Hours`, `SLA_Compliance` và `Anomaly_Flag` (chứa 24/450 dòng = 5.33% lỗi trọng lượng `<= 0` hoặc sai mã bưu cục nhận để kích hoạt Cầu chì Ngắt mạch `> 4%`). |
| **`jtexpress_hubs_master.csv`** | 20 dòng | CSV (UTF-8) | Danh mục 20 kho trung chuyển & bưu cục J&T Express (`Hub_ID`, `Hub_Name`, `Province`, `Region`, `Hub_Type`, `Capacity_Parcels_Day`). |
| **`jtexpress_tariffs.csv`** | 15 dòng | CSV (UTF-8) | Bảng biểu cước chuẩn (`Service_Code`, `Service_Name`, `Zone_Type`, `Base_Weight_Kg`, `Base_Price`, `Next_500g_Price`, `SLA_Hours`). |

---

### 2. Bộ chỉ số đối soát chuẩn (Control Totals)
- **Tệp `jtexpress_waybills_day1.csv` (450 vận đơn):**
  - Tổng số vận đơn đầu vào: **450 dòng**
  - Số vận đơn vi phạm nghiêm trọng (`Weight_Kg <= 0` hoặc `Destination_Hub` không tồn tại trong `jtexpress_hubs_master.csv`): **24 / 450 đơn (5.33% > ngưỡng 4.0% → Kích hoạt Circuit Breaker)**
  - Tổng cước phí báo giá trên tập hợp lệ (`426` đơn hợp lệ khóa & trọng lượng): **25,991,500 VNĐ**
  - Tỷ lệ đạt chuẩn thời gian cam kết (`SLA_Compliance == 'ON_TIME'`): **67.33%**
