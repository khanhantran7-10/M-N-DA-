# BÁO CÁO PHÂN TÍCH KHÁM PHÁ & THỐNG KÊ HÀNH VI KHÁCH HÀNG
## CHUỖI TRÀ & CÀ PHÊ PHÚC LONG (PHÚC LONG COFFEE & TEA)

**Đơn vị thực hiện:** Customer Data Analytics  
**Phạm vi dữ liệu:** `phuclong_pos_orders_cleaned.csv` (`n = 460` đơn hàng POS, tổng doanh thu thuần `31,823,000 VNĐ`, tổng sản lượng `683` sản phẩm, biên lợi nhuận gộp gia quyền `72.27%`) kết hợp `phuclong_menu_items.csv` (`35` SKU).  
**Cấu trúc trình bày:** Nguyên tắc **Minto Pyramid** (Kết luận trọng tâm & Khuyến nghị hành động đặt lên đầu; hệ thống bảng số liệu, kiểm định thống kê và bằng chứng định lượng chứng minh ở các phần tiếp theo).

---

## 1. Executive Summary (Tóm tắt điều hành)

### Kết luận trọng tâm (Governing Thought)
Hoạt động bán lẻ của Phúc Long đang vận hành trên nền tảng **biên lợi nhuận gộp rất khỏe (`72.27%`)** với **đỉnh cầu lớn nhất rơi vào Ca trưa (`11:30–13:30`)**, nhưng **3 điểm nghẽn cấu trúc** đang kìm hãm tăng trưởng doanh thu và lợi nhuận ròng:
1. **Ảo giác AOV do phân phối lệch phải mạnh (`Skewness = +1.4883`):** Giá trị trung bình (`Mean = 69,180 VNĐ`) cao hơn trung vị (`Median = 52,000 VNĐ`) tới **`+33.04%`**, trong khi gần **70% khách hàng (`69.78%`)** chi tiêu thấp hơn mức trung bình. Sử dụng Mean làm KPI cửa hàng sẽ dẫn đến định sai ngưỡng upsell và áp chỉ tiêu thiếu thực tế cho tệp khách lẻ B2C.
2. **Chính sách chiết khấu hiện tại chưa tạo tăng trưởng biên thực chất trên nhóm đơn đủ điều kiện (`Quantity ≥ 2`):** Dù tương quan toàn mẫu giữa `% chiết khấu` và `Total_Amount` dương nhẹ (`r = +0.1289`), nhưng đây là **hiệu ứng nhiễu do điều kiện áp mã** (chỉ đơn từ 2 món trở lên mới có chiết khấu). Khi kiểm soát đúng nhóm `Quantity ≥ 2`, chiết khấu càng sâu thì giá trị thanh toán thuần càng giảm (`r = -0.2870, p = 3.38e-4`) và biên lợi nhuận gộp bị xói mòn rõ rệt (`r = -0.4063, p = 2.06e-7`, từ `72.05%` xuống `70.16%`).
3. **Bánh ngọt (`Bakery`) bị bỏ ngỏ tiềm năng bán kèm & tồn tại 2 khoảng trống dữ liệu quản trị:** `Bakery` mới chiếm `5.87%` số đơn (`4.88%` doanh thu), trong đó **Ca trưa tập trung tới `40.7%` tổng lượng đơn bánh cả ngày** (tỷ số đơn Bánh/Đồ uống đạt `10.09%`, cao gấp `4.2x` ca sáng). Tuy nhiên, dữ liệu POS hiện xuất ở dạng **1 SKU / 1 `Order_Code`** (không có bảng dòng hàng đa món `Order_Line_Items`) và **thiếu cột `CSAT_Rating`**, khiến tỷ lệ bán kèm cùng hóa đơn (Strict Same-Order Attach Rate) đo trên tệp hiện tại bằng `0.00%` và không thể kiểm định tác động khuyến mãi tới mức độ hài lòng khách hàng.

### Bốn hành động ưu tiên ngay (Actionable Recommendations)
1. **Áp dụng khung KPI kép (Dual-KPI):** Dùng **Median (`52,000 VNĐ`)** để đo lường sức mua B2C và thiết kế ngưỡng upsell; tách riêng nhóm **14 đơn dị biệt (`> 162,000 VNĐ`, đóng góp `8.78%` doanh thu)** vào kênh quản trị **Đơn nhóm / Văn phòng (Group Order)** thay vì tính gộp vào AOV bán lẻ.
2. **Chuyển ngân sách giảm giá phẳng sang Combo bán kèm có trần chiết khấu an toàn:** Ngừng phát mã giảm giá không điều kiện trên đơn có sẵn `Quantity ≥ 2`; tái phân bổ sang **02 Combo Giờ Trưa (`11:30–13:30`)** với mức giảm chặt `5,000–6,000 VNĐ` (`6.4%–6.7%`, thấp hơn ngưỡng hòa vốn ăn mòn `6,400–8,000 VNĐ`) để kéo Attach Rate từ mục tiêu giả định `18% → 30%`, giúp tăng doanh thu trưa **`+3.38% đến +4.69%`** và **tăng tổng lãi gộp thực **`+1.00% đến +1.44%`** (thay vì giảm lợi nhuận như chiết khấu sâu `9,000–10,000 VNĐ`).
3. **Nâng cấp hạ tầng dữ liệu POS & CRM trong 30 ngày:** Trích xuất bảng chi tiết hóa đơn đa dòng (`Order_Code × Line_Item_ID × SKU`) để đo Market Basket Analysis chính xác và tích hợp khảo sát `CSAT_Rating` theo `Order_Code` (POS QR / App / GrabFood / ShopeeFood).
4. **Chuẩn hóa danh mục dữ liệu sản phẩm:** Bổ sung tên thương mại thực cho 20 mã `Specialty` (`SKU_PL_16` – `SKU_PL_35`, đang chiếm `67.8%` tổng doanh thu nhưng hiển thị chung là *"Do uong dac biet PL xx"*) để phục vụ tối ưu hóa thực đơn theo hương vị.

---

## 2. Bảng phân phối thống kê AOV & Phân tích độ lệch

### 2.1. Đối soát chất lượng dữ liệu đầu vào
- Tổng số bản ghi: **460 đơn hàng** (`0` giá trị thiếu, `0` trùng lặp `Order_Code`).
- Kiểm tra công thức kế toán: **460/460 dòng (100%)** thỏa mãn `Unit_Price × Quantity − Discount_Amount = Net_Amount (= Total_Amount)`.
- Đối soát Control Totals theo `DATA_DICTIONARY.md`: Tổng doanh thu thuần = **`31,823,000 VNĐ`** (khớp 100%), tổng sản lượng = **`683 sản phẩm`** (khớp 100%), tỷ lệ đơn ứng dụng giao hàng (GrabFood + ShopeeFood) = **`47.39%`** (khớp `47.4%`).

### 2.2. Bảng thống kê mô tả đa chiều cho `Total_Amount` (`n = 460`)

| Nhóm thước đo | Chỉ số thống kê | Giá trị | Diễn giải kỹ thuật |
|---|---|---:|---|
| **Tập trung** | **Mean (Trung bình)** | **69,180.43 VNĐ** | Cao hơn Median `+17,180.43 VNĐ` (`+33.04%`) |
| | **Median (Trung vị / Q2)** | **52,000.00 VNĐ** | Đúng bằng giá niêm yết 1 ly dòng Specialty |
| | **Mode (Yếu vị)** | **52,000 VNĐ** | Chiếm `195/460` đơn (**42.39%**) |
| **Phân tán** | **Variance (Phương sai mẫu, $n-1$)** | **1,591,490,248.18 VNĐ²** | *(Phương sai tổng thể $n$: `1,588,030,486.77 VNĐ²`)* |
| | **Standard Deviation ($n-1$)** | **39,893.49 VNĐ** | Hệ số biến thiên `CV = 57.67%` (phân tán cao) |
| | **Range (Max − Min)** | **198,000 VNĐ** | `Min = 10,000 VNĐ` → `Max = 208,000 VNĐ` |
| | **IQR (Q3 − Q1)** | **44,000 VNĐ** | Khoảng tập trung 50% đơn hàng ở giữa |
| **Phân vị** | **P25 (Q1)** | **52,000.00 VNĐ** | Trùng Q2 & Mode do mật độ đơn 1 ly 52k áp đảo |
| | **P50 (Q2 / Median)** | **52,000.00 VNĐ** | 50% đơn hàng có giá trị `≤ 52,000 VNĐ` |
| | **P75 (Q3)** | **96,000.00 VNĐ** | Tương ứng ngưỡng đơn 2 sản phẩm |
| | **P90** | **116,400.00 VNĐ** | Top 10% đơn (`46` đơn) đóng góp **23.52%** doanh thu |
| | **P99** | **205,050.00 VNĐ** | Nhóm đơn 4 ly quy mô lớn nhất |
| **Hình dạng** | **Skewness (Độ lệch Fisher)** | **+1.4883** | **Lệch phải mạnh** ($\text{Skewness} > 1.0$) |
| | **Excess Kurtosis (Độ nhọn vượt mức)** | **+2.1472** | **Leptokurtic** – đỉnh nhọn, đuôi phải dày *(Pearson = `5.1472`)* |

*(Biểu đồ phân phối Histogram + KDE đính kèm: `task1_aov_distribution.png`.)*

### 2.3. Phân tích cấu trúc lệch phải & Hàm ý đặt KPI
- **Cơ chế tạo độ lệch phải:** `66.96%` số đơn (`308/460`) chỉ mua **1 sản phẩm** (AOV trung bình `47,594 VNĐ`, đóng góp `46.06%` doanh thu). Chỉ **`11.30%` số đơn mua 3–4 sản phẩm** (`52/460` đơn, giá trị trung bình `141,455–171,053 VNĐ`) nhưng đóng góp **`24.88%` tổng doanh thu**, kéo vọt đường Mean sang phải.
- **Rủi ro quản trị nếu dùng Mean cho tệp B2C:** Có tới **`69.78%` đơn hàng (`321/460`) thấp hơn Mean (`69,180 VNĐ`)**. Đặt KPI bán lẻ cá nhân hoặc ngưỡng ưu đãi bám theo Mean sẽ tạo mục tiêu xa rời sức mua thực (`52,000 VNĐ`) của phần đông khách vãng lai.

---

## 3. Phân tích ngưỡng Tukey IQR & Danh sách Outliers

### 3.1. Công thức & Ngưỡng phát hiện ngoại lai (Tukey IQR)
- $Q_1 = 52,000\text{ VNĐ}$, $Q_3 = 96,000\text{ VNĐ}$, $\text{IQR} = Q_3 - Q_1 = 44,000\text{ VNĐ}$.
- **Ngưỡng dưới (Lower Bound):** $Q_1 - 1.5 \times \text{IQR} = -14,000\text{ VNĐ}$ → **0 đơn ngoại lai đuôi trái** (do giá trị nhỏ nhất là `10,000 VNĐ` từ đơn topping lẻ).
- **Ngưỡng trên (Upper Bound):** $Q_3 + 1.5 \times \text{IQR} = \mathbf{162,000\text{ VNĐ}}$ → Phát hiện **14 đơn hàng dị biệt đuôi phải** (**`3.04%` tổng số đơn**), đóng góp **`2,793,000 VNĐ`** (**`8.78%` tổng doanh thu**).
- **Xác minh tính toàn vẹn:** `14/14` đơn dị biệt đều khớp 100% giá menu niêm yết và công thức thanh toán → đây là **đơn hàng nhóm/văn phòng hợp lệ**, không phải lỗi nhập liệu POS.

### 3.2. Phân khúc quy mô đơn hàng theo phân vị (`< Q1`, `Q1–Q3`, `> Q3`)

| Phân khúc đơn hàng | Số đơn | Tỷ trọng đơn (%) | Tổng doanh thu (VNĐ) | Tỷ trọng doanh thu (%) | AOV trung bình (VNĐ) | SL món TB |
|---|---:|---:|---:|---:|---:|---:|
| **Đơn nhỏ (`< 52,000 VNĐ`)** | 98 | 21.30% | 3,334,000 | 10.48% | 34,020 | 1.14 |
| **Đơn trung bình (`52,000 – 96,000 VNĐ`)** | 248 | 53.91% | 13,924,000 | 43.75% | 56,145 | 1.12 |
| **Đơn lớn (`> 96,000 VNĐ`)** | 114 | 24.78% | 14,565,000 | 45.77% | 127,763 | 2.58 |
| **Tổng cộng** | **460** | **100.00%** | **31,823,000** | **100.00%** | **69,180** | **1.48** |

### 3.3. Danh sách chi tiết 14 đơn hàng Outliers (`Total_Amount > 162,000 VNĐ`, lưu tại `phuclong_pos_outliers.csv`)

| # | Order_Code | Store_Format | Order_Channel | Date | Giờ | Sản phẩm (SKU) | SL | Giảm giá (VNĐ) | Total_Amount (VNĐ) |
|---:|---|---|---|---|---:|---|---:|---:|---:|
| 1 | `PL_ORD_10016` | Street_Front | Take_Away | 2024-10-17 | 17h | Do uong dac biet PL 25 (`SKU_PL_25`) | 4 | 0 | **208,000** |
| 2 | `PL_ORD_10202` | Kiosk_Express | Dine_In | 2024-10-16 | 15h | Do uong dac biet PL 31 (`SKU_PL_31`) | 4 | 0 | **208,000** |
| 3 | `PL_ORD_10249` | Street_Front | Dine_In | 2024-10-30 | 9h | Do uong dac biet PL 33 (`SKU_PL_33`) | 4 | 0 | **208,000** |
| 4 | `PL_ORD_10383` | Street_Front | GrabFood | 2024-10-15 | 10h | Do uong dac biet PL 23 (`SKU_PL_23`) | 4 | 0 | **208,000** |
| 5 | `PL_ORD_10405` | Kiosk_Express | ShopeeFood | 2024-10-06 | 16h | Do uong dac biet PL 16 (`SKU_PL_16`) | 4 | 0 | **208,000** |
| 6 | `PL_ORD_10346` | Kiosk_Express | Dine_In | 2024-10-18 | 17h | Do uong dac biet PL 30 (`SKU_PL_30`) | 4 | 5,000 | **203,000** |
| 7 | `PL_ORD_10355` | Kiosk_Express | ShopeeFood | 2024-10-11 | 10h | Do uong dac biet PL 22 (`SKU_PL_22`) | 4 | 5,000 | **203,000** |
| 8 | `PL_ORD_10294` | Flagship_Mall | Dine_In | 2024-10-09 | 11h | Tra Vai Sen (`SKU_PL_03`) | 4 | 0 | **200,000** |
| 9 | `PL_ORD_10086` | Flagship_Mall | ShopeeFood | 2024-10-20 | 19h | Do uong dac biet PL 23 (`SKU_PL_23`) | 4 | 10,000 | **198,000** |
| 10 | `PL_ORD_10273` | Flagship_Mall | GrabFood | 2024-10-15 | 16h | Do uong dac biet PL 29 (`SKU_PL_29`) | 4 | 10,000 | **198,000** |
| 11 | `PL_ORD_10299` | Street_Front | Take_Away | 2024-10-14 | 11h | Do uong dac biet PL 30 (`SKU_PL_30`) | 4 | 10,000 | **198,000** |
| 12 | `PL_ORD_10354` | Flagship_Mall | GrabFood | 2024-10-09 | 12h | Do uong dac biet PL 29 (`SKU_PL_29`) | 4 | 10,000 | **198,000** |
| 13 | `PL_ORD_10224` | Street_Front | ShopeeFood | 2024-10-25 | 17h | Tra Vai Sen (`SKU_PL_03`) | 4 | 10,000 | **190,000** |
| 14 | `PL_ORD_10154` | Street_Front | GrabFood | 2024-10-25 | 18h | Matcha Latte Da (`SKU_PL_08`) | 3 | 0 | **165,000** |

*Nhận diện chân dung Outliers:* `13/14` đơn mua `Quantity = 4`, `8/14` đơn (`57.1%`) đặt qua ứng dụng giao hàng (GrabFood/ShopeeFood), `6/14` đơn phát sinh vào khung giờ chiều (`14:00–17:59`, khung giờ trà chiều văn phòng), và **tỷ lệ áp mã giảm giá là `50.0%` (`7/14`)**, cao gấp `3.6x` mức chung toàn hệ thống (`13.91%`).

---

## 4. Ma trận tương quan & Đánh giá hiệu quả khuyến mãi

### 4.1. Ma trận tương quan Pearson & Minh bạch dữ liệu CSAT
*(Ghi chú minh bạch: Cột `CSAT_Rating` **không tồn tại** trong các tệp dữ liệu POS/Menu hiện có, do đó không giả lập số liệu và đánh dấu `N/A` theo chuẩn quản trị dữ liệu.)*

| Biến số | `Unit_Price` | `Quantity` | `Discount_Amount` | `Discount_Percent` | `Total_Amount` | `Actual_Margin_Pct` | `CSAT_Rating` |
|---|---:|---:|---:|---:|---:|---:|---:|
| **`Unit_Price`** | `1.0000` | `-0.0294` | `+0.0445` | `-0.1482` | `+0.3814` | `+0.1753` | `N/A` |
| **`Quantity`** | `-0.0294` | `1.0000` | `+0.4831` | `+0.2770` | **`+0.8792`** | `-0.1230` | `N/A` |
| **`Discount_Amount`** | `+0.0445` | `+0.4831` | `1.0000` | `+0.7273` | `+0.4431` | `-0.2768` | `N/A` |
| **`Discount_Percent`** | `-0.1482` | `+0.2770` | `+0.7273` | `1.0000` | **`+0.1289`** | **`-0.3211`** | `N/A` |
| **`Total_Amount`** | `+0.3814` | **`+0.8792`** | `+0.4431` | `+0.1289` | `1.0000` | `+0.0176` | `N/A` |
| **`Actual_Margin_Pct`** | `+0.1753` | `-0.1230` | `-0.2768` | **`-0.3211`** | `+0.0176` | `1.0000` | `N/A` |

### 4.2. Đánh giá hiệu quả khuyến mãi & Kiểm soát biến nhiễu (Confounding Check)
- **Động lực chính của doanh thu là Sản lượng (`Quantity`), không phải Chiết khấu:** `Quantity` tương quan rất mạnh với `Total_Amount` (`r = +0.8792, p = 1.34e-149`), tiếp đến là `Unit_Price` (`r = +0.3814`).
- **Nghịch lý khi không kiểm soát điều kiện áp mã:** Trên toàn mẫu (`n = 460`), `64` đơn có chiết khấu (`13.91%`, mức giảm phẳng `5,000đ` hoặc `10,000đ`) có `Total_Amount` trung bình `115,625 VNĐ` so với `61,674 VNĐ` của đơn không giảm giá — tạo tương quan dương giả (`r = +0.1289`). Tuy nhiên, **100% đơn được giảm giá đều thuộc nhóm `Quantity ≥ 2`** (`0/308` đơn 1 món có chiết khấu).
- **Thực chất hiệu quả khi kiểm soát đúng phân khúc đủ điều kiện (`Quantity ≥ 2`, `n = 152`):**

| Nhóm trong tập `Quantity ≥ 2` | Số đơn | SL món TB | Total_Amount TB (VNĐ) | Lãi gộp TB (VNĐ) | Biên lãi gộp TB (%) |
|---|---:|---:|---:|---:|---:|
| **Có chiết khấu (`Has_Discount = True`)** | 64 | 2.50 | 115,625 | 82,203 | **70.16%** |
| **Không chiết khấu (`Has_Discount = False`)** | 88 | 2.44 | 110,955 | 80,148 | **72.05%** |
| *Tương quan nội nhóm (`Quantity ≥ 2`)* | — | — | **`r(Disc%, Total) = -0.2870`** (`p = 3.38e-4`) | — | **`r(Disc%, Margin) = -0.4063`** (`p = 2.06e-7`) |

- **Kết luận về chính sách khuyến mãi:** Giảm giá tiền mặt phẳng (`5k/10k`) trên nhóm khách vốn đã mua từ 2 món trở lên **hầu như không đẩy thêm sản lượng** (`2.50` vs `2.44` món), trong khi làm **giảm trực tiếp `-1.89` điểm % biên lợi nhuận gộp** (`72.05% → 70.16%`). Khuyến mãi cần chuyển từ *giảm giá phẳng trên đơn có sẵn* sang *ưu đãi bán kèm món bổ trợ (Combo đồ uống + bánh ngọt)* để tạo tăng trưởng thực.

---

## 5. Phân tích giỏ hàng & Pastry Attach Rate theo khung giờ

### 5.1. Kiểm chứng cấu trúc giỏ hàng & Chỉ số Pastry Attach Rate (%)
- **Kiểm chứng độ hạt dữ liệu (Granularity Audit):**
  - Toàn bộ `460` dòng giao dịch tương ứng `460` mã đơn `Order_Code` duy nhất (`max unique SKUs per Order_Code = 1`, `0` hóa đơn đa sản phẩm).
  - Cơ cấu nhóm hàng: **Đồ uống (`Beverage`)** = `407` đơn (`88.48%`, `29,895,000 VNĐ`, biên gia quyền `73.22%`), **Bánh ngọt (`Bakery`)** = `27` đơn (`5.87%`, `1,553,000 VNĐ`, biên gia quyền `52.99%`), **Topping** = `26` đơn (`5.65%`, `375,000 VNĐ`, biên TB `75.08%`).
- **Chỉ số Pastry Attach Rate (%):**
  - **Strict Same-Order Pastry Attach Rate** = `(Số đơn có cả Đồ uống & Bánh ngọt / Tổng đơn Đồ uống) × 100` = **`0 / 407 = 0.00%`** *(phản ánh giới hạn xuất dữ liệu POS 1 SKU/đơn, không phản ánh nhu cầu thực tế bằng 0)*.
  - **Proxy Bakery-to-Beverage Order Ratio (Chỉ báo quy mô nhu cầu bánh so với đồ uống)** = `27 / 407 × 100` = **`6.63%`** (rất thấp so với chuẩn ngành F&B `18%–30%`, cho thấy dư địa bán kèm cực lớn).

### 5.2. So sánh chi tiết theo 3 khung giờ (Ca sáng – Ca trưa – Ca tối)
*(Lưu ý kỹ thuật: Tệp dữ liệu ghi nhận giờ nguyên `Hour_Of_Day` từ `8` đến `21`, không có trường phút; ba khung giờ được ánh xạ sát nhất theo giờ nguyên tương ứng.)*

| Khung giờ | Tổng đơn | Đơn Đồ uống | Đơn Bánh ngọt | Strict Attach Rate (%) | Proxy Ratio Bánh/Đồ uống (%) | Mean AOV (VNĐ) | Median AOV (VNĐ) | Tổng doanh thu (VNĐ) | Biên lãi gộp TB (%) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Ca sáng (`07:00–09:00` \| Hour 7–9)** | 49 | 42 | 1 | `0.00%` | `2.38%` | 66,184 | 52,000 | 3,243,000 | 73.53% |
| **Ca trưa (`11:30–13:30` \| Hour 11–13)** | **129** | **109** | **11** | `0.00%` | **`10.09%`** | **`69,318`** | **52,000** | **`8,942,000`** | 71.37% |
| **Ca tối (`18:00–21:00` \| Hour 18–21)** | 51 | 46 | 3 | `0.00%` | `6.52%` | 67,667 | 52,000 | 3,451,000 | 72.31% |
| *Khung giờ khác (10h, 14h–17h)* | *231* | *210* | *12* | *`0.00%`* | *`5.71%`* | *70,074* | *52,000* | *16,187,000* | *72.62%* |

**Phát hiện trọng yếu về khung giờ:**
- **Ca trưa (`11:30–13:30`) là "giờ vàng" cho chiến lược Combo Bánh + Nước:** Ca trưa có số lượng đơn cao gấp **2.6x Ca sáng** và **2.5x Ca tối**, đạt **Mean AOV cao nhất trong 3 ca (`69,318 VNĐ`)**, đồng thời tập trung tới **`11/27` đơn bánh ngọt (`40.7%` cả ngày)** với tỷ số nhu cầu Bánh/Đồ uống đạt **`10.09%`** (gấp `4.2x` Ca sáng `2.38%`).
- Phân bổ `11` đơn bánh giờ trưa rất cân bằng trên cả 3 dòng bánh: `Bánh Tiramisu` (4 đơn, 9 cái), `Bánh Trứng Muối Chảy` (4 đơn, 8 cái), và `Bánh Croissant Bơ` (3 đơn, 6 cái).

### 5.3. Top 5 cặp sản phẩm (Đồ uống + Bánh ngọt)
- **Ở cấp cùng một mã hóa đơn (`Order_Code`):** **Không ghi nhận cặp nào (`0` cặp)** do cấu trúc tệp 1 SKU/đơn.
- **Ở cấp đồng xuất hiện bối cảnh thay thế (Proxy Co-occurrence cùng Cửa hàng & cùng Ngày `Store_Code × Order_Date`)** — chỉ dùng làm tín hiệu tham khảo kết hợp thị hiếu tại điểm bán:

| Hạng | Cặp sản phẩm (Đồ uống + Bánh ngọt) | Tần suất đồng xuất hiện (Proxy `Store × Date`) | Ghi chú đồng xuất hiện cùng khung giờ (`Store × Date × Hour`) |
|---:|---|---:|---|
| 1 | **Đồ uống đặc biệt PL 26** + **Bánh Trứng Muối Chảy** | 2 ngày-cửa hàng | Có 1 lượt trùng chính xác cùng giờ |
| 2 | **Đồ uống đặc biệt PL 31** + **Bánh Trứng Muối Chảy** | 2 ngày-cửa hàng | — |
| 3 | **Đồ uống đặc biệt PL 19** + **Bánh Tiramisu** | 2 ngày-cửa hàng | — |
| 4 | **Matcha Latte Đá** + **Bánh Trứng Muối Chảy** | 2 ngày-cửa hàng | Có 1 lượt trùng chính xác cùng giờ |
| 5 | **Trà Đào Cam Sả** + **Bánh Tiramisu** *(đồng hạng PL 29 + Croissant Bơ, PL 32/28 + Trứng Muối)* | 1 ngày-cửa hàng | PL 32 & PL 28 + Trứng Muối có 1 lượt trùng cùng giờ |

---

## 6. Khuyến nghị chiến lược Menu: Thiết kế 02 Combo Giờ Trưa (11:30 – 13:30)

### 6.1. Nguyên tắc tài chính bảo toàn lợi nhuận (Chống ăn mòn – Cannibalization-Safe Rule)
Để nâng tỷ lệ Attach Rate giờ trưa từ **`18%` → `30%`** (`+12` điểm %, tức trên mỗi `1,000` đơn đồ uống có `120` khách mua thêm bánh và `180` khách vốn đã mua bánh nay chuyển sang mua giá Combo), mức giảm giá tuyệt đối $D$ cho mỗi Combo **bắt buộc** phải thỏa mãn điều kiện Lãi gộp tăng thêm dương:

$$120 \times \text{Lãi gộp bánh} - 300 \times D > 0 \iff D < 0.40 \times \text{Lãi gộp bánh}$$

- Với **Bánh Croissant Bơ** (`SKU_PL_12`, giá `28,000đ`, vốn `12,000đ`, lãi gộp `16,000đ`, biên `57.14%` — cao nhất nhóm Bakery): **Trần giảm giá an toàn = `6,400 VNĐ`**.
- Với **Bánh Trứng Muối Chảy** (`SKU_PL_11`, giá `38,000đ`, vốn `18,000đ`, lãi gộp `20,000đ`, biên `52.63%`): **Trần giảm giá an toàn = `8,000 VNĐ`**.

*(Cảnh báo từ mô phỏng: Nếu giảm sâu `9,000–10,000 VNĐ` như cơ chế voucher cũ, khoản thất thu từ 180 khách cũ sẽ lớn hơn lãi tăng thêm từ 120 khách mới, khiến tổng lãi gộp **giảm `-1.42%`** dù doanh thu tăng!)*

### 6.2. Thiết kế chi tiết 02 Combo Giờ Trưa (11:30 – 13:30)

| Hạng mục | **Combo 1: "Trưa Thanh Mát"** *(Khách văn phòng ưa Trà Trái Cây)* | **Combo 2: "Trưa Năng Lượng"** *(Khách ưa dòng Specialty chủ lực)* |
|---|---|---|
| **Thành phần Đồ uống** | **Trà Đào Cam Sả** (`SKU_PL_02`) — Bán `50,000đ`, Vốn `11,000đ` (Biên `78.00%`) | **Đồ uống Đặc biệt Specialty** (`SKU_PL_16–35`) — Bán `52,000đ`, Vốn `14,000đ` (Biên `73.08%`) |
| **Thành phần Bánh ngọt** | **Bánh Croissant Bơ** (`SKU_PL_12`) — Bán `28,000đ`, Vốn `12,000đ` (Biên `57.14%`) | **Bánh Trứng Muối Chảy** (`SKU_PL_11`) — Bán `38,000đ`, Vốn `18,000đ` (Biên `52.63%`) |
| **Giá bán lẻ cộng gộp** | `78,000 VNĐ` | `90,000 VNĐ` |
| **Giá Combo đề xuất** | **`73,000 VNĐ`** | **`84,000 VNĐ`** |
| **Mức ưu đãi (Discount)** | **`5,000 VNĐ` (`-6.41%`)** *(an toàn < trần `6,400đ`)* | **`6,000 VNĐ` (`-6.67%`)** *(an toàn < trần `8,000đ`)* |
| **Thông điệp truyền thông (Framing)** | *"Mua Trà Đào Cam Sả, thêm Croissant Bơ chỉ **23,000đ**"* (cảm giác giảm `18%` tiền bánh) | *"Gọi món Đặc biệt, thêm Trứng Muối Chảy chỉ **32,000đ**"* (cảm giác giảm `16%` tiền bánh) |
| **Tổng giá vốn (COGS)** | `23,000 VNĐ` | `32,000 VNĐ` |
| **Lãi gộp mỗi Combo** | **`50,000 VNĐ`** (`+11,000đ` / `+28.21%` so với bán lẻ ly trà `39,000đ`) | **`52,000 VNĐ`** (`+14,000đ` / `+36.84%` so với bán lẻ ly Specialty `38,000đ`) |
| **Biên lợi nhuận gộp Combo** | **`68.49%`** *(rất cao nhờ neo vào Trà biên 78% + Croissant biên 57%)* | **`61.90%`** *(tối đa hóa tiền lời tuyệt đối trên mỗi hóa đơn)* |

### 6.3. Mô phỏng hiệu quả tài chính (trên quy mô `1,000` đơn đồ uống giờ trưa, Attach Rate `18% → 30%`)

| Kịch bản mô phỏng (`1,000` đơn giờ trưa) | Doanh thu `18%` (VNĐ) | Doanh thu `30%` (VNĐ) | Tăng trưởng Doanh thu | Lãi gộp `18%` (VNĐ) | Lãi gộp `30%` (VNĐ) | Tăng trưởng Lãi gộp | Biên danh mục (`18% → 30%`) |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Triển khai Combo 1** (`73,000đ`) | 55,040,000 | **56,900,000** | **`+1,860,000` (`+3.38%`)** | 41,880,000 | **42,300,000** | **`+420,000` (`+1.00%`)** | `76.09% → 74.34%` |
| **Triển khai Combo 2** (`84,000đ`) | 58,840,000 | **61,600,000** | **`+2,760,000` (`+4.69%`)** | 41,600,000 | **42,200,000** | **`+600,000` (`+1.44%`)** | `70.70% → 68.51%` |

### 6.4. Cơ chế triển khai & Kiểm soát rủi ro vận hành
1. **Rào chắn bảo vệ biên lợi nhuận:** Chỉ kích hoạt tự động trên POS và App giao đồ ăn (`GrabFood` / `ShopeeFood` — chiếm `47.4%` lưu lượng đơn) trong khung giờ **`11:30 – 13:30`**, **không áp dụng cộng dồn** với mã giảm giá phẳng `5k/10k`.
2. **Tối ưu chuyển đổi tại điểm chạm:** Gắn nút *"Thêm Bánh Croissant 23k / Trứng Muối 32k"* ngay bước thanh toán trên App và chuẩn hóa kịch bản mời bán kèm (suggestive selling) của thu ngân tại các cửa hàng `Street_Front` và `Flagship_Mall` gần cụm văn phòng.
3. **Đo lường A/B Testing sau 4 tuần:** Yêu cầu IT mở log bảng `Order_Line_Items` (đa SKU theo `Order_Code`) và khảo sát 1 chạm `CSAT_Rating` trước ngày chạy thử nghiệm để theo dõi đồng thời 4 KPI: **Strict Pastry Attach Rate** (mục tiêu `≥ 30%`), **Median AOV ca trưa** (mục tiêu dịch chuyển từ `52,000đ → ≥ 65,000đ`), **Tổng lãi gộp ca trưa (VNĐ)** và **điểm CSAT**.

