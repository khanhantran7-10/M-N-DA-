# TỪ ĐIỂN DỮ LIỆU & ĐẶC TẢ EDA (DATA DICTIONARY)
## Học phần: DA301 - Kỹ năng phân tích dữ liệu cùng AI Agent
### Session 04: Thực hành xây dựng EDA & Statistical Analysis Agent
### Doanh nghiệp nghiên cứu: Chuỗi Trà & Cà phê Phúc Long (Phúc Long Coffee & Tea) & Highlands

---

### 1. Danh mục các tệp dữ liệu trong thư mục datasets/

| Tên tệp dữ liệu | Số bản ghi | Định dạng | Mục đích sử dụng |
| :--- | :---: | :---: | :--- |
| **`phuclong_pos_orders.csv`** | 460 dòng | CSV (UTF-8) | Dữ liệu giao dịch POS chi tiết theo giờ, kênh mua, định dạng điểm bán và chiết khấu. |
| **`phuclong_menu_items.csv`** | 35 dòng | CSV (UTF-8) | Danh mục món menu Phúc Long, giá vốn chuẩn (Base Cost) và biên lợi nhuận danh mục. |
| **`highlands_store_daily_metrics.csv`** | 155 dòng | CSV (UTF-8) | Dữ liệu hiệu suất bán hàng hàng ngày tại 5 chi nhánh Highlands Coffee khảo sát chéo. |

---

### 2. Bộ chỉ số đối soát chuẩn (Control Totals)
- **Tệp `phuclong_pos_orders.csv` (460 đơn):**
  - Tổng doanh thu thuần: **31,823,000 VNĐ**
  - Tổng sản lượng món bán: **683 sản phẩm**
  - Tỷ lệ đơn giao hàng qua ứng dụng (GrabFood / ShopeeFood): **47.4%**
  - Món Best-seller đóng góp doanh thu lớn nhất: Trà Sữa Phúc Long (`SKU_PL_01`) và Trà Đào Cam Sả (`SKU_PL_02`).
