# BÁO CÁO CHẨN ĐOÁN KINH DOANH TOÀN DIỆN (BUSINESS DIAGNOSTIC REPORT)

**Kính gửi:** Tổng Giám đốc Tập đoàn TH (Công ty Cổ phần Thực phẩm Sữa TH — TH True Milk)  
**Đơn vị thực hiện:** Business Diagnostic Agent (Phân tích Dữ liệu Bán lẻ FMCG & Quản trị Kinh doanh số)  
**Phạm vi dữ liệu:** `cleaned_thtruemilk_sales.csv` (360 bản ghi, 4 Vùng × 3 Kênh × 4 Dòng sản phẩm / 5 SKU cốt lõi) & `thtruemilk_product_master.csv` (25 SKU chuẩn) — đối soát 100% khớp Control Totals trong `DATA_DICTIONARY.md`  
**Đơn vị tiền tệ:** Tỷ VNĐ / Triệu VNĐ (1 tỷ VNĐ = 1,000 triệu VNĐ)

---

## PHẦN 1: TÓM TẮT QUẢN TRỊ (EXECUTIVE SUMMARY — MINTO PYRAMID)

### Thông điệp Cốt lõi (Governing Thought)

Trong kỳ đánh giá, doanh thu thực tế của TH True Milk đạt **91.50 tỷ VNĐ** so với kế hoạch **100.00 tỷ VNĐ** (hoàn thành **91.50%**, thâm hụt **-8.50 tỷ VNĐ / -8.50%**, kéo tổng lợi nhuận gộp giảm **-3.28 tỷ VNĐ**). Kết quả kiểm định định lượng khẳng định **khách hàng KHÔNG rời bỏ thương hiệu TH True Milk** — sức cầu nền tại kênh GT (`94.60%` KH) và TH True Mart (`94.50%` KH) vẫn vững. Nguyên nhân thực sự gây hụt **-8.50 tỷ VNĐ** là **cú sốc đứt gãy nguồn cung trên kệ (OOS) chiếm áp đảo ở quy mô toàn quốc**, cộng hưởng với **áp lực khuyến mãi cạnh tranh tại mặt trận Modern Trade (MT)** (một mình kênh MT gánh **56.91%** tổng mức thâm hụt).

### Chốt 3 Nhóm Nguyên nhân Cốt lõi của Mức Sụt giảm -8.50 Tỷ VNĐ

Phân rã đầy đủ **Price – Volume – Mix (PVM)** kết hợp định lượng thiệt hại đứt hàng (**OOS Lost Sales**) giải thích **100.00%** khoản thâm hụt `-8.50 tỷ VNĐ` (sai số số học `0.000000` tỷ VNĐ):

| Nhóm nguyên nhân cốt lõi | Giá trị tác động (tỷ VNĐ) | Tỷ trọng trên mức sụt giảm `-8.50` tỷ | Chẩn đoán điều hành trọng tâm |
| :--- | ---: | ---: | :--- |
| **1. Đứt hàng Chuỗi cung ứng (OOS Lost Sales)** | **-6.69 tỷ** *(-6,687.10 trđ)* | **78.67%** *(94.33% Pure Volume)* | **Thủ phạm số 1.** Tính theo `OOS_Rate` chuẩn từ bảng danh mục sản phẩm (`product_master`). Điểm nghẽn nghiêm trọng nhất nằm ở **Sữa tươi thanh trùng** (`OOS = 11.50% > 8%`, hạn dùng 1 tháng), một mình làm bốc hơi **2.74 tỷ VNĐ** (`40.96%` tổng OOS). |
| ↳ *Bổ sung trong Pure Volume: Sụt sản lượng ngoài OOS (Non-OOS Vol / Cạnh tranh MT)* | *-0.40 tỷ (-401.99 trđ)* | *4.73% (5.67% Pure Volume)* | Phần sản lượng mất thuần túy ngoài OOS (tổng `Pure Volume Effect = -6.69 - 0.40 = -7.09 tỷ`, chiếm **83.40%** tổng sụt giảm). |
| **2. Giảm giá thực bán & Áp lực khuyến mãi (Price Effect)** | **-1.38 tỷ** *(-1,382.94 trđ)* | **16.27%** | **Nguyên nhân thứ yếu.** Đơn giá bán thực hiện trượt nhẹ `-1.42%` đến `-1.53%` đồng đều trên cả 4 dòng SP; tổng ngân sách khuyến mãi (`5.02` tỷ = `5.49%` doanh thu thực tế) kém hiệu lực phòng thủ tại siêu thị MT. |
| **3. Dịch chuyển Cơ cấu sản phẩm (Mix Effect)** | **-0.03 tỷ** *(-27.97 trđ)* | **0.33%** | **Tác động trực tiếp nhỏ nhưng mang cảnh báo biên lợi nhuận.** Tỷ trọng dịch chuyển nhẹ từ 2 dòng giá trị cao (`Sữa tươi thanh trùng -5.73 bps`, `Sữa hạt cao cấp -1.72 bps`) sang dòng phổ thông (`Sữa tươi tiệt trùng +8.51 bps`). |
| **TỔNG THÂM HỤT DOANH THU (DELTA REVENUE)** | **-8.50 tỷ** *(-8,500.00 trđ)* | **100.00%** | **Khớp 100% với Control Totals (`100.00 - 91.50 = 8.50 tỷ VNĐ`).** |

> **Giải trình minh bạch về sai khác so với ước tính cảm tính ban đầu & lưu ý phân hóa kênh:**
> 1. **Mix Effect thực tế (`0.33%` cấp 4 dòng; `0.51%` / `-43.06` trđ nếu tính cả dịch chuyển nội bộ cấp 5 SKU từ 180ml sang 110ml) nhỏ hơn nhiều so với suy đoán sơ bộ:** Lý do là cả 4 dòng đều giảm sản lượng khá tương đồng (`-6.89%` đến `-7.36%`), nên biến động tỷ trọng chỉ ở mức vài điểm cơ bản (`bps`). Dù vậy, việc `Sữa hạt cao cấp` (biên mục tiêu cao nhất `41.88%`) mất `-2.47` tỷ doanh thu và tụt biên thực tế xuống `38.24%` lại gây thiệt hại **-957.16 triệu VNĐ lợi nhuận gộp** (`29.22%` tổng `GP_Variance`).
> 2. **OOS theo `Master OOS_Rate` (`6.69` tỷ) vs `Actual OOS_Rate_Pct` tại điểm bán (`7.01` tỷ):** Dùng `OOS_Rate_Pct` giao dịch thực tế cho thấy thiệt hại đứt hàng thậm chí giải thích tới **98.88%** cú rơi sản lượng (`-7.09` tỷ).
> 3. **Cảnh báo phân hóa giữa các kênh (Tránh bẫy trung bình):** Ở GT (`OOS Lost 2.39` tỷ vs `Delta -1.84` tỷ) và TH True Mart (`2.26` tỷ vs `-1.83` tỷ), vấn đề thuần túy là thiếu hàng. Riêng tại **Modern Trade (MT)** (`Delta -4.84` tỷ vs `OOS Lost 2.03–2.39` tỷ), OOS giải thích **42%–49%** mức hụt; phần còn lại (`~2.45–2.80` tỷ) là **mất thị phần thực sự về tay khuyến mãi đối thủ (`COMPETITOR_PROMO_PRESSURE`)** và trượt giá. Do đó, Ban Lãnh đạo cần triển khai **song song** ứng cứu cung ứng lạnh và tái thiết thương mại kênh MT.

---

## PHẦN 2: BẰNG CHỨNG ĐỊNH LƯỢNG (QUANTITATIVE EVIDENCE)

### 2.1. Đối soát Chất lượng Dữ liệu Đầu vào (Data Integrity Audit)

- **Phương trình đối soát dòng:** `360 dòng gốc = 360 dòng sạch (cleaned_thtruemilk_sales.csv) + 0 dòng cách ly (quarantine_errors.csv)` — **0** giá trị Null/NaN, **0** trùng lặp, **100%** khớp khóa ngoại với `thtruemilk_product_master.csv`.
- **Đối soát Control Totals:** `Revenue_Budget = 100,000.00` trđ, `Revenue_Actual = 91,500.00` trđ, `Delta_Revenue = -8,500.00` trđ, `Current_Volume = 255,741` thùng (giảm `-7.09%` từ `275,254` thùng), `MEAN(OOS_Rate_Pct) = 6.83%` — **Khớp 100% với `DATA_DICTIONARY.md`**.
- **Ghi chú kiểm toán kỹ thuật:** Bản ghi `TH_REC_0001` chứa bút toán cân đối tổng (`+1.680` trđ `Prior_Revenue` và `+1.309` trđ `Current_Revenue` so với `Volume × Price`) để khớp tròn Control Totals; đã được xử lý nhất quán bằng đơn giá hiệu dụng (`Revenue / Volume`) trong mô hình PVM.

### 2.2. Ma trận Phân rã Biến động Doanh thu PVM theo 4 Dòng sản phẩm

*Đơn vị: Triệu VNĐ. Công thức: `PE = (P_Actual - P_Budget) × Q_Actual`; `Pure VE = (Q_Act_Tot - Q_Bud_Tot) × s0 × P_Budget`; `ME = (s1 - s0) × Q_Act_Tot × P_Budget`.*

| Dòng sản phẩm | Revenue Budget | Revenue Actual | Delta Revenue | Price Effect (PE) | Pure Volume Effect (VE) | Mix Effect (ME) | % Đóng góp vào mức giảm `-8.5` tỷ | Actual Margin vs Target | GP Variance |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: | ---: |
| **Sữa tươi tiệt trùng** | 32,677.52 | 29,958.25 | -2,719.27 | -466.95 | -2,316.54 | +64.22 | **31.99%** | 31.54% vs 35.41% | -1,052.17 |
| **Sữa hạt cao cấp** | 28,834.52 | 26,365.31 | -2,469.21 | -402.21 | -2,044.10 | -22.90 | **29.05%** | **38.24% vs 41.88%** | **-957.16** |
| **Sữa tươi thanh trùng** | 23,078.58 | 21,076.46 | -2,002.12 | -304.48 | -1,636.06 | -61.58 | **23.55%** | 34.71% vs 38.40% | -762.98 |
| **Sữa chua ăn** | 15,409.38 | 14,099.97 | -1,309.41 | -209.31 | -1,092.38 | -7.72 | **15.40%** | 36.45% vs 40.10% | -503.55 |
| **TỔNG CỘNG** | **100,000.00** | **91,500.00** | **-8,500.00** | **-1,382.94** | **-7,089.09** | **-27.97** | **100.00%** | **34.49% (TB)** | **-3,275.87** |
| **% Cấu phần PVM** | — | — | **100.00%** | **16.27%** | **83.40%** | **0.33%** | — | — | — |

*Kiểm chứng số học (Sanity Check): `-1,382.9398 + (-7,089.0886) + (-27.9715) = -8,500.0000` triệu VNĐ (sai số tuyệt đối = `0.000000`; cộng từng dòng hiển thị làm tròn 2 chữ số có độ lệch trình bày `±0.01` trđ).*

### 2.3. Phân tích Khoan sâu Vùng × Kênh & Top 3 Điểm nóng (Intersection Nodes)

#### A. Ma trận Thâm hụt Doanh thu Vùng × Kênh (`task2_drilldown_matrix.csv` — Đơn vị: Tỷ VNĐ)

| Vùng địa lý | General Trade (GT) | Modern Trade (MT) | TH True Mart | **Tổng Vùng** | **% Hoàn thành KH** |
| :--- | ---: | ---: | ---: | ---: | ---: |
| **Miền Nam** *(giảm tuyệt đối & % sâu nhất)* | -0.4820 *(94.32%)* | **-1.2184** *(84.34%)* | -0.4797 *(94.31%)* | **-2.1802** | **91.18%** *(-8.82%)* |
| **Miền Bắc** | -0.4695 *(94.47%)* | **-1.2036** *(85.27%)* | -0.4946 *(93.88%)* | **-2.1678** | 91.24% *(-8.76%)* |
| **Miền Trung** | -0.4648 *(94.55%)* | -1.1880 *(85.44%)* | -0.4414 *(94.86%)* | **-2.0942** | 91.71% *(-8.29%)* |
| **Tây Nguyên** | -0.4208 *(95.07%)* | **-1.2272** *(85.82%)* | -0.4099 *(94.94%)* | **-2.0579** | 91.86% *(-8.14%)* |
| **Tổng Kênh** | **-1.8371** *(21.61%)* | **-4.8372** *(56.91%)* | **-1.8257** *(21.48%)* | **-8.5000** | **91.50%** *(-8.50%)* |
| **% Hoàn thành KH theo Kênh** | **94.60%** | **85.24%** | **94.50%** | **91.50%** | — |

#### B. Top 3 Điểm giao thoa Thâm hụt Nặng nhất (Chiếm 42.93% tổng thâm hụt từ 3/12 ô)

| Hạng | Điểm giao thoa (Vùng × Kênh) | Budget (tỷ) | Actual (tỷ) | Thâm hụt (tỷ) | % Đạt KH | Biến động SL | OOS thực tế | Tác nhân chi phối |
| :---: | :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| **#1** | **Tây Nguyên × MT** | 8.6513 | 7.4241 | **-1.2272** *(14.44%)* | 85.82% | -12.85% | 7.49% | `COMPETITOR_PROMO_PRESSURE` (30/30) |
| **#2** | **Miền Nam × MT** | 7.7788 | 6.5604 | **-1.2184** *(14.33%)* | **84.34%** | **-14.19%** | **8.84%** | **Tác động kép:** `COMPETITOR_PROMO` (24) + `OOS_BOTTLENECK` (6) |
| **#3** | **Miền Bắc × MT** | 8.1733 | 6.9697 | **-1.2036** *(14.16%)* | 85.27% | -13.36% | 7.61% | `COMPETITOR_PROMO_PRESSURE` (30/30) |

- **Đứt gãy hiệu suất kênh MT:** Mức thâm hụt tuyệt đối của **MT (`-4.84` tỷ)** gấp **2.63 lần GT** (`-1.84` tỷ) và **2.65 lần TH True Mart** (`-1.83` tỷ); tốc độ rơi sản lượng tại MT (`-13.29%`) nặng gấp **>3.2 lần** hai kênh còn lại (`-4.05%` và `-4.10%`).

### 2.4. Định lượng Thiệt hại Đứt hàng (OOS Lost Sales) & Điểm nóng Sữa tươi thanh trùng

Áp dụng công thức $\text{Lost\_Sales} = \text{Revenue\_Actual} \times \frac{\text{OOS\_Rate}}{1 - \text{OOS\_Rate}}$ (chi tiết 48 tổ hợp tại `task3_oos_lost_sales.csv`):

| Dòng sản phẩm | Hạn sử dụng | Master `OOS_Rate` | Actual `OOS_Rate_Pct` | Lost Sales *(Master OOS)* | Lost Sales *(Actual OOS)* | % Tổng OOS Lost Sales | Trạng thái ngưỡng `8%` |
| :--- | :---: | ---: | ---: | ---: | ---: | ---: | :---: |
| **Sữa tươi thanh trùng** | **1 tháng** | **11.50%** | **10.58%** | **2,738.75 trđ** *(2.74 tỷ)* | 2,491.62 trđ | **40.96%** | **BÁO ĐỘNG ĐỎ (>8%)** |
| **Sữa hạt cao cấp** | 9 tháng | 6.50% | 6.85% | 1,832.88 trđ *(1.83 tỷ)* | 1,937.54 trđ | 27.41% | Bình thường |
| **Sữa tươi tiệt trùng** | 12 tháng | 4.25% | 5.33% | 1,342.05 trđ *(1.34 tỷ)* | 1,670.01 trđ | 20.07% | Bình thường |
| **Sữa chua ăn** | 2 tháng | 5.20% | 6.07% | 773.42 trđ *(0.77 tỷ)* | 910.27 trđ | 11.57% | Bình thường |
| **TỔNG CỘNG** | — | **6.34%** | **6.83%** | **6,687.10 trđ (6.69 tỷ)** | **7,009.44 trđ (7.01 tỷ)** | **100.00%** | — |

- **Toàn bộ 6/6 SKU vượt ngưỡng cảnh báo `OOS_Rate > 8%` trong danh mục chuẩn (`9.7%`–`11.5%`) đều thuộc dòng Sữa tươi thanh trùng.**
- **Tâm điểm nghẽn chuỗi lạnh — `Sữa tươi thanh trùng × Miền Nam × Modern Trade (MT)`:**
  - Doanh thu lao dốc từ `1,645.98` trđ xuống `1,241.35` trđ (**thâm hụt `-404.63` trđ / `-24.58%`**, sâu nhất toàn bộ 48 tổ hợp SP × Vùng × Kênh).
  - Tỷ lệ `Actual OOS_Rate_Pct` vọt lên **`12.81%`** (đỉnh điểm `14.79%`), gây mất **`161.31` trđ** (theo Master OOS) và **`178.18` trđ** (theo Actual OOS) ngay tại quầy mát siêu thị phía Nam.

### 2.5. Biểu đồ Thác nước Hành trình Biến động Doanh thu (100.00 tỷ → 91.50 tỷ VNĐ)

Biểu đồ minh họa trực quan hành trình sụt giảm `-8.50 tỷ VNĐ` qua 4 cấu phần định lượng chuẩn (`100.00 - 6.69 - 0.40 - 1.38 - 0.03 = 91.50 tỷ VNĐ`):

![Biểu đồ Thác nước Biến động Doanh thu TH True Milk](./task3_revenue_waterfall.png)

*Nguồn dữ liệu: `task3_oos_analysis.py` / `task3_revenue_waterfall.png`.*

---

## PHẦN 3: KẾ HOẠCH HÀNH ĐỘNG 30 – 60 – 90 NGÀY GẮN CHUYỂN ĐỔI SỐ

Kế hoạch hành động được thiết kế bám sát thứ tự ưu tiên theo tác động tài chính (**Cứu 6.69 tỷ OOS trước → Thu hồi biên lợi nhuận & chặn trượt giá -1.38 tỷ ở MT/Sữa hạt → Số hóa phòng ngừa tái phát**).

### Bảng Tổng hợp Lộ trình, Phân nhiệm (Owner) & KPI Đo lường

| Giai đoạn | Trụ cột Hành động | Phòng ban Chủ trì (Owner) & Phối hợp | Chỉ số Nền (Baseline hiện tại) | KPI Mục tiêu Đo lường |
| :---: | :--- | :--- | :--- | :--- |
| **30 Ngày** | **Ứng cứu Chuỗi cung ứng lạnh:** Điều chuyển khẩn nguồn cung `Sữa tươi thanh trùng` từ trang trại/nhà máy Nghệ An vào kho lạnh Bình Dương, giải cứu OOS kênh MT phía Nam | **Chủ trì:** Khối Chuỗi cung ứng & Logistics (Supply Chain) <br>**Phối hợp:** Nhà máy Nghệ An, Kho Bình Dương, Sales MT Miền Nam | • `Sữa thanh trùng` Master OOS: **11.50%** (mất **2.74 tỷ**) <br>• `Miền Nam × MT` Actual OOS: **12.81%** (rơi **-24.58%**) <br>• OOS toàn mạng lưới: **6.83%** | • Kéo `Actual OOS` `Sữa thanh trùng` tại **MT Miền Nam** từ `12.81%` xuống **`< 5.0%`** <br>• Đưa OOS dòng `Sữa thanh trùng` toàn quốc về **`< 6.0%`** (xóa cờ `OOS_SUPPLY_BOTTLENECK`) <br>• Khôi phục tỷ lệ lấp đầy đơn hàng (Fill Rate MT phía Nam) lên **`≥ 96%`** |
| **60 Ngày** | **Tối ưu Thương mại & Mix:** Tái thiết kế chính sách giá, combo bán chéo & chiết khấu dựa trên hiệu suất bán ra cho dòng `Sữa hạt cao cấp` và mặt trận MT | **Chủ trì:** Khối Thương mại (Trade Marketing & Sales MT) <br>**Phối hợp:** Marketing Thương hiệu, Tài chính (FP&A) | • `Sữa hạt cao cấp`: Actual Margin **38.24%** vs Target **41.88%** (`GP_Var -957.16` trđ; `PE -402.21` trđ) <br>• Kênh MT đạt **85.24%** KH (`-4.84` tỷ; `Promo 1,543.17` trđ) <br>• Tổng `PE = -1.38` tỷ, `ME = -0.03` tỷ | • Kéo **Actual Margin `Sữa hạt cao cấp`** từ `38.24%` lên **`≥ 40.5%`** (thu hẹp khoảng cách mục tiêu `41.88%`) <br>• Tăng tỷ trọng sản lượng `Sữa hạt cao cấp` lên **`≥ 20.5%`** (đảo chiều Mix Effect sang dương) <br>• Giảm `Price Effect` tiêu cực toàn công ty tối thiểu **`50%`** và đưa tỷ lệ đạt KH kênh MT từ `85.24%` lên **`≥ 93.0%`** |
| **90 Ngày** | **Số hóa Vận hành Chuỗi cung ứng:** Tích hợp hệ thống **Cảnh báo Tồn kho Tự động (Automated Inventory Alert / EDI)** thời gian thực giữa POS siêu thị MT và kế hoạch sản xuất (APS/ERP) nhà máy | **Chủ trì:** Khối CNTT & Chuyển đổi số (IT / Digital Transformation) <br>**Phối hợp:** Supply Chain Planning, Key Account MT, Nhà máy Nghệ An | • 99/360 bản ghi bán hàng vượt `OOS > 8%` <br>• OOS toàn mạng lưới: **6.83%** (MT: **7.88%**) <br>• Chênh lệch lớn giữa OOS chuẩn (`11.5%`) và đỉnh cục bộ (`14.79%`) do phản ứng thủ công chậm | • Kết nối **EDI / POS Real-time** với **`≥ 80%`** doanh số hệ thống siêu thị MT trọng điểm <br>• Tự động kích hoạt cảnh báo tái cấp hàng khi tồn kho kệ `< 3 ngày bán` (đặc biệt SKU HSD 1 tháng) <br>• Duy trì **`OOS toàn mạng lưới < 4.5%`**, **0 SKU vượt ngưỡng 8%**, rút ngắn Lead-time bổ sung kho Bình Dương từ Nghệ An xuống **`≤ 36–48 giờ`** |

---

### Chi tiết Thực thi theo 3 Giai đoạn

#### 1. Giai đoạn 30 Ngày — Ứng cứu Chuỗi cung ứng lạnh (Stop the Bleeding)
- **Tái cân bằng tồn kho Bắc – Nam theo vùng nhiệt độ 2–6°C:** Thiết lập làn xe tải lạnh chuyên tuyến (dedicated cold-chain shuttle) và phân bổ hạn mức sản xuất ưu tiên dòng `Sữa tươi thanh trùng` (`TH_SKU_02`, HSD 1 tháng) từ cụm trang trại/nhà máy Nghệ An trực tiếp vào **kho trung chuyển Bình Dương** thay vì chờ gom chuyến chung.
- **Khoanh vùng tồn kho an toàn (Ring-fenced Safety Stock) cho MT phía Nam:** Tạo quỹ tồn kho đệm riêng tại kho Bình Dương dành cho nhóm siêu thị MT trọng điểm Miền Nam (nơi đang ghi nhận OOS `12.81%`, đỉnh `14.79%`), chuyển tần suất giao hàng từ 2–3 lần/tuần lên **giao lạnh hằng ngày (daily replenishment)** cho các điểm bán tốc độ xoay vòng cao.
- **Kiểm soát tồn kho theo FEFO (First Expired, First Out):** Rà soát chặt ngày sản xuất khi xuất từ Nghệ An để đảm bảo hàng vào kho Bình Dương còn tối thiểu **≥ 80% hạn sử dụng**, vừa xử lý dứt điểm đứt hàng vừa khống chế rủi ro hủy hàng cận date.

#### 2. Giai đoạn 60 Ngày — Tối ưu Thương mại, Giá & Cơ cấu Sản phẩm (Rebuild Margin & Mix)
- **Tái thiết kế kiến trúc giá & gói Combo cho `Sữa hạt cao cấp`:** Thay thế các chương trình giảm giá trực tiếp trên giá niêm yết (`520,000` → `512,187` VNĐ/thùng, gây `PE -402.21` trđ và kéo biên xuống `38.24%`) bằng chiến lược **giữ giá niêm yết + gia tăng giá trị gói (Value-Pack / Cross-Category Combo)** tại quầy MT (ví dụ: Combo *Sữa hạt cao cấp TH Macca Óc Chó* đi kèm *Sữa tươi thanh trùng* hoặc *Sữa chua ăn TopKid*). Cách làm này vừa bảo vệ đơn giá thực hiện, vừa đẩy tỷ trọng nhóm cao cấp lên để đảo chiều `Mix Effect`.
- **Chuyển đổi cơ chế ngân sách khuyến mãi MT (`1,543.17` trđ) sang mô hình gắn hiệu suất bán ra (Sell-out Rebate & Display Execution):** Chấm dứt phân bổ chiết khấu dàn trải không tạo sức bật sản lượng (`MT` vẫn rơi `-13.29%` sản lượng dù `Promo/Rev = 5.53%`). Chuyển sang tài trợ **vị trí trưng bày nổi bật (End-cap / Cooler Eye-level)** và thưởng bậc thang theo **sản lượng quét mã POS thực tế (Sell-out)** nhằm phản công trực diện `COMPETITOR_PROMO_PRESSURE` tại 4 vùng MT (ưu tiên Tây Nguyên, Miền Nam, Miền Bắc).
- **Bảo vệ biên lợi nhuận trước lạm phát giá vốn (+2.0%):** Dữ liệu chỉ rõ chi phí giá vốn thực tế đã tăng `+2.0%` so với `Std_Cost` trên toàn bộ 360 dòng (kéo biên gộp bình quân về `34.49%`). Do đó, kiểm soát chặt mức chiết khấu hóa đơn là đòn bẩy nhanh nhất để thu hồi một phần trong khoản `-3.28` tỷ `GP_Variance`.

#### 3. Giai đoạn 90 Ngày — Số hóa Vận hành & Chuỗi cung ứng Thông minh (Scale & Institutionalize)
- **Tích hợp cổng dữ liệu EDI / POS thời gian thực với hệ thống siêu thị MT:** Triển khai kết nối tự động hằng ngày dữ liệu tồn kho tại cửa hàng (Store-level On-Hand Inventory) và tốc độ bán ra (POS Sell-out) từ các chuỗi MT lớn trực tiếp về hệ thống **ERP/APS** tại nhà máy Nghệ An và kho lạnh Bình Dương.
- **Xây dựng động cơ Cảnh báo Tồn kho Tự động (Automated Inventory Alert & VMI):** Thiết lập ngưỡng cảnh báo 2 tầng: **Cảnh báo Vàng (`OOS > 5%` hoặc tồn kho `< 4 ngày bán`)** gửi tự động cho Key Account & Điều phối kho; **Cảnh báo Đỏ (`OOS > 8%` hoặc tồn kho `< 2 ngày bán`)** tự động kích hoạt lệnh điều chuyển bổ sung (Auto-Replenishment Order) cho nhóm hàng nhạy cảm hạn dùng ngắn (Sữa tươi thanh trùng 1 tháng, Sữa chua ăn 2 tháng).
- **Thiết lập Bảng điều khiển Chẩn đoán Kinh doanh Tuần (Weekly Executive PVM & OOS Dashboard):** Tự động hóa pipeline Python kiểm định đầu vào (`Quarantine → PVM → Region×Channel Drill-down → OOS Lost Sales`) định kỳ hằng tuần để Ban Lãnh đạo phát hiện lệch pha Volume/OOS/Promo ngay từ tuần thứ nhất thay vì chờ chốt sổ cuối kỳ.

---

## PHỤ LỤC: TRUY VẾT DỮ LIỆU & MÃ NGUỒN KIỂM CHỨNG (AUDIT TRAIL)

- **Dữ liệu đã kiểm chứng & làm sạch:** `cleaned_thtruemilk_sales.csv` (360 dòng sạch) | `quarantine_errors.csv` (0 dòng lỗi).
- **Nhiệm vụ 1 (PVM Decomposition):** `task1_pvm_analysis.py` — khớp 100.00% (`-1,382.94 - 7,089.09 - 27.97 = -8,500.00` trđ).
- **Nhiệm vụ 2 (Region × Channel Drill-down):** `task2_drilldown.py` | `task2_drilldown_matrix.csv` — khớp 100.00% tổng `-8.5000` tỷ VNĐ.
- **Nhiệm vụ 3 (OOS Lost Sales & Waterfall Chart):** `task3_oos_analysis.py` | `task3_oos_lost_sales.csv` | `task3_revenue_waterfall.png`.

