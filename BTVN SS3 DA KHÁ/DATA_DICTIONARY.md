# TỪ ĐIỂN DỮ LIỆU & ĐẶC TẢ THỐNG KÊ (DATA DICTIONARY)
## Học phần: DA301 - Kỹ năng phân tích dữ liệu cùng AI Agent
### Session 03: Phân tích khám phá dữ liệu và thống kê bằng Agent
### Doanh nghiệp nghiên cứu: Highlands Coffee (Công ty CP Quốc tế Giao Khát Vọng)

---

### 1. Danh mục các tệp dữ liệu trong thư mục datasets/

| Tên tệp dữ liệu | Số bản ghi | Định dạng | Mục đích sử dụng |
| :--- | :---: | :---: | :--- |
| **`highlands_store_orders.csv`** | 480 dòng | CSV (UTF-8) | Dữ liệu giao dịch đồ uống chi tiết theo đơn (dòng sản phẩm, kích cỡ size S/M/L, đơn giá, phương thức thanh toán, hạng thẻ thành viên). |
| **`highlands_daily_weather.csv`** | 93 dòng | CSV (UTF-8) | Dữ liệu thời tiết ngày 3 miền tháng 10/2024 (nhiệt độ, lượng mưa, ngày cuối tuần, chỉ số lưu lượng khách footfall index). |
| **`highlands_customer_revenue_sample.csv`** | 280 dòng | CSV (UTF-8) | Tập mẫu khách hàng thành viên Highlands khảo sát giá trị vòng đời (CLV), tần suất ghé quán và giá trị đơn hàng trung bình (AOV). |

---

### 2. Ý nghĩa và cấu trúc các trường thông tin (Schema)

#### 2.1. Cấu trúc `highlands_store_orders.csv`
| Tên trường | Kiểu dữ liệu | Ý nghĩa nghiệp vụ |
| :--- | :--- | :--- |
| `order_id` | String | Mã đơn hàng (PK) |
| `store_id` | String | Mã điểm bán Highlands Coffee (`HL_001` đến `HL_020`) |
| `order_timestamp` | DateTime | Thời gian phát sinh đơn hàng (`YYYY-MM-DD HH:MM:SS`) |
| `drink_category` | String | Nhóm đồ uống: `Traditional Coffee`, `Freeze`, `Tea`, `Bakery` |
| `drink_name` | String | Tên đồ uống (Phin Sữa Đá, Freeze Trà Xanh, Trà Sen Vàng...) |
| `size` | String | Kích thước: `S` (Nhỏ), `M` (Vừa), `L` (Lớn) |
| `quantity` | Integer | Số lượng ly đặt |
| `unit_price_vnd` | Integer | Đơn giá bán lẻ niêm yết (VNĐ) |
| `total_amount_vnd` | Integer | Tổng giá trị đơn hàng (`quantity * unit_price_vnd`) |
| `payment_method` | String | Phương thức thanh toán: `Cash`, `Momo`, `ZaloPay`, `VNPay_QR`, `Credit_Card` |
| `customer_tier` | String | Phân hạng khách hàng: `Bronze`, `Silver`, `Gold`, `Diamond`, `Walk-in` |

---

### 3. Bộ chỉ số đối soát thống kê (Control Totals)

1. **Tệp `highlands_store_orders.csv` (480 đơn):**
   - Tổng doanh thu ghi nhận (`SUM(total_amount_vnd)`): **29,883,000 VNĐ**
   - Tổng sản lượng ly bán ra (`SUM(quantity)`): **681 ly**
   - Giá trị đơn hàng trung bình (AOV): **62,256 VNĐ**
   - Tỷ trọng cơ cấu nhóm sản phẩm:
     + Trà Sen Vàng & Trà Thạch Đào (Tea): chiếm ~32% tổng sản lượng.
     + Freeze Trà Xanh & Freeze Socola (Freeze): chiếm ~28% sản lượng nhưng đóng góp ~38% doanh thu nhờ đơn giá cao.
     + Phin Sữa Đá & Cà phê truyền thống (Traditional Coffee): chiếm ~30% sản lượng.
   - Khung giờ cao điểm: Tập trung 54% tổng số đơn vào 2 khung: Sáng (7:00 - 9:00) và Chiều (14:00 - 16:00).
2. **Tệp `highlands_daily_weather.csv` (93 bản ghi):**
   - Nhiệt độ bình quân 3 miền: Bắc (24.3°C), Trung (26.7°C), Nam (28.7°C).
   - Hệ số tương quan Pearson giữa Lượng mưa (`rainfall_mm`) và Lưu lượng khách (`peak_footfall_index`): $r pprox -0.72$ (tương quan nghịch chặt chẽ).
