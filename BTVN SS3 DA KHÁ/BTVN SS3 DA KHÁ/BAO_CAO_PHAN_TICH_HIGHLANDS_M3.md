# BÁO CÁO PHÂN TÍCH DỮ LIỆU VẬN HÀNH POS & THỜI TIẾT — HIGHLANDS COFFEE

- **Học phần:** DA301 — Kỹ năng phân tích dữ liệu cùng AI Agent (Session 03 — Module 3)
- **Đơn vị nghiên cứu:** Chuỗi cửa hàng Highlands Coffee (Công ty CP Quốc tế Giao Khát Vọng)
- **Phạm vi dữ liệu:** Tháng 10/2024 (`2024-10-01` đến `2024-10-31`) | 20 cửa hàng (`HL_001`–`HL_020`) tại 3 miền Bắc – Trung – Nam
- **Góc nhìn phân tích:** Quản trị Kinh doanh số (Digital Business Management) & Tối ưu hóa vận hành F&B đa kênh
- **Công cụ thực thi:** Python (`pandas`, `numpy`, `scipy.stats`, `matplotlib`, `seaborn`) — 100% số liệu tính toán trực tiếp từ mã nguồn kiểm chứng

---

## PHẦN 1: TÓM TẮT PHƯƠNG PHÁP LUẬN & KẾT QUẢ ĐỐI SOÁT SỐ LIỆU

### 1.1. Quy trình xử lý dữ liệu & Quy tắc gộp bảng POS – Thời tiết

Toàn bộ quy trình phân tích được thiết kế theo chuẩn kiểm toán dữ liệu (Data Audit) và tái lập được 100% qua 3 script Python: `step1_data_audit.py`, `step2_merge_and_correlation.py` và `step3_visualizations.py`.

1. **Tiền kiểm tra chất lượng dữ liệu (Data Audit):**
   - **Tệp POS (`highlands_store_orders.csv`):** `480 dòng × 11 cột`. Không có giá trị thiếu (`0` null), không có bản ghi trùng lặp (`0` duplicate, `480` mã `order_id` duy nhất), `480/480` dòng khớp định dạng `YYYY-MM-DD HH:MM:SS`, `480/480` dòng thỏa công thức `total_amount_vnd == quantity * unit_price_vnd`, và bảng giá niêm yết theo `(drink_name, size)` nhất quán 100%.
   - **Tệp Thời tiết (`highlands_daily_weather.csv`):** `93 dòng × 7 cột` (31 ngày × 3 miền). Không có giá trị thiếu (`0` null), không trùng khóa `(record_date, region)`, định dạng ngày `YYYY-MM-DD` khớp 100% và cột `is_weekend` khớp 100% lịch thực tế tháng 10/2024.
   - **Xử lý ngoại lai (Outliers):** Các điểm vượt ngưỡng thống kê 1.5×IQR như đơn nhóm `4 ly` (16 đơn, tối đa `260,000 VNĐ`), ngày rét đầu mùa Miền Bắc (`18.2°C`), nắng nóng Miền Nam (`34.3°C`) hay mưa bão cực đoan Miền Trung (`45.1 mm` ngày `2024-10-30`, kéo `peak_footfall_index` xuống `48.1`) đều là tín hiệu nghiệp vụ thật → **giữ nguyên toàn bộ để phản ánh đúng thực tế vận hành**.

2. **Quy tắc chuẩn hóa khóa & Gộp bảng (Merge):**
   - **Chuẩn hóa khóa thời gian:** Trích `date` (`YYYY-MM-DD`) từ `order_timestamp` để khớp `1:1` với `record_date` (phủ trọn 31/31 ngày của tháng 10/2024).
   - **Quy tắc ánh xạ `store_id → region`:** Do tệp `DATA_DICTIONARY.md` chỉ liệt kê dải cửa hàng `HL_001`–`HL_020`, quy tắc phân miền cân đối được áp dụng thống nhất:
     - **Miền Bắc (`Mien Bac`):** `HL_001` – `HL_007` (**7 quán** | 168 đơn | 230 ly | `10,172,000 VNĐ`)
     - **Miền Trung (`Mien Trung`):** `HL_008` – `HL_013` (**6 quán** | 131 đơn | 186 ly | `8,314,000 VNĐ`)
     - **Miền Nam (`Mien Nam`):** `HL_014` – `HL_020` (**7 quán** | 181 đơn | 265 ly | `11,397,000 VNĐ`)
   - **Tổng hợp & Nối bảng:** Dữ liệu POS được tổng hợp về cấp độ `[date, region]` (gồm `daily_revenue`, `daily_cups`, `daily_orders`, `daily_aov`, doanh thu/sản lượng và tỷ trọng cho từng nhóm `Freeze`, `Tea`, `Traditional Coffee`, `Bakery`) rồi thực hiện phép nối với `highlands_daily_weather.csv` theo khóa `[date, region]`.
   - **Kiểm chứng sau merge:** Cả `Left Join` và `Inner Join` đều trả về đúng **93/93 dòng `[Ngày - Miền]`** (`both = 93`, `left_only = 0`, `right_only = 0`, `0` ô Null), không thất thoát bất kỳ đơn hàng hay đồng doanh thu nào. Dữ liệu tổng hợp sạch được xuất ra `highlands_merged_clean_data.csv` và `highlands_merged_clean_data.xlsx` (`93 dòng × 31 cột`).

---

### 1.2. Bảng đối soát Control Totals (Khớp 100% số liệu gốc)

| Chỉ số đối soát (Control Totals) | Dữ liệu gốc (`DATA_DICTIONARY.md`) | Kết quả Python trước Merge | Kết quả Python sau Merge (93 dòng) | Sai lệch |
| :--- | :---: | :---: | :---: | :---: |
| **Tổng số đơn hàng** (`order_id` duy nhất) | 480 đơn | 480 đơn | 480 đơn | **0** |
| **Tổng doanh thu** (`SUM(total_amount_vnd)`) | 29,883,000 VNĐ | 29,883,000 VNĐ | 29,883,000 VNĐ | **0** |
| **Tổng số ly bán ra** (`SUM(quantity)`) | 681 ly | 681 ly | 681 ly | **0** |
| **Giá trị đơn hàng trung bình (AOV)** | 62,256 VNĐ | 62,256.25 VNĐ *(62,256)* | 62,256.25 VNĐ *(62,256)* | **0** |
| **Nhiệt độ TB — Miền Bắc** (`n = 31`) | 24.3°C | 24.33°C *(24.3°C)* | 24.33°C *(24.3°C)* | **0** |
| **Nhiệt độ TB — Miền Trung** (`n = 31`) | 26.7°C | 26.74°C *(26.7°C)* | 26.74°C *(26.7°C)* | **0** |
| **Nhiệt độ TB — Miền Nam** (`n = 31`) | 28.7°C | 28.72°C *(28.7°C)* | 28.72°C *(28.7°C)* | **0** |

> **Lưu ý hạ tầng số từ dữ liệu POS:** Tỷ lệ thanh toán không tiền mặt (Cashless: `ZaloPay`, `VNPay_QR`, `Momo`, `Credit_Card`) đạt **81.88%** (`393/480` đơn) và tỷ lệ đơn hàng từ khách hàng thành viên định danh (`Bronze`–`Diamond`) đạt **74.79%** (`359/480` đơn). Đây là nền tảng thuận lợi để triển khai ngay các giải pháp CRM/App và O2O ở Phần 3.

---

### 1.3. Tổng hợp kết quả Kiểm định tương quan Pearson ($r$, $p$-value) & Dẫn chiếu biểu đồ

Toàn bộ kiểm định được thực thi bằng `scipy.stats.pearsonr` ở mức ý nghĩa $\alpha = 0.05$ (`*` $p<0.05$, `**` $p<0.01$, `***` $p<0.001$, `ns`: không có ý nghĩa thống kê).

| Phạm vi kiểm định | Cặp biến (`X` vs `Y`) | Cỡ mẫu ($n$) | Pearson $r$ | $p$-value | Mức ý nghĩa | Biểu đồ dẫn chiếu |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **Tổng thể** | `rainfall_mm` vs `peak_footfall_index` | 93 | **-0.8326** | **0.000000** | `***` (Rất mạnh) | `charts/chart_3_rainfall_footfall_impact.png` |
| **Tổng thể** | `is_weekend` vs `peak_footfall_index` | 93 | **+0.4617** | **0.000003** | `***` (Trung bình) | — |
| **Tổng thể** | `is_weekend` vs `daily_orders` | 93 | **+0.2605** | **0.0117** | `*` (Yếu–dương) | — |
| **Tổng thể** | `avg_temperature_c` vs `daily_revenue` | 93 | -0.1185 | 0.2580 | `ns` | `charts/chart_1_temp_vs_revenue_regression.png` |
| **Tổng thể** | `avg_temperature_c` vs `daily_cups` | 93 | -0.1174 | 0.2624 | `ns` | `charts/chart_1_temp_vs_revenue_regression.png` |
| **Tổng thể** | `rainfall_mm` vs `daily_revenue` | 93 | +0.0029 | 0.9781 | `ns` | `charts/chart_3_rainfall_footfall_impact.png` |
| **Nhóm món** | `avg_temperature_c` vs `rev_share_freeze_pct` | 93 | **+0.2289** | **0.0273** | `*` (Dương) | `charts/chart_2_product_mix_by_temp.png` |
| **Nhóm món** | `avg_temperature_c` vs `rev_share_tea_pct` | 93 | **-0.2691** | **0.0091** | `**` (Âm) | `charts/chart_2_product_mix_by_temp.png` |
| **Nhóm món** | `avg_temperature_c` vs `rev_tea` / `cups_tea` | 93 | **-0.2449 / -0.2393** | **0.0180 / 0.0209** | `*` (Âm) | `charts/chart_2_product_mix_by_temp.png` |
| **Nhóm món** | `avg_temperature_c` vs `rev_traditional_coffee` | 93 | -0.0383 | 0.7154 | `ns` (Ổn định) | `charts/chart_2_product_mix_by_temp.png` |
| **Theo miền** | **Miền Nam:** `avg_temperature_c` vs `daily_revenue` | 31 | **-0.4863** | **0.0055** | `**` (Trung bình–âm) | `charts/chart_1_temp_vs_revenue_regression.png` |
| **Theo miền** | **Miền Trung:** `rainfall_mm` vs `peak_footfall_index` | 31 | **-0.9187** | **0.000000** | `***` (Cực mạnh) | `charts/chart_3_rainfall_footfall_impact.png` |
| **Theo miền** | **Miền Bắc:** `avg_temperature_c` vs `rev_tea` | 31 | **-0.3714** | **0.0397** | `*` (Trung bình–âm) | `charts/chart_2_product_mix_by_temp.png` |

**Hệ thống 3 biểu đồ trực quan hóa (300 DPI) đã xuất tại thư mục `charts/`:**

1. **Biểu đồ 1 — Tương quan Nhiệt độ & Doanh thu ngày theo 3 miền:**
   ![Tương quan Nhiệt độ và Doanh thu ngày theo 3 miền](charts/chart_1_temp_vs_revenue_regression.png)

2. **Biểu đồ 2 — Dịch chuyển cơ cấu Nhóm sản phẩm theo Nhiệt độ:**
   ![Dịch chuyển cơ cấu nhóm sản phẩm theo nhiệt độ](charts/chart_2_product_mix_by_temp.png)

3. **Biểu đồ 3 — Tác động của Lượng mưa đến Lưu lượng khách (Footfall) & Doanh thu:**
   ![Tác động của lượng mưa đến lưu lượng khách và doanh thu](charts/chart_3_rainfall_footfall_impact.png)

---

## PHẦN 2: NHẬN ĐỊNH CHUYÊN SÂU (DATA-DRIVEN INSIGHTS)

### Insight 1: Nhiệt độ không làm tăng tuyến tính tổng doanh thu, nhưng gây "đảo chiều cơ cấu sản phẩm" mạnh mẽ — `Freeze` dẫn dắt khi trời nóng, `Traditional Coffee` giữ vai trò trụ cột ổn định

- **Nghịch lý tổng doanh thu và dịch chuyển tỷ trọng (`product mix`):** Ở cấp tổng thể ($n = 93$), nhiệt độ không tương quan tuyến tính có ý nghĩa với tổng doanh thu ngày ($r = -0.1185, p = 0.2580$). Tuy nhiên, khi bóc tách theo nhóm món, **tỷ trọng doanh thu `Freeze` tăng có ý nghĩa thống kê theo nhiệt độ ($r = +0.2289, p = 0.0273^*$)** và tăng đều qua cả 4 dải nhiệt:
  - Dưới `24°C` ($n=16$): Freeze chiếm **30.85%** doanh thu (22.66% sản lượng ly) | Tea chiếm **41.31%**.
  - `24–28°C` ($n=47$): Freeze chiếm **34.53%** (27.04% ly) | Tea chiếm **35.45%**.
  - `28–30°C` ($n=27$): Freeze vọt lên **40.01%** (29.55% ly) | Tea giảm còn **23.02%**.
  - Trên `30°C` ($n=3$): Freeze đạt đỉnh **47.95%** doanh thu (**+17.10 đpt** so với dưới `24°C`; **+12.69 đpt** so với mức `<= 30°C`) và **36.36%** sản lượng ly; doanh thu bình quân ngày-miền của Freeze đạt `156,000 VNĐ` (**+37.74%** so với nhóm `<= 30°C` là `113,256 VNĐ`).
- **Động lực biên doanh thu vượt trội của cặp `Freeze` + `Tea`:**
  - `Freeze` có đơn giá niêm yết bình quân cao nhất chuỗi (**`57,459 VNĐ/ly`**, AOV đơn Freeze đạt **`78,970 VNĐ`**), cao hơn **+61.8%** so với `Traditional Coffee` (`35,515 VNĐ/ly`) và **+19.7%** so với `Tea` (`48,014 VNĐ/ly`). Nhờ vậy, dù chỉ chiếm **27.17%** sản lượng (`185/681 ly`), `Freeze` đóng góp tới **35.68% tổng doanh thu** (`10,661,000 VNĐ`).
  - `Tea` dẫn đầu về sản lượng (**30.40%**, `207/681 ly`) và đóng góp **33.19% doanh thu** (`9,919,000 VNĐ`). Điểm phát hiện phản trực giác đáng chú ý: trong mẫu tháng 10/2024, doanh thu và tỷ trọng `Tea` tương quan nghịch với nhiệt độ (`rev_tea`: $r = -0.2449, p = 0.0180^*$; `rev_share_tea_pct`: $r = -0.2691, p = 0.0091^{**}$). Nguyên nhân đến từ **hiệu ứng thay thế sản phẩm khi trời nóng vượt `28°C`** (khách chuyển từ Trà thanh mát sang Đá xay `Freeze` giải nhiệt mạnh hơn, khiến tỷ trọng Trà rơi `-13.21 đpt` ở ngưỡng `>28°C`) kết hợp đặc thù thị hiếu vùng miền (Miền Trung mát hơn nhưng tiêu thụ Trà rất cao).
- **`Traditional Coffee` là "mỏ neo" ổn định (weather-inelastic):** Cả doanh thu ($r = -0.0383, p = 0.7154$), sản lượng ($r = -0.0410, p = 0.6963$) và tỷ trọng ($r = +0.0583, p = 0.5789$) đều gần như không biến động theo nhiệt độ hay lượng mưa. Đây là dòng sản phẩm thói quen (habitual caffeine demand), đảm bảo dòng tiền nền quanh năm cho chuỗi.

---

### Insight 2: Phân hóa rõ nét hành vi tiêu dùng theo đặc thù khí hậu 3 miền Bắc – Trung – Nam

Phân tích tách riêng từng miền ($n = 31$ ngày/miền) cho thấy áp dụng một chính sách bán hàng đồng nhất toàn quốc sẽ gây lãng phí lớn:

- **Miền Nam (7 quán — Nền nhiệt cao nhất `28.72°C`, hiệu suất doanh thu cao nhất `52,521 VNĐ/quán/ngày`):**
  - Là **miền duy nhất** ghi nhận tương quan nghịch có ý nghĩa thống kê cao giữa nhiệt độ với tổng doanh thu ($r = -0.4863, p = 0.0055^{**}$) và tổng số ly ($r = -0.4866, p = 0.0055^{**}$). Khi nền nhiệt vốn đã cao tiếp tục tăng lên trên `29–34°C`, khách hàng Miền Nam có xu hướng ngại di chuyển ra quán hơn.
  - Cơ cấu tiêu dùng nghiêng mạnh về **`Freeze` (38.40% doanh thu — cao nhất 3 miền)** và **`Bakery` (19.61% — cao gần gấp đôi Miền Bắc/Trung)**, trong khi `Tea` chỉ chiếm `24.90%`.
- **Miền Trung (6 quán — Mưa nhiều nhất `11.05 mm/ngày`, Footfall TB thấp nhất `91.98`, DT/quán thấp nhất `44,699 VNĐ/quán/ngày`):**
  - Chịu tổn thương nặng nề nhất bởi thời tiết mưa bão tháng 10: tương quan giữa lượng mưa và lưu lượng khách lên tới **$r = -0.9187$ ($p < 0.001^{***}$)** — giải thích hơn **84.4%** ($R^2 = 0.844$) biến thiên của `peak_footfall_index`.
  - Thị hiếu đặc trưng khác biệt: **`Tea` áp đảo hoàn toàn với 44.01% doanh thu**, trong khi `Freeze` chỉ đạt `29.53%` (thấp nhất 3 miền). Nhiệt độ cao tại Miền Trung cũng làm giảm doanh thu `Bakery` ($r = -0.4270, p = 0.0166^*$).
- **Miền Bắc (7 quán — Mát nhất `24.33°C`, biên độ nhiệt rộng nhất `18.2–29.3°C`, `Std = 2.99°C`):**
  - Cơ cấu cân bằng giữa `Freeze` (`37.64%`) và `Tea` (`33.64%`), nhưng **`Tea` đặc biệt nhạy cảm với nhiệt độ ($r = -0.3714, p = 0.0397^*$)** — tăng mạnh trong những đợt se lạnh giao mùa thu/đông (`< 24°C`).

---

### Insight 3: Rủi ro sụt giảm lưu lượng khách vật lý (`peak_footfall_index`) cực mạnh khi mưa lớn — nhưng mở ra cơ hội bảo vệ doanh thu qua O2O & khung giờ thấp điểm

- **Tác động trực diện của mưa lên cửa hàng vật lý:** Lượng mưa là yếu tố thời tiết tác động mạnh nhất và chắc chắn nhất trong toàn bộ tập dữ liệu ($r = -0.8326, p < 0.001^{***}$ ở cấp toàn quốc; đồng nhất ở cả 3 miền với Bắc $r = -0.6843^{***}$, Nam $r = -0.6849^{***}$, Trung $r = -0.9187^{***}$).
  - So với ngày nắng (`Sunny`, TB `0.0 mm`, `Footfall = 104.52`), ngày có mưa (`Rainy`, TB `20.53 mm`) khiến `peak_footfall_index` rơi xuống **`81.80` (giảm `-21.74%`)**.
  - Trong kịch bản mưa cực đoan (`2024-10-30` tại Miền Trung, lượng mưa `45.1 mm`), chỉ số lưu lượng khách sập xuống **`48.1` (mất hơn 54% lưu lượng so với ngày nắng)**, tạo rủi ro lớn về lãng phí định phí nhân sự ca làm việc và nguyên liệu tươi chuẩn bị trong ngày.
- **Tín hiệu "giữ doanh thu" và điểm nghẽn khung giờ vận hành:**
  - Dù footfall giảm sâu ngày mưa, `daily_revenue` không suy giảm tuyến tính theo mưa ($r = +0.0029, p = 0.9781$; ngày `Rainy` vẫn đạt TB `346,238 VNĐ/ngày-miền` nhờ AOV và đơn mua nhóm). Điều này chứng minh nhu cầu tiêu thụ đồ uống Highlands **không biến mất khi trời mưa mà chỉ gặp rào cản di chuyển vật lý**.
  - Đồng thời, dữ liệu khung giờ POS cho thấy tải vận hành mất cân đối rõ rệt: 2 khung cao điểm **Sáng (`07:00–08:59`: 130 đơn, `65.0 đơn/giờ`)** và **Chiều (`14:00–15:59`: 118 đơn, `59.0 đơn/giờ`)** chiếm tới **51.67%** tổng số đơn chỉ trong 4 tiếng, trong khi **khung thấp điểm trưa (`10:00–13:59`, 4 tiếng)** chỉ đạt **103 đơn (`21.46%`, trung bình `25.75 đơn/giờ` — thấp gấp 2.4 lần giờ cao điểm)**. Cộng hưởng cùng hiệu ứng cuối tuần (`is_weekend` tăng `daily_orders` lên `+29.4%`, $p = 0.0117^*$), đây là dư địa lớn để điều tiết cầu bằng Marketing số theo thời tiết.

---

## PHẦN 3: KHUYẾN NGHỊ HÀNH ĐỘNG QUẢN TRỊ KINH DOANH SỐ (ACTIONABLE RECOMMENDATIONS)

Dựa trên các bằng chứng định lượng và nền tảng số sẵn có (81.88% giao dịch không tiền mặt, 74.79% khách hàng thành viên định danh), đề xuất **3 giải pháp chuyển đổi số thực chiến** triển khai theo lộ trình ưu tiên:

### Bảng tổng hợp 3 Giải pháp Chuyển đổi số theo Dữ liệu Thời tiết

| Giải pháp | Mục tiêu chiến lược | Hành động số hóa cụ thể | Nguồn lực / Hệ thống cần dùng | Tác động tài chính kỳ vọng |
| :--- | :--- | :--- | :--- | :--- |
| **1. Smart Supply Chain** *(Dự báo nhu cầu & Tự động hóa tồn kho theo thời tiết)* | Chống đứt hàng (stock-out) nhóm `Freeze` trong đợt nắng nóng và chống dư thừa/hủy nguyên liệu tươi nhóm `Tea`/`Bakery` ngày mưa bão, đặc biệt tại Miền Nam & Miền Trung. | • Tích hợp API dự báo thời tiết 72h theo từng cụm cửa hàng (Bắc/Trung/Nam) vào ERP/POS.<br>• Thiết lập quy tắc tự động cảnh báo bổ sung nguyên liệu (Auto-Replenishment) trước **48–72h**:<br>&nbsp;&nbsp;– Dự báo **> 28°C** (nhất là Miền Nam/Bắc): tự động tăng định mức đặt hàng nguyên liệu `Freeze` (bột matcha, socola, sữa đặc, đá viên, thạch) thêm **+20% đến +35%** (tương ứng mức tăng tỷ trọng Freeze lên `40.0%–48.0%`).<br>&nbsp;&nbsp;– Dự báo **mưa > 20 mm** (đặc biệt Miền Trung, $r = -0.919$): tự động giảm **15%–25%** lượng bánh tươi (`Bakery`) nhập trong ngày và tối ưu lịch điều chuyển nhân sự ca ngắn để cắt giảm lãng phí. | • API Thời tiết (OpenWeatherMap / AccuWeather theo tọa độ 20 quán).<br>• Hệ thống POS – ERP/Inventory Management (SAP/Odoo/iPOS).<br>• Module dự báo nhu cầu (Python/ML đơn giản chạy batch hằng ngày).<br>• Bộ phận Chuỗi cung ứng & Quản lý cửa hàng (Store Manager). | • Giảm tỷ lệ mất doanh thu do hết món `Freeze` giờ nóng (`stock-out`) và giảm tỷ lệ hủy hàng (`spoilage`) ngày mưa từ **20–30%**.<br>• Nâng biên lợi nhuận gộp nhóm đồ uống nóng cao điểm thêm **+2% đến +3.5%** nhờ dịch chuyển đúng sang `Freeze` (đơn giá TB `57,459 VNĐ`, cao hơn `Traditional Coffee` +61.8%). |
| **2. Weather-Triggered CRM/App** *(Marketing tự động kích hoạt theo ngưỡng nhiệt độ)* | Điều tiết lưu lượng khách vào **khung thấp điểm trưa (`10:00–13:59`, hiện chỉ 25.8 đơn/giờ)** và tối đa hóa AOV bằng upsell sang nhóm biên lợi nhuận cao (`Freeze`, nâng size M→L). | • Khai thác tập **74.79% khách thành viên định danh** trên Highlands App/Zalo OA để kích hoạt kịch bản tự động (Marketing Automation) theo địa điểm cửa hàng:<br>&nbsp;&nbsp;– **Kịch bản "Giải nhiệt > 28°C" (kích hoạt lúc 10:30–11:30):** Khi nhiệt độ khu vực vượt **28°C** (điểm đảo chiều cơ cấu Freeze > 40%), tự động gửi Push Notification kèm E-voucher *"Nắng trên 28°C — Nâng cấp Size L dòng Freeze chỉ +6,000 VNĐ"* hoặc *"Combo Freeze + Bánh Mì Que/Mousse giảm 15%"* áp dụng khung `11:00–13:30`.<br>&nbsp;&nbsp;– **Kịch bản cá nhân hóa vùng miền:** Tại Miền Bắc khi nhiệt độ **< 24°C**, chuyển trigger sang đẩy nhóm `Tea` (tỷ trọng đạt `41.31%`, $r = -0.371^*$) & Phin nóng; tại Miền Nam khi **> 30°C** (doanh thu giảm vì ngại ra đường, $r = -0.486^{**}$), chuyển voucher sang hình thức *Click & Collect* (đặt trước qua App, nhận nhanh không chờ) hoặc giao văn phòng. | • Highlands Loyalty App, Zalo OA, CDP/CRM (CleverTap / Insider / Braze).<br>• Webhook kết nối API thời tiết thời gian thực theo tọa độ GPS người dùng.<br>• Đội Digital Marketing & CRM Analytics. | • Tăng sản lượng đơn khung thấp điểm trưa (`10:00–13:59`) thêm **+15% đến +25%** (bổ sung công suất nhàn rỗi của máy xay/nhân sự).<br>• Nâng AOV toàn chuỗi từ **`62,256 VNĐ` lên mức `66,000–68,500 VNĐ` (+6% đến +10%)** nhờ tỷ lệ chuyển đổi sang `Freeze` (AOV `78,970 VNĐ`) và upsell size L. |
| **3. Rainy-Day O2O Defense** *(Phòng vệ doanh thu ngày mưa qua kênh Delivery)* | Bù đắp trực tiếp cú sụt giảm **-21.7% đến -54%** của `peak_footfall_index` tại điểm bán vật lý trong các ngày mưa lớn (đặc biệt tại Miền Trung & mùa mưa Nam Bộ). | • Thiết lập cơ chế **Auto-Trigger O2O** khi dự báo `rainfall_mm >= 10 mm` hoặc cảnh báo mưa lớn trước 2–3 giờ:<br>&nbsp;&nbsp;– Tự động bật gói khuyến mãi **Freeship đồng giá / Giảm phí giao hàng** và đẩy vị trí hiển thị tài trợ (Sponsored Listing) trên **GrabFood, ShopeeFood, BeFood** cho các cửa hàng nằm trong vùng mưa (ưu tiên cụm Miền Trung `HL_008`–`HL_013` nơi $r = -0.919$).<br>&nbsp;&nbsp;– Tung **"Combo Mưa Văn Phòng" (3–4 ly `Tea` / `Freeze` + `Bakery`)** đánh vào hành vi đặt nhóm ngày mưa (nhóm đơn 4 ly hiện đạt tới `260,000 VNĐ/đơn`, cao gấp 4.2 lần AOV trung bình) để bù chi phí freeship và giữ doanh thu cửa hàng ổn định.<br>&nbsp;&nbsp;– Gửi SMS/App Push *"Ngoài trời đang mưa — Highlands giao tận cửa trong 25 phút"* cho nhóm khách thành viên trong bán kính 3 km quanh quán. | • Cổng tích hợp O2O/Aggregator (GrabFood Merchant, ShopeeFood, POS Middleware).<br>• Ngân sách đồng tài trợ Freeship/Ads linh hoạt (Dynamic Budget Allocation thay vì chi đều mỗi ngày).<br>• Tích hợp ví điện tử (ZaloPay, Momo, VNPay_QR — hiện chiếm tỷ trọng lớn trong `81.88%` giao dịch cashless). | • Bảo vệ **85%–95% doanh thu mục tiêu** vào ngày mưa nặng dù footfall vật lý giảm `-21.7%` đến `-54%`.<br>• Tăng **+20% đến +30% doanh thu kênh Delivery** trong các ngày mưa lớn (21/93 ngày-miền trong tháng 10/2024) và nâng hiệu quả chi tiêu quảng cáo (ROAS) nhờ chỉ đổ ngân sách đúng ngày có tín hiệu mưa. |

---

### Lộ trình triển khai đề xuất (90 ngày)

1. **Tháng 1 (Quick Win — Không cần đầu tư hạ tầng lớn):** Triển khai thí điểm **Giải pháp 3 (Rainy-Day O2O)** tại 6 cửa hàng Miền Trung (`HL_008`–`HL_013`) và **Giải pháp 2 (Push Notification vượt 28°C)** cho tệp thành viên Miền Nam (`HL_014`–`HL_020`) qua quy tắc bán tự động kết hợp A/B Testing nhóm kiểm chứng (Control vs. Treatment).
2. **Tháng 2 (Tự động hóa kết nối API):** Tích hợp API thời tiết vào hệ thống CRM/App và POS Dashboard để tự động hóa cảnh báo tồn kho 48–72h (**Giải pháp 1**) và đo lường tự động tỷ lệ đổi voucher, tỷ lệ hết hàng `Freeze` và biên lợi nhuận gộp.
3. **Tháng 3 (Mở rộng toàn quốc & Tối ưu mô hình):** Thu thập thêm dữ liệu mùa nắng cao điểm (`> 30°C` để mở rộng cỡ mẫu vượt mức $n = 3$ của tháng 10/2024), hiệu chỉnh ngưỡng nhiệt độ riêng cho từng miền (Bắc: `24°C / 28°C`, Trung: ngưỡng mưa `10 mm / 20 mm`, Nam: `28°C / 30°C`) và nhân rộng toàn chuỗi.
