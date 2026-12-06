# TỪ ĐIỂN DỮ LIỆU & ĐẶC TẢ CHẨN ĐOÁN KINH DOANH (DATA DICTIONARY)
## Học phần: DA301 - Kỹ năng phân tích dữ liệu cùng AI Agent
### Session 06: Thực hành xây dựng Business Diagnostic Agent
### Doanh nghiệp nghiên cứu: Công ty Cổ phần Thực phẩm Sữa TH (TH True Milk)

---

### 1. Danh mục các tệp dữ liệu trong thư mục datasets/
| Tên tệp dữ liệu | Số bản ghi | Định dạng | Mục đích sử dụng |
| :--- | :---: | :---: | :--- |
| **`thtruemilk_regional_sales.csv`** | 360 dòng | CSV (UTF-8) | Kết quả kinh doanh theo 4 vùng (`Mien Bac`, `Mien Trung`, `Mien Nam`, `Tay Nguyen`), 3 kênh (`General Trade (GT)`, `Modern Trade (MT)`, `TH True Mart`) và 4 dòng sản phẩm chính, gồm đầy đủ sản lượng, đơn giá, doanh thu kỳ kế hoạch (`Prior_*`) vs thực tế (`Current_*`), tỷ lệ đứt hàng (`OOS_Rate_Pct`) và biến động lợi nhuận gộp (`GP_Variance`). |
| **`thtruemilk_product_master.csv`** | 25 dòng | CSV (UTF-8) | Danh mục sản phẩm chuẩn gồm giá vốn (`Std_Cost`), giá niêm yết (`Base_Price`), tỷ suất biên lợi nhuận (`Margin`, `Target_Margin_Pct`) và tỷ lệ đứt hàng chuẩn (`OOS_Rate`). |
| **`vinamilk_regional_channel_sales.csv`** | 60 dòng | CSV (UTF-8) | Dữ liệu tham chiếu đối sánh vùng & kênh ngành sữa. |
| **`vinamilk_supply_promo_factors.csv`** | 30 dòng | CSV (UTF-8) | Dữ liệu tham chiếu yếu tố cung ứng và ngân sách khuyến mãi thương mại. |

---

### 2. Bộ chỉ số đối soát chuẩn (Control Totals)
- **Tệp `thtruemilk_regional_sales.csv` (360 dòng):**
  - Tổng Doanh thu kế hoạch / kỳ gốc (`SUM(Prior_Revenue)`): **100,000.00 triệu VNĐ**
  - Tổng Doanh thu thực tế (`SUM(Current_Revenue)`): **91,500.00 triệu VNĐ**
  - Tổng Chênh lệch doanh thu (`SUM(Revenue_Variance)`): **-8,500.00 triệu VNĐ**
  - Tổng Sản lượng thực tế (`SUM(Current_Volume)`): **255,741 thùng**
  - Tỷ lệ đứt hàng bình quân toàn mạng lưới (`MEAN(OOS_Rate_Pct)`): **6.83%**
