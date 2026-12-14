# TỪ ĐIỂN DỮ LIỆU & ĐẶC TẢ DỰ BÁO TỒN KHO NEWSVENDOR 52 TUẦN (DATA DICTIONARY)
## Học phần: DA301 - Kỹ năng phân tích dữ liệu cùng AI Agent
### Session 11: Thực hành xây dựng Predictive Analytics Agent
### Doanh nghiệp nghiên cứu: Hệ thống Siêu thị Co.opmart (Saigon Co.op)

---

### 1. Danh mục các tệp dữ liệu trong thư mục datasets/
| Tên tệp dữ liệu | Số bản ghi | Định dạng | Mục đích sử dụng |
| :--- | :---: | :---: | :--- |
| **`coopmart_fresh_daily_sales.csv`** | 1,092 dòng | CSV (UTF-8) | Chuỗi thời gian tiêu thụ thực phẩm tươi sống xuyên suốt **52 tuần (364 ngày × 3 nhóm hàng trọng điểm: `Thịt Tươi`, `Thủy Hải Sản`, `Rau Củ`)**, phục vụ chia Tập Huấn luyện 40 tuần đầu + Tập Kiểm thử 12 tuần cuối, tính SMA/WMA, tỷ lệ hủy hàng (`Wastage_Kg`) và thiếu hàng (`Lost_Sales_Kg`). |
| **`coopmart_fresh_inventory.csv`** | 25 dòng | CSV (UTF-8) | Thông số giá vốn (`Cost_Price`), giá bán (`Selling_Price`), giá trị thanh lý cuối ngày (`Salvage_Value`), hạn sử dụng (`Shelf_Life_Days`) và `Lead_Time_Days` phục vụ bài toán tối ưu Newsvendor ($C_o = \text{Cost\_Price} - \text{Salvage\_Value}$, $C_u = \text{Selling\_Price} - \text{Cost\_Price}$). |

---

### 2. Bộ chỉ số đối soát chuẩn (Control Totals)
- **Tệp `coopmart_fresh_daily_sales.csv` (1,092 dòng — đủ 52 tuần `Week_Number` từ 1 đến 52):**
  - Tổng lượng đặt hàng (`SUM(Order_Stock_Kg)`): **121,685.0 kg**
  - Tổng nhu cầu thực tế (`SUM(Actual_Demand_Kg)`): **125,577.6 kg**
  - Tổng sản lượng bán thực tế (`SUM(Sold_Kg)`): **116,866.1 kg**
  - Tổng lượng hàng hủy quá hạn (`SUM(Wastage_Kg)`): **4,818.9 kg**
  - Tổng sản lượng mất bán do hết hàng (`SUM(Lost_Sales_Kg)`): **8,711.5 kg**
  - Tổng lợi nhuận ròng thực tế (`SUM(Net_Daily_Profit)`): **4,878,212,835 VNĐ**
