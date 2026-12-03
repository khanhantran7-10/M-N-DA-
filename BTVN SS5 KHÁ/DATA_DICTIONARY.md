# TỪ ĐIỂN DỮ LIỆU, CÂY CHỈ SỐ KPI & ĐẶC TẢ PVM - COGS (DATA DICTIONARY)
## Học phần: DA301 - Kỹ năng phân tích dữ liệu cùng AI Agent
### Session 05: Advanced Business Analytics & Diagnostic Reasoning
### Doanh nghiệp nghiên cứu: Công ty Cổ phần Sữa Việt Nam (Vinamilk)

---

### 1. Danh mục các tệp dữ liệu trong thư mục datasets/

| Tên tệp dữ liệu | Số bản ghi | Định dạng | Mục đích sử dụng |
| :--- | :---: | :---: | :--- |
| **`vinamilk_sales_pvm_q3.csv`** | 270 dòng | CSV (UTF-8) | Dữ liệu kinh doanh Quý 3/2024 theo 3 tháng × 5 vùng × 3 kênh (`GT`, `MT`, `Giấc Mơ Sữa Việt`) × 6 dòng sản phẩm thuộc 4 ngành hàng (`Sữa tươi`, `Sữa chua`, `Sữa bột`, `Sữa đặc`), tích hợp sản lượng, giá bán, doanh thu PVM, tổng giá vốn (`COGS`) và lợi nhuận gộp kế hoạch vs thực tế. |
| **`vinamilk_cogs_packaging_q3.csv`** | 270 dòng | CSV (UTF-8) | Dữ liệu bóc tách chi tiết Tầng 4 Giá vốn hàng bán (`COGS`) nối 1-1 qua `record_id` gồm: Chi phí nguyên liệu sữa thô (`raw_milk_cost`), Chi phí bao bì đóng gói (`packaging_cost` theo từng chủng loại hộp giấy/lon thiếc/hũ nhựa) và Chi phí nhân công trực tiếp (`direct_labor_cost`). |
| **`vinamilk_monthly_kpi_summary.csv`** | 120 dòng | CSV (UTF-8) | Tổng kết KPI doanh thu mục tiêu vs thực tế và biên lợi nhuận gộp theo vùng miền (phục vụ BTVN mở rộng). |
| **`vinamilk_market_benchmarks.csv`** | 30 dòng | CSV (UTF-8) | Chỉ số đối sánh thị phần, chỉ số giá đối thủ và tốc độ tăng trưởng ngành sữa. |

---

### 2. Cấu trúc các trường dữ liệu trọng tâm (Schema)

#### 2.1. Tệp `vinamilk_sales_pvm_q3.csv` (270 dòng × 20 cột)
- `record_id` (String - PK): Mã bản ghi duy nhất (`PVM_0001` đến `PVM_0270`).
- `month_period` (String): Tháng trong Quý 3 (`2024-07`, `2024-08`, `2024-09`).
- `region` (String): 5 vùng kinh doanh (`Mien Bac`, `Mien Trung`, `Mien Nam`, `Mien Tay`, `Tay Nguyen`).
- `channel` (String): 3 kênh phân phối (`Dai ly truyen thong (GT)`, `Sieu thi hien dai (MT)`, `Cua hang Giac Mo Sua Viet`).
- `product_category` (String): 4 ngành hàng cốt lõi (`Sua tuoi`, `Sua chua`, `Sua bot`, `Sua dac`).
- `product_name` (String): 6 dòng sản phẩm chủ lực (bao gồm dòng biên lợi nhuận cao `Sua tuoi Organic cao cap`, `Sua chua uong men song Probi` và dòng biên lợi nhuận thấp `Sua dac Ong Tho dong lon`).
- `budget_volume_units`, `actual_volume_units` (Integer): Sản lượng tiêu thụ kế hoạch và thực tế (đơn vị thùng/lon).
- `budget_price_vnd`, `actual_price_vnd` (Integer): Giá bán bình quân đơn vị kế hoạch và thực tế (VNĐ).
- `budget_revenue_bil`, `actual_revenue_bil` (Float): Doanh thu thuần kế hoạch và thực tế (tỷ VNĐ).
- `volume_variance_bil`, `price_variance_bil`, `mix_variance_bil`, `total_variance_bil` (Float): Chênh lệch doanh thu phân rã theo Sản lượng, Giá bán, Cơ cấu sản phẩm (Mix) và Tổng chênh lệch (tỷ VNĐ).
- `budget_cogs_bil`, `actual_cogs_bil` (Float): Tổng giá vốn hàng bán kế hoạch và thực tế (tỷ VNĐ).
- `budget_gross_profit_bil`, `actual_gross_profit_bil` (Float): Lợi nhuận gộp kế hoạch và thực tế (`Revenue - COGS`, tỷ VNĐ).

#### 2.2. Tệp `vinamilk_cogs_packaging_q3.csv` (270 dòng × 19 cột)
- `cost_record_id` (String - PK): Mã bản ghi giá vốn (`COGS_0001` đến `COGS_0270`).
- `record_id` (String - FK): Khóa kết nối 1-1 với `vinamilk_sales_pvm_q3.csv`.
- `month_period`, `region`, `channel`, `product_category`, `product_name` (String): Các chiều phân tích đồng bộ.
- `packaging_type` (String): Quy cách bao bì (`Hop giay Tetra Pak 6 lop`, `Hop giay Tetra Pak Sinh hoc`, `Hu nhua PP & Mang nhom`, `Chai nhua HDPE khang khuan`, `Lon thiec cao cap nap nhua`, `Lon thiec tieu chuan`).
- `budget_unit_packaging_vnd`, `actual_unit_packaging_vnd` (Float): Đơn giá bao bì kế hoạch vs thực tế trên mỗi đơn vị sản phẩm (VNĐ).
- `unit_packaging_inflation_pct` (Float): Tỷ lệ tăng chi phí bao bì đơn vị thực tế so với kế hoạch (%).
- `budget_raw_milk_cost_bil`, `actual_raw_milk_cost_bil` (Float): Chi phí nguyên liệu sữa thô kế hoạch vs thực tế (tỷ VNĐ).
- `budget_packaging_cost_bil`, `actual_packaging_cost_bil` (Float): Chi phí bao bì đóng gói kế hoạch vs thực tế (tỷ VNĐ).
- `budget_direct_labor_cost_bil`, `actual_direct_labor_cost_bil` (Float): Chi phí nhân công trực tiếp kế hoạch vs thực tế (tỷ VNĐ).
- `budget_total_cogs_bil`, `actual_total_cogs_bil` (Float): Tổng giá vốn hàng bán (`Raw Milk + Packaging + Direct Labor`, tỷ VNĐ).

---

### 3. Hệ phương trình toán học Cây KPI & Phân rã PVM chuẩn (Deterministic Equations)
1. **Cây chỉ số lợi nhuận gộp (KPI Driver Tree):**
   - $\text{Gross Profit} = \text{Net Revenue} - \text{COGS}$, và $\text{Gross Margin \%} = \frac{\text{Gross Profit}}{\text{Net Revenue}} \times 100\%$
   - $\text{COGS} = \text{Raw Milk Cost} + \text{Packaging Cost} + \text{Direct Labor Cost}$
2. **Phân rã biến động doanh thu đa sản phẩm (PVM Decomposition với giá chuẩn danh mục $\bar{P}_0 = \frac{\sum R_0}{\sum Q_0} = 420,868.29\text{ VNĐ}$):**
   - **Volume Effect ($\Delta_{\text{Volume}}$):** $\sum (Q_{1,i} - Q_{0,i}) \times \bar{P}_0$
   - **Mix Effect ($\Delta_{\text{Mix}}$):** $\sum (Q_{1,i} - Q_{0,i}) \times (P_{0,i} - \bar{P}_0)$
   - **Price Effect ($\Delta_{\text{Price}}$):** $\sum Q_{1,i} \times (P_{1,i} - P_{0,i})$
   - **Đẳng thức kiểm chứng:** $\Delta_{\text{Volume}} + \Delta_{\text{Mix}} + \Delta_{\text{Price}} \equiv \text{Actual Revenue} - \text{Budget Revenue}$

---

### 4. Bộ chỉ số đối soát chuẩn (Control Totals)
- **Tệp `vinamilk_sales_pvm_q3.csv` (270 dòng):**
  - Tổng Doanh thu kế hoạch (`SUM(budget_revenue_bil)`): **489.10 tỷ VNĐ**
  - Tổng Doanh thu thực tế (`SUM(actual_revenue_bil)`): **507.90 tỷ VNĐ** *(tăng nhẹ **+3.84%**)*
  - Tổng chênh lệch doanh thu (`SUM(total_variance_bil)`): **+18.79 tỷ VNĐ**, gồm:
    + Biến động do Sản lượng (`SUM(volume_variance_bil)`): **+21.67 tỷ VNĐ**
    + Biến động do Cơ cấu Mix (`SUM(mix_variance_bil)`): **+2.87 tỷ VNĐ**
    + Biến động do Giá bán (`SUM(price_variance_bil)`): **-5.75 tỷ VNĐ**
  - Biên lợi nhuận gộp kế hoạch vs thực tế: **43.68%** → **41.88%** *(sụt giảm đúng **-1.80 điểm phần trăm**)*
- **Tệp `vinamilk_cogs_packaging_q3.csv` (270 dòng):**
  - Tổng Giá vốn kế hoạch vs thực tế: **275.45 tỷ VNĐ** → **295.18 tỷ VNĐ**
  - Chi phí nguyên liệu sữa thô: **180.74 tỷ VNĐ** → **183.96 tỷ VNĐ**
  - Chi phí bao bì đóng gói: **66.16 tỷ VNĐ** → **80.63 tỷ VNĐ** *(đơn giá bao bì bình quân tăng **+15.18%**, tổng chi phí bao bì tăng **+21.87%**)*
  - Chi phí nhân công trực tiếp: **28.55 tỷ VNĐ** → **30.60 tỷ VNĐ**
