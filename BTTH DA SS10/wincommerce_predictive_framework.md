# KHUNG DỰ BÁO NHU CẦU & HỖ TRỢ QUYẾT ĐỊNH TỒN KHO BÁN LẺ (PREDICTIVE & DECISION SUPPORT FRAMEWORK)
**Đơn vị áp dụng:** Chuỗi Bán lẻ WinCommerce (WinMart / WinMart+)  
**Phạm vi dữ liệu thực chứng:** 365 ngày giao dịch POS năm 2024 (`2024-01-01` → `2024-12-30`), đại diện 3 cụm điểm bán (`Urban_Supermarket`, `Residential_MiniMart`, `Suburban_Store`)  
**Cấu trúc trình bày:** Nguyên tắc Kim tự tháp Minto (Minto Pyramid — Kết luận quản trị & Quyết định trước, Chứng cứ định lượng sau)

---

## TẦNG 1: TÓM TẮT ĐIỀU HÀNH & KẾT LUẬN QUẢN TRỊ (EXECUTIVE SUMMARY — SCQA)

### 1.1. Bối cảnh & Bài toán Quản trị (SCQA)
- **Tình huống (Situation):** Hệ thống WinMart/WinMart+ vận hành chuỗi cung ứng có tính mùa vụ rất mạnh theo cả chu kỳ tuần (Thứ 7–Chủ Nhật tăng **+32.27%**) và chu kỳ cao điểm Tết Nguyên Đán (3 tuần giáp Tết W04–W06 tăng **+62.12%**, riêng 19 ngày đỉnh Tết tăng **+69.12%**).
- **Vấn đề (Complication):** Dữ liệu lịch sử 2024 cho thấy **100% số ngày giáp Tết (19/19 ngày) đều xảy ra cháy hàng**, đẩy số SKU đứt hàng từ trung bình `1.58` lên `4.67` SKU/ngày (ngày thường Tết) và chạm mức nghiêm trọng **`7.50` SKU/ngày** (trần `8` SKU) vào cuối tuần giáp Tết. Nếu sử dụng mô hình dự báo trung bình trượt thuần không tách cụm và không hiệu chỉnh mùa vụ, sai số MAPE vọt lên `32.15%` và dự báo thiếu trung bình `+76.47` đến `+135.06` đv/ngày vào cuối tuần.
- **Câu hỏi quản trị (Question):** WinCommerce cần áp dụng kiến trúc mô hình dự báo nào, đặt mức Tồn kho An toàn (Safety Stock) và Đơn đặt hàng (PO) Tết ra sao để tối ưu đồng thời doanh thu cao điểm và an toàn vốn lưu động?
- **Kết luận & Khuyến nghị trọng tâm (Governing Answer):**

> **KHUYẾN NGHỊ ĐIỀU HÀNH CHO BAN LÃNH ĐẠO CHUỖI CUNG ỨNG WINCOMMERCE:**
> 1. **Chuẩn hóa mô hình Baseline vô địch:** Triển khai ngay **Seasonal-Adjusted Store-Stratified WMA ($k=3$, trọng số $w^* = [0.10, 0.35, 0.55]$)** làm mô hình tiêu chuẩn hằng ngày — giảm sai số **MAPE từ `32.15%` xuống `6.24%`** (`MAE = 23.48` đv, `RMSE = 42.23` đv, `Bias = +0.20`), đồng thời kích hoạt **Event-Driven Uplift (`1.62x–1.73x`)** trước Tết 7–10 ngày để xóa độ trễ ramp-up.
> 2. **Áp dụng Chiến lược Đặt hàng Tết 2 đợt (Two-Wave Staged PO) lấy Kịch bản Cơ sở (`Base Case +8%`) làm trục chính:** Chốt đặt chắc chắn **`11,887` đơn vị** (kèm `546` đơn vị Safety Stock tại CSL 95%, $L = 3$ ngày; vốn mua hàng **`352.33 triệu VNĐ`** cho nhóm 3 điểm bán mẫu) để tối thiểu hóa tổn thất xấu nhất (*Minimax Regret*: chỉ `5.34 triệu VNĐ` nếu lệch Bear vs `6.39 triệu VNĐ` nếu lệch Bull).
> 3. **Ký hạn mức Dự phòng Linh hoạt (Flexible Surge Option) `+1,522` đơn vị với Kho DC / Nhà cung cấp:** Tự động kích hoạt đợt bổ sung 2 (lên ngưỡng `Bull Case = 13,409` đv) ngay khi tốc độ tiêu thụ 3 ngày đầu Tuần 4 vượt `+12%` so với nền 2024 — giúp chặn đứng rủi ro mất **`29.03 triệu VNĐ` doanh thu** (và `6.39 triệu VNĐ` lãi gộp) mà không phải chôn trước **`80.74 triệu VNĐ` vốn lưu động** nếu sức mua suy yếu về `Bear Case`.

---

## TẦNG 2: TRỤ CỘT 1 — KIẾN TRÚC QUY TRÌNH DỰ BÁO 5 BƯỚC & KIỂM SOÁT DỮ LIỆU (NHIỆM VỤ 1)

### 2.1. Sơ đồ Quy trình 5 bước Dự báo Nhu cầu Bán lẻ WinCommerce

```mermaid
flowchart LR
    S1["Bước 1: Khảo sát chuỗi thời gian<br/>(EDA, Kiểm định liên tục, Làm sạch & Bù khuyết)"]
    S2["Bước 2: Phân tích cấu phần<br/>(Trend / Seasonality / Noise & Biến ngoại sinh)"]
    S3["Bước 3: Lựa chọn mô hình Baseline<br/>(Naive, SMA, SES, Store WMA & Seasonal WMA)"]
    S4["Bước 4: Đo lường sai số dự báo<br/>(Walk-Forward Split & MAE / RMSE / MAPE / Bias)"]
    S5["Bước 5: Quyết định Đặt hàng PO<br/>(Safety Stock, ROP, PO 2 đợt & Cảnh báo rủi ro)"]

    S1 -->|"Chuỗi sạch 0 NaN<br/>& bảo toàn đỉnh Tết"| S2
    S2 -->|"Chỉ số mùa vụ tuần/thứ,<br/>hệ số Tết & KM"| S3
    S3 -->|"Dự báo phân tầng<br/>theo cụm cửa hàng"| S4
    S4 -->|"Chọn Champion Model<br/>& tham số sai số σ"| S5
    S5 -.->|"Phản hồi thực bán POS<br/>& số SKU đứt hàng"| S1
```

### 2.2. Bảng Đặc tả Kỹ thuật 5 bước Dự báo & Quản trị Tồn kho

| Bước | Đầu vào (Input) | Kỹ thuật xử lý (Processing Techniques) | Đầu ra (Output) | Tác động quản trị tồn kho (Inventory Management Impact) |
| :--- | :--- | :--- | :--- | :--- |
| **Bước 1: Khảo sát chuỗi thời gian** | Dữ liệu POS thô (`wincommerce_pos_daily_demand.csv`), `DATA_DICTIONARY.md` (Control Totals), lịch vận hành & khuyến mãi. | - Kiểm định tính liên tục ngày, trùng lặp, giá trị âm, công thức kế toán (`units × price = revenue`) và logic vật lý (`inventory ≥ sold`).<br>- Nội suy tuyến tính theo thời gian phân tầng theo `(store_id, is_weekend, promotion_active, is_tet_peak)` cho các điểm khuyết.<br>- Phân tách lỗi nhập liệu (cách ly Quarantine) khỏi đỉnh Tết thật (13/13 điểm IQR cao thuộc `is_tet_peak=1` → giữ nguyên). | - Tệp sạch `outputs/wincommerce_pos_daily_demand_clean.csv` (**365 dòng, 0 NaN**).<br>- Báo cáo đối soát bắt buộc (`365 = 365 + 0`). | Loại bỏ sai lệch từ dữ liệu khuyết và bảo toàn trọn vẹn đỉnh nhu cầu Tết; ngăn việc làm phẳng đỉnh gây thiếu hàng nghiêm trọng vào mùa cao điểm. |
| **Bước 2: Phân tích cấu phần Trend / Seasonality / Noise** | Chuỗi sạch 365 ngày (`daily_units_sold`), cờ lịch (`is_weekend`, `is_tet_peak`), cờ thương mại (`promotion_active`, `store_cluster`). | - Phân rã nhân cổ điển ($Y_t = T_t \times S_t \times E_t$, chu kỳ 7 ngày) bằng trung bình trượt tâm 7 ngày (CMA-7).<br>- Tính chỉ số mùa vụ theo thứ trong tuần (`seasonal_dow_index`) và theo 52 tuần (`weekly_seasonal_index`).<br>- Định lượng hệ số nâng nhu cầu của cuối tuần, khuyến mãi và Tết. | - Chuỗi phân rã $T_t, S_t, E_t$.<br>- Bảng Weekly Seasonal Index 52 tuần (`outputs/task2_weekly_seasonal_index.csv`).<br>- Hệ số nâng nhu cầu theo cụm điểm bán. | Tách biệt rõ biến động quy luật (cuối tuần +32.27%, Tết +62.12%) khỏi nhiễu ngẫu nhiên, tránh hiệu ứng Roi da (Bullwhip Effect) khi điều độ đơn hàng. |
| **Bước 3: Lựa chọn mô hình Baseline** | Chuỗi sạch có gắn nhãn mùa vụ từ Bước 2; tách tập đánh giá theo đúng thứ tự thời gian. | - Thiết lập hệ đối chứng từ đơn giản đến phân tầng: Global Naive, Seasonal Naive ($t-7$), Global WMA, Store Naive, Store SMA, Store SES, Store WMA và **Seasonal-Adjusted Store WMA**.<br>- Tìm kiếm lưới (grid search bước `0.05`) trên tập trọng số tăng nghiêm ngặt $w_1 < w_2 < w_3$ để ưu tiên dữ liệu gần nhất. | - Bộ dự báo thực chứng cho từng mô hình trên cùng cửa sổ $n=356$ ngày (`outputs/task2_seasonal_wma_results.csv`).<br>- Bộ trọng số tối ưu $w^* = [0.10, 0.35, 0.55]$. | Thiết lập thước đo chuẩn minh bạch; tránh rủi ro vận hành mô hình "hộp đen" thiếu ổn định khi mô hình WMA hiệu chỉnh mùa vụ đã đạt sai số ~6%. |
| **Bước 4: Đo lường sai số MAE / RMSE / MAPE** | Chuỗi thực bán $y_t$ và dự báo $\hat{y}_t$ trên tập đối chứng chung ($n=356$), tách riêng giai đoạn Ngoài Tết và Cao điểm Tết. | - Đo lường đồng thời **MAE** (sai số tuyệt đối đơn vị), **RMSE** (phạt nặng sai số đỉnh Tết), **MAPE** (so sánh liên cụm), **Bias** (phát hiện dự báo thiếu/thừa hệ thống) và **Error Std**.<br>- Xếp hạng chọn mô hình vô địch (Champion Model) và xác định vùng suy giảm độ chính xác tại điểm gãy Tết. | - Bảng xếp hạng 9 mô hình (`outputs/task3_model_benchmarks.csv`).<br>- Bộ chuẩn KPI/SLA vận hành dự báo cho WinCommerce. | Trực tiếp tối ưu hóa quy mô Tồn kho An toàn: giảm RMSE giúp hạ vốn lưu động bị chôn; kiểm soát Bias ngăn thiếu hàng cục bộ vào Thứ 7–Chủ Nhật. |
| **Bước 5: Chuyển đổi dự báo thành Quyết định Đặt hàng PO** | Nhu cầu dự báo Tết, độ lệch chuẩn nhu cầu $\sigma_D$, tồn đầu kỳ $I_0$, Lead Time $L$, mức phục vụ CSL ($Z$-score), giá bán & biên lợi nhuận gộp. | - Mô phỏng 3 kịch bản What-If (`Bear +2%`, `Base +8%`, `Bull +20%`).<br>- Tính $SS = Z \cdot \sigma_D \cdot \sqrt{L}$, $\text{ROP} = \bar{D}\cdot L + SS$, $\text{PO} = \max(0, \hat{D} + SS - I_0)$.<br>- Xây dựng ma trận rủi ro tài chính chéo 3×3 (ứ đọng vốn & xả hàng vs mất doanh thu & lãi gộp) và chỉ số Critical Fractile. | - Bảng mô phỏng 3 kịch bản (`outputs/task4_whatif_scenarios.csv`), phân bổ cụm (`outputs/task4_cluster_po_allocation.csv`) và ma trận rủi ro (`outputs/task4_financial_risk_matrix.csv`).<br>- Lệnh đặt hàng PO 2 đợt kèm ngưỡng kích hoạt sớm. | Cân bằng trực tiếp giữa chi phí tài chính của tồn kho dư sau Tết và chi phí cơ hội do đứt hàng, bảo vệ biên lợi nhuận gộp toàn chuỗi trong 19 ngày vàng giáp Tết. |

### 2.3. Đối soát Chất lượng Dữ liệu Đầu vào (Bắt buộc)
- **Độ khớp Control Totals (`DATA_DICTIONARY.md`):** `360` ngày hợp lệ gốc với tổng sản lượng **`126,800` đơn vị** (khớp 100%).
- **Bù đắp 5 ngày khuyết (`2024-02-15`, `2024-04-22`, `2024-07-17`, `2024-09-17`, `2024-11-11`):** Nội suy phân tầng bổ sung **`1,729` đơn vị**, tất cả đều có tỷ số `inventory_units / daily_units_sold` nằm gọn trong biên vận hành chuẩn `[1.148, 1.650]` (`1.331–1.576`).
- **Phương trình đối soát:** **`365 (Gốc) = 365 (Sạch) + 0 (Cách ly)`** | **`0` giá trị NaN/Null** | Tổng sản lượng sạch 365 ngày = **`128,529` đơn vị** | Tổng doanh thu sạch = **`5,292,178,000` VNĐ** (sai lệch kế toán = `0.00 VNĐ`).

---

## TẦNG 3: TRỤ CỘT 2 — PHÂN TÍCH MÙA VỤ & MÔ HÌNH BASELINE WMA (NHIỆM VỤ 2)

### 3.1. Cấu phần Xu hướng – Mùa vụ – Nhiễu ($Y_t = T_t \times S_t \times E_t$)
- **Xu hướng ($T_t$):** Ổn định quanh mặt bằng **`340.91` đv/ngày** suốt 10.5 tháng ngoài Tết (biên độ `305.86–370.57`), bứt phá lên trung bình **`554.98` đv/ngày** và đạt đỉnh **`615.86` đv/ngày** trong cao điểm Tết.
- **Mùa vụ theo thứ trong tuần ($S_t$):**

| Thứ trong tuần | Thứ 2 (Mon) | Thứ 3 (Tue) | Thứ 4 (Wed) | Thứ 5 (Thu) | Thứ 6 (Fri) | **Thứ 7 (Sat)** | **Chủ Nhật (Sun)** |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Hệ số mùa vụ $S_{\text{dow}}$** | `0.9280` | `0.9045` *(Thấp nhất)* | `0.9166` | `0.9148` | `0.9130` | **`1.1972`** | **`1.2260`** *(Cao nhất)* |

### 3.2. Định lượng Hiệu ứng Cuối tuần & Tăng trưởng Cao điểm Giáp Tết
- **Cuối tuần (T7–CN) vs Ngày thường (T2–T6):**
  - Toàn năm: **`426.54`** vs **`322.49`** đv/ngày → **chênh lệch `+32.27%` (`1.3227x`)** *(ngoài Tết: **`+33.75%`**)*.
  - Theo cụm: `Urban_Supermarket` **`+33.76%`** (`582.97` vs `435.84`), `Residential_MiniMart` **`+33.41%`** (`388.91` vs `291.51`), `Suburban_Store` **`+28.03%`** (`306.66` vs `239.51`).
- **Cao điểm Giáp Tết vs Giai đoạn tiêu chuẩn:**
  - **3 tuần giáp Tết (W04–W06)** vs **49 tuần tiêu chuẩn 7 ngày:** `3,860.33` vs `2,381.20` đv/tuần → **Hệ số tăng trưởng `1.6212x` (`+62.12%`)**.
  - **2 tuần đỉnh Tết trọn vẹn (W04–W05, 7/7 ngày Tết):** `4,116.00` đv/tuần → **Hệ số tăng trưởng `1.7285x` (`+72.85%`)**.
  - **Cấp ngày (19 ngày `is_tet_peak=1` vs 346 ngày thường):** `574.84` vs `339.90` đv/ngày → **Hệ số tăng trưởng `1.6912x` (`+69.12%`)**.

### 3.3. Bảng Hệ số Mùa vụ theo Tuần (Weekly Seasonal Index — Trích yếu Quản trị)
*(Đầy đủ 53 dòng lưu tại `outputs/task2_weekly_seasonal_index.csv`)*

| Nhóm tuần | Mã tuần | Khoảng thời gian | Tổng sản lượng (đv) | TB ngày (đv) | Weekly Seasonal Index | TB SKU đứt hàng/ngày | Ghi chú vận hành |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **Đỉnh Tết #1** | **W04** | `2024-01-22` – `2024-01-28` | **4,252** | **607.43** | **1.7250** | **5.86** | 7/7 ngày Tết + KM; đỉnh đơn ngày `950` đv |
| **Đỉnh Tết #2** | **W05** | `2024-01-29` – `2024-02-04` | **3,980** | **568.57** | **1.6146** | **6.14** | Tuần có rủi ro cháy hàng cao nhất năm |
| **Cận Giao thừa** | **W06** | `2024-02-05` – `2024-02-11` | **3,349** | **478.43** | **1.3587** | **2.86** | 5/7 ngày Tết (kết thúc 09/02) |
| **Cao điểm thường #1** | W31 | `2024-07-29` – `2024-08-04` | 2,594 | 370.57 | 1.0524 | 2.14 | Tuần cao nhất ngoài Tết |
| **Cao điểm thường #2** | W49 | `2024-12-02` – `2024-12-08` | 2,579 | 368.43 | 1.0463 | 1.57 | Đầu mùa mua sắm cuối năm |
| **Cao điểm thường #3** | W52 | `2024-12-23` – `2024-12-29` | 2,571 | 367.29 | 1.0430 | 1.43 | Tuần Giáng sinh & cận Tết Dương lịch |
| **Biên tuần chuẩn** | 43 tuần khác | Xuyên suốt năm | 2,204 – 2,559 | 314.86 – 365.57 | `0.8941 – 1.0382` | 0.86 – 2.43 | Ổn định quanh `1.00 ± 0.06` |
| **Thấp điểm thường** | W36, W45, W51 | Tháng 9, 11, 12 | 2,179 – 2,195 | 311.29 – 313.57 | `0.8840 – 0.8905` | 0.86 – 1.71 | Vùng trũng thanh khoản ngắn |

### 3.4. Công thức Mô hình Baseline WMA Tối ưu
$$\hat{Y}_{s,t} = S_{\text{dow}(t)} \times \left( 0.10 \cdot \frac{Y_{s,t-3}}{S_{\text{dow}(t-3)}} + 0.35 \cdot \frac{Y_{s,t-2}}{S_{\text{dow}(t-2)}} + 0.55 \cdot \frac{Y_{s,t-1}}{S_{\text{dow}(t-1)}} \right)$$
Bộ trọng số $w^* = [0.10,\; 0.35,\; 0.55]$ ($\sum w_i = 1$) phân bổ **90% trọng số cho 2 chu kỳ gần nhất** (riêng chu kỳ sát nhất chiếm **55%**), giúp bám sát biến động ngắn hạn trong từng cụm cửa hàng mà không bị nhiễu chéo giữa các mô hình siêu thị/mini-mart.

---

## TẦNG 4: TRỤ CỘT 3 — CHUẨN SAI SỐ DỰ BÁO & XẾP HẠNG MÔ HÌNH (NHIỆM VỤ 3)

### 4.1. Bảng So sánh Hiệu năng 9 Mô hình Đối chứng (Cửa sổ chung $n = 356$ ngày)

| Hạng | Mô hình Dự báo | MAE (đv) | RMSE (đv) | MAPE (%) | Bias (`Actual - Pred`) | Độ lệch chuẩn sai số ($\sigma_e$) | Đánh giá quản trị |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **1** | **Seasonal-Adjusted Store WMA ($k=3$, `[0.10, 0.35, 0.55]`)** | **23.48** | **42.23** | **6.24%** | **+0.20** | **42.29** | **Champion Model** (Giảm 78.7% MAE vs Global WMA) |
| 2 | Seasonal-Adjusted Store SES ($\alpha = 0.55$) | 23.87 | 42.46 | 6.34% | +0.21 | 42.52 | Runner-up sát nút (dự phòng tốt) |
| 3 | Pure Store WMA ($k=3$, `[0.05, 0.45, 0.50]`) | 54.52 | 72.60 | 14.76% | +0.39 | 72.70 | Thiếu hiệu chỉnh cuối tuần (Bias T7-CN = `+76.47`) |
| 4 | Store SES ($\alpha = 0.50$) | 57.43 | 75.46 | 15.55% | +0.50 | 75.57 | Bị trễ ở cả cuối tuần & đỉnh Tết |
| 5 | Store SMA ($k=3$, trọng số đều) | 57.46 | 76.39 | 15.57% | +0.45 | 76.50 | Chậm thích nghi hơn WMA |
| 6 | Store Naive ($Y_{s,t-1}$) | 70.42 | 92.71 | 19.24% | +0.37 | 92.84 | Nhiễu mạnh theo ngày gần nhất |
| 7 | Global Daily WMA ($k=4$, `[0.10, 0.20, 0.30, 0.40]`) | 110.24 | 133.36 | 32.15% | +0.44 | 133.55 | Sai lệch nặng do trộn lẫn 3 cụm cửa hàng |
| 8 | Seasonal Naive toàn chuỗi ($Y_{t-7}$) | 148.55 | 173.81 | 40.44% | +0.53 | 174.05 | Không phù hợp chuỗi xoay vòng cửa hàng |
| 9 | Global Naive ($Y_{t-1}$) | 149.75 | 177.10 | 41.54% | +0.09 | 177.35 | Mốc sàn tham chiếu thấp nhất |

### 4.2. Phân tách Sai số theo Chế độ & Chuẩn KPI Vận hành (Forecasting SLA)
- **Giai đoạn Ngoài Tết ($n = 337$ ngày):** Mô hình vô địch đạt **`MAE = 21.03` đv**, **`RMSE = 35.71` đv**, **`MAPE = 5.92%`**, `Bias = -2.72` đv (xuất sắc cho chuỗi bán lẻ FMCG cấp cửa hàng, vượt chuẩn ngành `< 10%`).
- **Giai đoạn Cao điểm Tết ($n = 19$ ngày):** Sai số mở rộng lên **`MAE = 66.88` đv**, **`RMSE = 103.94` đv**, **`MAPE = 11.97%`**, **`Bias = +51.95` đv** do độ trễ ở 3–4 ngày đầu bước vào cao điểm (`2024-01-22` → `2024-01-25`, dự báo thiếu `+179` đến `+279` đv/ngày).
- **Chuẩn SLA đề xuất cho vận hành WinCommerce:**
  - *Tuần tiêu chuẩn:* `MAPE ≤ 8.0%`, `|Bias| ≤ 3%`.
  - *Tuần cao điểm Tết / Lễ lớn:* `MAPE ≤ 12.0%`, kích hoạt **Event-Driven Uplift** trước 7–10 ngày và bù bằng **Tồn kho An toàn (Safety Stock)** được tính toán ở Tầng 5.

---

## TẦNG 5: TRỤ CỘT 4 — MÔ PHỎNG KỊCH BẢN WHAT-IF TẾT & QUẢN TRỊ RỦI RO TÀI CHÍNH (NHIỆM VỤ 4)

### 5.1. Cơ sở Tham số Thực chứng & Công thức Định lượng
Toàn bộ tham số đầu vào được trích xuất trực tiếp bằng Python (`outputs/task4_whatif_simulation.py`) từ 19 ngày cao điểm Tết 2024 (`is_tet_peak = 1`, `2024-01-22` → `2024-02-09`):
- **Nền sản lượng Baseline ($D_0$):** **`10,922` đơn vị** (TB `574.84` đv/ngày), đơn giá áp dụng dịp Tết **`38,000` VNĐ/đv**, doanh thu Baseline = **`415,036,000` VNĐ**.
- **Độ lệch chuẩn nhu cầu ngày nền ($\sigma_{D,0}$):** **`177.51` đv/ngày** (hệ số biến thiên $CV = 30.88\%$; nhân tỷ lệ theo hệ số tăng trưởng $g$ ở từng kịch bản).
- **Tồn kho đầu kỳ trước Tết ($I_{\text{opening}}$):** **`455` đơn vị** (tồn kho cuối ngày còn lại của 3 điểm bán trước khi bước vào ngày `2024-01-22`: `WMT_HN_01 = 149`, `WMP_HCM_02 = 166`, `WMT_DN_03 = 140`).
- **Lead Time cung ứng dịp Tết ($L$):** **`3` ngày** (tăng từ 1–2 ngày thường lên 3 ngày do ùn tắc kho trung tâm DC và vận tải cận Tết).
- **Tham số tài chính (chuẩn bán lẻ hiện đại Việt Nam):** Biên lợi nhuận gộp `GM = 22%` → Giá vốn `COGS = 29,640` VNĐ/đv, Lãi gộp mất đi khi cháy hàng $C_u = 8,360$ VNĐ/đv; Chi phí lưu kho & chiết khấu xả hàng/hao hụt sau Tết $C_o = 15\% \times \text{COGS} = 4,446$ VNĐ/đv.
- **Công thức Tồn kho An toàn, Điểm đặt hàng lại và Lượng đặt hàng PO:**
  $$SS = Z_{\text{CSL}} \times (\sigma_{D,0} \cdot g) \times \sqrt{L}, \qquad \text{ROP} = \bar{D}_{\text{scenario}} \cdot L + SS, \qquad \text{PO} = \max\Big(0,\; \hat{D}_{19\text{d}} + SS - I_{\text{opening}}\Big)$$

### 5.2. Bảng Mô phỏng 3 Kịch bản What-If Cao điểm Tết (19 ngày — Tổng 3 điểm bán đại diện)

| Chỉ tiêu định lượng | Kịch bản Thận trọng (`Bear Case +2%`) | **Kịch bản Cơ sở (`Base Case +8%`)** | Kịch bản Tích cực (`Bull Case +20%`) |
| :--- | :---: | :---: | :---: |
| Mức tăng trưởng so với Baseline (`10,922` đv) | `+2.0%` | **`+8.0%`** | `+20.0%` |
| Mức độ phục vụ mục tiêu (CSL) / Hệ số $Z$-score | `90%` / `Z = 1.2816` | **`95%` / `Z = 1.6449`** | `98%` / `Z = 2.0537` |
| Lead Time cung ứng DC ($L$) | `3` ngày | **`3` ngày** | `3` ngày |
| **Sản lượng dự báo 19 ngày ($\hat{D}_{19\text{d}}$)** | **11,140 đv** *(586.32 đv/ngày)* | **11,796 đv** *(620.84 đv/ngày)* | **13,106 đv** *(689.79 đv/ngày)* |
| Độ lệch chuẩn nhu cầu ngày ($\sigma_D$) | 181.06 đv/ngày | **191.71 đv/ngày** | 213.01 đv/ngày |
| **Doanh thu ước tính (`@38,000 VNĐ`)** | **423,320,000 VNĐ** | **448,248,000 VNĐ** | **498,028,000 VNĐ** |
| **Tồn kho An toàn ($SS = Z \cdot \sigma_D \cdot \sqrt{3}$)** | **402 đv** *(Vốn SS: 11.92 tr)* | **546 đv** *(Vốn SS: 16.18 tr)* | **758 đv** *(Vốn SS: 22.47 tr)* |
| Điểm đặt hàng lại ($\text{ROP}$ chu kỳ 3 ngày) | 2,161 đv | **2,409 đv** | 2,827 đv |
| Tồn kho đầu kỳ trước Tết ($I_{\text{opening}}$) | 455 đv | **455 đv** | 455 đv |
| **Khuyến nghị lượng đặt hàng (PO)** | **11,087 đv** | **11,887 đv** | **13,409 đv** |
| Tổng ngân sách nhập hàng PO (`@29,640 VNĐ`) | 328,618,680 VNĐ | **352,330,680 VNĐ** | 397,442,760 VNĐ |

### 5.3. Phân bổ Tồn kho An toàn & Lượng Đặt hàng PO theo Cụm Cửa hàng
*(Tính riêng theo độ lệch chuẩn thực chứng $\sigma_{D,s}$ và tồn đầu kỳ của từng điểm bán; đầy đủ tại `outputs/task4_cluster_po_allocation.csv`)*

| Điểm bán / Cụm | Tồn đầu kỳ | Bear (`+2%`): Dự báo / SS / **PO** | **Base (`+8%`): Dự báo / SS / PO** | Bull (`+20%`): Dự báo / SS / **PO** |
| :--- | :---: | :---: | :---: | :---: |
| `WMT_HN_01` (`Urban_Supermarket`) | 149 đv | 5,552 / 221 / **5,624 đv** | **5,878 / 300 / 6,029 đv** | 6,532 / 417 / **6,800 đv** |
| `WMP_HCM_02` (`Residential_MiniMart`) | 166 đv | 3,073 / 146 / **3,053 đv** | **3,254 / 198 / 3,286 đv** | 3,616 / 275 / **3,725 đv** |
| `WMT_DN_03` (`Suburban_Store`) | 140 đv | 2,515 / 95 / **2,470 đv** | **2,663 / 129 / 2,652 đv** | 2,959 / 179 / **2,998 đv** |

> *Ghi chú Risk Pooling:* Tổng Safety Stock khi dự trữ riêng lẻ ở 3 điểm bán (`Base = 627` đv) cao hơn **+14.8%** so với mức tồn kho an toàn hợp nhất tại kho DC (`546` đv). Điều này chứng minh hiệu quả **Risk Pooling**: WinCommerce nên giữ khoảng 30%–40% phần đệm Safety Stock tập trung tại kho DC vùng để điều phối linh hoạt sang điểm bán tăng tốc nhanh nhất thay vì đẩy 100% xuống kệ ngay từ đầu.

### 5.4. Ma trận Rủi ro Tài chính Chéo (3×3) & Cảnh báo Rủi ro Bất đối xứng

| Phương án Đặt hàng (PO) | Nhu cầu thực tế | Tồn dư sau Tết (đv) | Thiếu hàng / Cháy hàng (đv) | Vốn lưu động ứ đọng (VNĐ) | Chi phí lưu kho & xả hàng (VNĐ) | Doanh thu mất mát (VNĐ) | Lãi gộp mất trực tiếp (VNĐ) | **Tổng tổn thất lệch dự báo (VNĐ)** |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Đặt Bear PO** (`11,087`) | Thực tế Bear (`11,140`) | 402 | 0 | 11,915,280 | 1,787,292 | 0 | 0 | 1,787,292 |
| **Đặt Bear PO** (`11,087`) | Thực tế Base (`11,796`) | 0 | 254 | 0 | 0 | 9,652,000 | 2,123,440 | 2,123,440 |
| **Đặt Bear PO** (`11,087`) | **Thực tế Bull (`13,106`)** | 0 | **1,564** | 0 | 0 | **59,432,000** | **13,075,040** | **13,075,040** *(Rủi ro cực đại)* |
| **Đặt Base PO** (`11,887`) | **Thực tế Bear (`11,140`)** | **1,202** | 0 | **35,627,280** | **5,344,092** | 0 | 0 | **5,344,092** |
| **Đặt Base PO** (`11,887`) | Thực tế Base (`11,796`) | 546 | 0 | 16,183,440 | 2,427,516 | 0 | 0 | 2,427,516 |
| **Đặt Base PO** (`11,887`) | **Thực tế Bull (`13,106`)** | 0 | **764** | 0 | 0 | **29,032,000** | **6,387,040** | **6,387,040** |
| **Đặt Bull PO** (`13,409`) | **Thực tế Bear (`11,140`)** | **2,724** | 0 | **80,739,360** | **12,110,904** | 0 | 0 | **12,110,904** *(Rủi ro cực đại)* |
| **Đặt Bull PO** (`13,409`) | Thực tế Base (`11,796`) | 2,068 | 0 | 61,295,520 | 9,194,328 | 0 | 0 | 9,194,328 |
| **Đặt Bull PO** (`13,409`) | Thực tế Bull (`13,106`) | 758 | 0 | 22,467,120 | 3,370,068 | 0 | 0 | 3,370,068 |

#### Cảnh báo Rủi ro Tài chính Trọng yếu
1. **Rủi ro tài chính bất đối xứng (Newsvendor Critical Fractile = `65.3%`):** Mỗi đơn vị cháy hàng dịp Tết làm mất **`8,360` VNĐ** lãi gộp trực tiếp (chưa tính mất giỏ hàng liên đới), cao gấp **1.88 lần** chi phí lưu kho/giảm giá xả hàng của một đơn vị tồn dư (**`4,446` VNĐ**). Do đó, đặt hàng quá thận trọng theo `Bear Case` là phương án rủi ro nhất (có thể mất tới **`59.43 triệu VNĐ`** doanh thu / **`13.08 triệu VNĐ`** lãi gộp chỉ trên 3 điểm bán — tương đương gần **800 triệu VNĐ** doanh thu nếu nhân rộng trên cụm 40 cửa hàng WinMart+).
2. **Rủi ro ứ đọng vốn khi đặt theo `Base PO = 11,887` đv mà lệch sang `Bear Case`:** Phát sinh **`1,202` đv tồn dư**, gây **ứ đọng `35.63 triệu VNĐ` vốn lưu động** và tốn khoảng **`5.34 triệu VNĐ`** chi phí lưu kho/chiết khấu xả hàng sau Tết. Rủi ro này vẫn thấp hơn 2.3 lần so với việc mạo hiểm đặt `Bull PO` ngay từ đầu (`80.74 triệu VNĐ` vốn chôn / `12.11 triệu VNĐ` tổn thất).
3. **Cơ chế Kiểm soát Đứt hàng & Tồn dư bằng Đặt hàng 2 đợt (Two-Wave Trigger):**
   - **Đợt 1 (T-10 ngày trước W04):** Phát lệnh chắc chắn **`Base PO = 11,887` đv** (phân bổ ưu tiên `Urban_Supermarket` 50%, `Residential_MiniMart` 28%, `Suburban_Store` 22%) và giữ 35% Safety Stock tại kho DC vùng.
   - **Điểm kiểm soát sớm (Ngày 3 của W04):**
     - Nếu doanh số lũy kế 3 ngày đầu W04 tăng **> `+12%`** so với cùng kỳ 2024 → **Kích hoạt ngay Surge Option `+1,522` đv** (chặn đứng nguy cơ mất `29.03 triệu VNĐ` doanh thu của kịch bản Bull).
     - Nếu doanh số lũy kế 3 ngày đầu W04 tăng **< `+4%`** → **Hãm nhịp giao hàng đợt 2 & kích hoạt sớm chương trình Combo/Khuyến mãi kích cầu từ W05** để giải phóng trước nhóm `1,202` đv có nguy cơ tồn dư sau Tết.

---

## PHỤ LỤC: DANH MỤC MÃ NGUỒN & TỆP KẾT QUẢ KIỂM CHỨNG

| Hạng mục | Đường dẫn tệp | Mô tả nội dung |
| :--- | :--- | :--- |
| Mã nguồn Nhiệm vụ 1 | `outputs/task1_eda_cleaning.py` | Kiểm tra chất lượng, nội suy phân tầng, đối soát `365 = 365 + 0` |
| Dữ liệu sạch chuẩn | `outputs/wincommerce_pos_daily_demand_clean.csv` | 365 dòng, 11 cột, 0 NaN/Null, tổng `128,529` đv |
| Mã nguồn Nhiệm vụ 2 | `outputs/task2_seasonality_wma.py` | Phân rã chuỗi, tính Seasonal Index tuần/thứ & tối ưu WMA |
| Kết quả dự báo WMA | `outputs/task2_seasonal_wma_results.csv` | 365 dòng kèm $T_t, S_t, E_t$ và 3 biến thể dự báo WMA |
| Bảng mùa vụ 52 tuần | `outputs/task2_weekly_seasonal_index.csv` | Weekly Seasonal Index đầy đủ W01–W53 kèm `mean_stockout_sku` |
| Mã nguồn Nhiệm vụ 3–4 | `outputs/task4_whatif_simulation.py` | Xếp hạng 9 mô hình, mô phỏng What-If 3 kịch bản & rủi ro 3×3 |
| Chuẩn sai số mô hình | `outputs/task3_model_benchmarks.csv` | Bảng MAE, RMSE, MAPE, Bias của 9 mô hình trên $n=356$ ngày |
| Mô phỏng What-If Tết | `outputs/task4_whatif_scenarios.csv` | Sản lượng, doanh thu, Safety Stock, ROP, PO 3 kịch bản |
| Ma trận rủi ro tài chính | `outputs/task4_financial_risk_matrix.csv` | Ma trận chéo 3×3 vốn ứ đọng, xả hàng, mất doanh thu & lãi gộp |
| Phân bổ PO theo cụm | `outputs/task4_cluster_po_allocation.csv` | Kế hoạch PO & Safety Stock chi tiết từng cửa hàng/cụm |
