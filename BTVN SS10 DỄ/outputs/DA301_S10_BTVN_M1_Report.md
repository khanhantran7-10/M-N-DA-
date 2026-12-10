# BÁO CÁO PHÂN TÍCH CHUỖI THỜI GIAN & TỐI ƯU CHUỖI CUNG ỨNG SỐ — WINCOMMERCE (MILESTONE 1)

**Đơn vị thực hiện:** Chuyên viên Phân tích Dữ liệu (DA) — Khối Quản trị Chuỗi cung ứng số, WinCommerce  
**Phạm vi dữ liệu:** Hệ thống POS hằng ngày năm 2024 (`365 ngày`), chuỗi doanh số theo mùa vụ (`52 tuần / 416 dòng`) và danh mục phân cụm điểm bán (`40 cửa hàng`)  
**Mã nguồn kiểm chứng 100% trong Python Sandbox:** [`outputs/m1_step1_audit.py`](m1_step1_audit.py) | [`outputs/m1_step2_preprocess_decompose.py`](m1_step2_preprocess_decompose.py)  
**Dữ liệu đầu ra đã chuẩn hóa:** [`outputs/wincommerce_pos_daily_demand_clean.csv`](wincommerce_pos_daily_demand_clean.csv) | [`outputs/wincommerce_m1_summary_metrics.csv`](wincommerce_m1_summary_metrics.csv)

---

> ### TÓM TẮT ĐIỀU HÀNH (EXECUTIVE SUMMARY — KẾT LUẬN TRƯỚC)
>
> 1. **Độ tin cậy dữ liệu đạt chuẩn 100% Control Totals, nhưng phát hiện điểm đứt gãy Master Data nghiêm trọng:** Toàn bộ chỉ số đối soát gốc khớp tuyệt đối (`126,800` đơn vị trên 360 ngày POS hợp lệ; `1,524,294` đơn vị trên 52 tuần; trung bình Lễ/Tết `3,781.8` vs tuần thường `3,645.9`). Tuy nhiên, bảng POS ngày và danh mục 40 cửa hàng **không thể liên kết trực tiếp (Inner Join = 0 dòng)** do lệch chuẩn mã `store_id` và tên `store_cluster`.
> 2. **Quy luật mùa vụ đa tầng rất rõ nét nhưng lịch châm hàng đang bị lệch pha:** Nhu cầu bùng nổ mạnh vào **Cuối tuần (T7–CN: +32.2% sản lượng)**, **Cao điểm Tết Tháng 01 (+31.3% trên chuỗi tuần; +85.5% trên POS ngày)** và **Mùa Hè Tháng 05–06 (+4.1% đến +4.4%)**, rồi rơi xuống đáy vào **Tháng 07 (-10.8% trên chuỗi tuần / -6.1% trên POS)**.
> 3. **Nghịch lý "Đệm tồn kho đồng phẳng (Flat DOS ~1.40x)" gây tổn thất kép:** Cả 3 cụm cửa hàng đều neo tỷ lệ Tồn kho/Bán hàng quanh **1.39x–1.41x** bất kể quy mô hay mùa vụ, dẫn đến **79.45% số ngày trong năm (290/365 ngày; 658 SKU-days)** vẫn xảy ra đứt hàng — đỉnh điểm **100% ngày Tết bị đứt hàng (5.26 SKU/ngày)** — trong khi Tháng 7 thấp điểm lại bị ứ tồn kho ở mức DOS **1.432x**.
> 4. **Cần tái phân bổ ngân sách khuyến mãi để bảo vệ biên lợi nhuận:** Khi tách yếu tố nhiễu Cuối tuần và Tết, hiệu ứng khuyến mãi thuần (giảm giá **-9.52%**) chỉ giúp tăng **+17.13% sản lượng** và **+5.97% doanh thu** (không phải +52.9% như số thô); trên chuỗi 52 tuần, chiết khấu bình quân **15.22%** chỉ tạo tăng trưởng **+8.02% sản lượng**. Riêng 19 ngày Tết đã chi **43.69 triệu VND** tiền giảm giá ngay khi kệ hàng đang cháy sạch 100% số ngày.

---

## Phần 1: Tóm tắt phương pháp và kết quả tính toán

### 1.1. Bảng đối soát Chỉ số chuẩn (Control Totals) — Xác nhận KHỚP 100%

Toàn bộ 3 tệp dữ liệu gốc đều được kiểm định tự động bằng Python (`0` bản ghi trùng lặp toàn phần, `0` trùng khóa chính, `0` giá trị âm trên mọi cột số) và đối chiếu với `DATA_DICTIONARY.md`:

| Tệp dữ liệu | Chỉ tiêu đối soát chuẩn | Kết quả thực chứng (Python) | Giá trị chuẩn | Trạng thái |
| :--- | :--- | :---: | :---: | :---: |
| `wincommerce_pos_daily_demand.csv` | Tổng số dòng / dải ngày liên tục | **365 dòng** (`2024-01-01` → `2024-12-30`) | 365 dòng | **KHỚP 100%** |
| `wincommerce_pos_daily_demand.csv` | Số ngày hợp lệ (`daily_units_sold` non-null) | **360 ngày** | 360 ngày | **KHỚP 100%** |
| `wincommerce_pos_daily_demand.csv` | Số ngày khuyết `daily_units_sold` (và `daily_revenue_vnd`) | **5 ngày** (`02-15`, `04-22`, `07-17`, `09-17`, `11-11`) | 5 ngày | **KHỚP 100%** |
| `wincommerce_pos_daily_demand.csv` | Tổng sản lượng 360 ngày hợp lệ (`SUM`) | **126,800 đơn vị** | 126,800 đơn vị | **KHỚP 100%** |
| `wincommerce_seasonal_sales_series.csv` | Cấu trúc panel (dòng / tuần / ngành hàng / cụm) | **416 dòng / 52 tuần** (`× 4 × 2`) | 416 dòng / 52 tuần | **KHỚP 100%** |
| `wincommerce_seasonal_sales_series.csv` | Tổng sản lượng toàn chuỗi (`SUM(actual_sales_volume)`) | **1,524,294 đơn vị** | 1,524,294 đơn vị | **KHỚP 100%** |
| `wincommerce_seasonal_sales_series.csv` | TB tuần lễ/Tết (`is_holiday_week == 1`, 56 dòng / 7 tuần) | **3,781.8 đv/dòng** *(3,781.7857)* | 3,781.8 đv/dòng | **KHỚP 100%** |
| `wincommerce_seasonal_sales_series.csv` | TB tuần thường (`is_holiday_week == 0`, 360 dòng / 45 tuần) | **3,645.9 đv/dòng** *(3,645.8722)* | 3,645.9 đv/dòng | **KHỚP 100%** |
| `wincommerce_store_cluster.csv` | Tổng số điểm bán danh mục | **40 cửa hàng** (`WCM_STR_001`–`040`) | 40 cửa hàng | **KHỚP 100%** |

> **Cảnh báo quản trị liên kết bảng (Joinability Audit):** `wincommerce_pos_daily_demand.csv` (3 mã `WMT_HN_01`, `WMP_HCM_02`, `WMT_DN_03` gắn với 3 cụm `Urban_Supermarket`, `Residential_MiniMart`, `Suburban_Store`) **không có điểm giao nhau nào (0% khớp)** với `wincommerce_store_cluster.csv` (40 mã `WCM_STR_001`–`040` thuộc 4 cụm `Urban_High_Density`, `Suburban_Residential`, `Office_Express_CBD`, `Rural_Township`). Ngược lại, `wincommerce_seasonal_sales_series.csv` khớp chuẩn **2/4 cụm** (`Urban_High_Density` và `Suburban_Residential`) với 20/40 cửa hàng của bảng danh mục (cần gom nhóm theo cụm trước khi ghép để tránh nhân bản Many-to-Many lên 4,160 dòng).

---

### 1.2. Phương pháp làm sạch, nội suy và mô hình bóc tách Xu hướng – Mùa vụ

1. **Làm sạch & nội suy 5 ngày khuyết trên chuỗi POS ngày (kiểm chứng bằng Backtest trên 237 ngày thường hợp lệ):**
   - Chuẩn hóa cột `date` về `datetime64[ns]` liên tục 365 ngày (`2024-01-01` → `2024-12-30`).
   - Do 3 cửa hàng xoay vòng theo chu kỳ **3 ngày/lượt** và 5 ngày khuyết đều là **ngày thường không khuyến mãi, không thuộc cao điểm Tết**, việc nội suy tuyến tính toàn cục (`t±1`) sẽ pha trộn 2 cụm khác quy mô (**MAE = 118.21 đv; MAPE = 40.40%**), còn nội suy tuyến tính trong cụm (`t±3`) lại bị nhiễm đột biến cuối tuần/khuyến mãi ở ngày lân cận (**MAE = 50.38 đv; MAPE = 16.10%; Bias = +44.29 đv**).
   - **Phương pháp lựa chọn:** **Trung bình cùng `store_cluster` × cùng thứ trong tuần trên nền ngày thường (`is_weekend=0, promotion_active=0, is_tet_peak=0`)**, đạt độ chính xác cao nhất (**MAE = 12.62 đv; RMSE = 14.90 đv; MAPE = 4.10%; Bias = -0.18 đv**). Sau đó đồng bộ `daily_revenue_vnd = daily_units_sold × unit_price_vnd` (giá trị `42,000 VND/đv`), đảm bảo **0 ô Null** và sai lệch kế toán tối đa `= 0.00 VND`.

   | Ngày khuyết | Thứ | `store_id` (`store_cluster`) | `daily_units_sold` nội suy | `daily_revenue_vnd` đồng bộ | Tồn kho (`inventory_units`) |
   | :---: | :---: | :--- | :---: | :---: | :---: |
   | `2024-02-15` | Thứ 5 | `WMT_HN_01` (`Urban_Supermarket`) | **414** *(TB nhóm: 413.94)* | **17,388,000** | 579 |
   | `2024-04-22` | Thứ 2 | `WMP_HCM_02` (`Residential_MiniMart`) | **282** *(TB nhóm: 282.19)* | **11,844,000** | 438 |
   | `2024-07-17` | Thứ 4 | `WMT_HN_01` (`Urban_Supermarket`) | **417** *(TB nhóm: 417.33)* | **17,514,000** | 538 |
   | `2024-09-17` | Thứ 3 | `WMT_DN_03` (`Suburban_Store`) | **228** *(TB nhóm: 228.40)* | **9,576,000** | 290 |
   | `2024-11-11` | Thứ 2 | `WMT_HN_01` (`Urban_Supermarket`) | **428** *(TB nhóm: 428.00)* | **17,976,000** | 611 |

   - **Đối soát Trước → Sau làm sạch:** Tổng sản lượng tăng từ **126,800 → 128,569 đơn vị** (`+1,769 đv`); tổng doanh thu tăng từ **5,219,560,000 → 5,293,858,000 VND** (`+74,298,000 VND`); sản lượng TB/ngày giữ nguyên ổn định (**352.22 → 352.24 đv/ngày**, độ lệch chuẩn **120.40 → 119.96**).

2. **Mô hình bóc tách Xu hướng – Mùa vụ (Classical Multiplicative Decomposition):**
   - **Công thức:** $\text{Observed} = \text{Trend} \times \text{Seasonal} \times \text{Residual}$ (sai số tái cấu trúc `max|Y - T×S×R| = 5.68e-14`).
   - **Lý do chọn mô hình Nhân (Multiplicative):** Biên độ biến động dịp cuối tuần và Tết tỷ lệ thuận với quy mô cửa hàng; thực nghiệm cho thấy tỷ số độ lệch chuẩn phần dư (Tết / Ngày thường) giảm từ **1.76x** (Additive) xuống còn **1.24x** (Multiplicative), đồng thời tạo ra Chỉ số Mùa vụ chuẩn hóa quanh `1.00` nhất quán với biến `seasonal_index` của chuỗi 52 tuần.
   - **Lọc xu hướng bằng CMA-21:** Cửa sổ trung bình trượt có tâm `21 ngày = BCNN(3 cụm luân phiên, 7 thứ trong tuần)` triệt tiêu đồng thời cả chu kỳ xoay vòng cửa hàng và chu kỳ tuần, làm nổi bật chính xác đường xu hướng dài hạn.

---

### 1.3. Bảng tổng hợp các chỉ số định lượng cốt lõi

| Nhóm phân tích | Phân khúc / Chiều phân tích | Số dòng | Sản lượng TB | Doanh thu TB (VND) | Chỉ số mùa vụ (SI) | Tăng trưởng vs Nền | Tồn kho / Bán (DOS) | Đứt hàng TB (SKU/ngày) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Theo Thứ (POS 365d)** | Ngày thường (T2–T6) | 261 | 322.64 đv | 13,428,513 | 0.902 – 0.922 | Nền (0.0%) | 1.397x | 1.76 (79.7% ngày) |
| **Theo Thứ (POS 365d)** | Cuối tuần (T7–CN) | 104 | **426.54 đv** | **17,202,077** | **1.206 (T7) / 1.230 (CN)** | **+32.20% SL / +28.10% DT** | 1.398x | 1.91 (78.9% ngày) |
| **Khuyến mãi (Tổng thể)** | Không KM (`promo=0`, 42k VND) | 312 | 327.11 đv | 13,738,712 | 0.929 | Nền (0.0%) | 1.395x | 1.59 (78.5% ngày) |
| **Khuyến mãi (Tổng thể)** | Có KM (`promo=1`, 38k VND) | 53 | **500.19 đv** | **19,007,170** | **1.420** | **+52.91% SL / +38.35% DT** | 1.414x | **3.06** (84.9% ngày) |
| **Chế độ vận hành (Tách nhiễu)** | 1. Ngày thường — Không KM | 246 | 309.86 đv | 13,014,024 | 0.880 | Nền (0.0%) | 1.394x | 1.58 (78.5% ngày) |
| **Chế độ vận hành (Tách nhiễu)** | 2. Cuối tuần ngoài Tết — Không KM | 66 | 391.42 đv | 16,439,818 | 1.111 | +26.32% vs T2–T6 | 1.398x | 1.62 (78.8% ngày) |
| **Chế độ vận hành (Tách nhiễu)** | 3. Cuối tuần ngoài Tết — Có KM | 34 | **458.47 đv** | **17,421,882** | **1.302** | **+17.13% SL / +5.97% DT** *(vs #2)* | 1.394x | 1.82 (76.5% ngày) |
| **Chế độ vận hành (Tách nhiễu)** | 4. Cao điểm Tết — Có KM | 19 | **574.84 đv** | **21,844,000** | **1.632** | **+85.52%** *(vs #1)* | 1.449x | **5.26 (100.0% ngày)** |
| **Cụm cửa hàng (POS 365d)** | `Urban_Supermarket` (`WMT_HN_01`) | 122 | **478.25 đv** *(45.4%)* | 19,666,590 | 1.358 | +35.77% vs TB chuỗi | **1.389x** | 1.86 (**82.8%** ngày) |
| **Cụm cửa hàng (POS 365d)** | `Residential_MiniMart` (`WMP_HCM_02`) | 122 | 318.69 đv *(30.2%)* | 13,101,836 | 0.905 | -9.53% vs TB chuỗi | 1.407x | 1.66 (74.6% ngày) |
| **Cụm cửa hàng (POS 365d)** | `Suburban_Store` (`WMT_DN_03`) | 121 | 259.03 đv *(24.4%)* | 10,711,653 | 0.735 | -26.46% vs TB chuỗi | 1.396x | **1.89** (81.0% ngày) |
| **Chuỗi 52 tuần (416 dòng)** | Tuần Lễ/Tết vs Tuần thường | 56 vs 360 | **3,781.8** vs 3,645.9 | — | 1.032 vs 0.995 | **+3.73%** *(Tươi sống +4.62%)* | — | — |
| **Chuỗi 52 tuần (416 dòng)** | Đỉnh Tháng 01 (Tết) / Hè T05–06 / Đáy T07 | 32 / 72 / 32 | **4,812.7** / 3,820.7 / **3,268.8** | — | **1.313** / 1.04 / **0.892** | **+31.34%** / +4.1–4.4% / **-10.79%** | — | — |
| **Chuỗi 52 tuần (416 dòng)** | `Urban_High_Density` vs `Suburban_Residential` | 208 vs 208 | **4,062.3** vs 3,266.0 | — | 1.109 vs 0.891 | Urban chiếm **55.43%** sản lượng | — | — |

### 1.4. Hệ thống biểu đồ trực quan (`outputs/charts/`)

#### Biểu đồ 1: Phân rã chuỗi thời gian 4 tầng — Observed, Trend (CMA-21), Seasonal & Residual
Đường dẫn: [`outputs/charts/chart1_decomposition.png`](charts/chart1_decomposition.png)

![Biểu đồ 1: Phân rã chuỗi thời gian 4 tầng WinCommerce](charts/chart1_decomposition.png)

#### Biểu đồ 2: Chỉ số Mùa vụ định lượng theo Thứ trong tuần, Tháng & Tuần Lễ/Tết
Đường dẫn: [`outputs/charts/chart2_seasonal_index.png`](charts/chart2_seasonal_index.png)

![Biểu đồ 2: Chỉ số Mùa vụ theo thứ trong tuần và tháng/tuần lễ](charts/chart2_seasonal_index.png)

#### Biểu đồ 3: Hiệu suất Cụm cửa hàng, Tỷ lệ Tồn kho/Bán hàng (DOS) & Tác động Khuyến mãi
Đường dẫn: [`outputs/charts/chart3_cluster_promo_impact.png`](charts/chart3_cluster_promo_impact.png)

![Biểu đồ 3: Hiệu suất cụm cửa hàng, tồn kho và tác động khuyến mãi](charts/chart3_cluster_promo_impact.png)

---

## Phần 2: Nhận định chuyên sâu kèm minh chứng số liệu

### Nhận định 1: Cầu bán lẻ vận hành theo quy luật "3 đỉnh – 1 đáy" rõ rệt nhưng lịch bổ sung hàng đang lệch pha cuối tuần và cao điểm Tết

- **Bằng chứng số liệu từ Sandbox:**
  - **Nhịp tuần:** Trên chuỗi POS 365 ngày sạch, 5 ngày đầu tuần (T2–T6) duy trì ổn định dưới mức trung bình năm với `Seasonal Index` từ **0.902** (Thứ 5) đến **0.922** (Thứ 2), trung bình **322.64 đv/ngày**. Ngược lại, **Thứ 7 (`SI = 1.206`, +20.6%)** và **Chủ nhật (`SI = 1.230`, +23.0%)** kéo sản lượng cuối tuần lên **426.54 đv/ngày** (**+32.20% sản lượng** và **+28.10% doanh thu** so với T2–T6). Tuy nhiên, tỷ lệ tồn kho ngày Thứ 7 lại ở mức thấp (**DOS = 1.382x**) trong khi Thứ 2 tồn dư vọt lên **1.413x**.
  - **Nhịp năm (3 đỉnh – 1 đáy):** Đường xu hướng CMA-21 tăng vọt lên đỉnh **552.1 đv/ngày** vào dịp Tết (đỉnh ngày `2024-01-28` đạt **950 đv** tại `WMT_HN_01`), sau đó ổn định quanh nền **331–348 đv/ngày**. Trên chuỗi 52 tuần, **Cao điểm 1 (Tết Tháng 01)** đạt `SI = 1.313` (**+31.34%**, dẫn đầu bởi 4 tuần `W2024_15`–`W2024_18` đạt **38,202–38,790 đv/tuần**); **Cao điểm 2 (Mùa Hè Tháng 05–06)** đạt `SI = 1.041–1.044` (đỉnh `W2024_35` đạt **33,527 đv** và `W2024_37` đạt **33,060 đv**); **Đáy năm (Tháng 07)** tụt mạnh xuống `SI = 0.892` (**-10.79%** trên chuỗi tuần và **-6.05%** trên chuỗi POS ngày).
  - **Phân hóa ngành hàng mùa lễ:** Trong 7 tuần Lễ/Tết (`+3.73%` toàn chuỗi), sức bật tập trung mạnh nhất vào `Thuc pham tuoi song` (**+4.62%**, từ 4,871.2 lên 5,096.1 đv/dòng) và `Do uong & Banh keo` (**+3.93%**), trong khi `Hoa my pham & Cham soc nha` gần như ít nhạy cảm (**+1.73%**).
- **Giải thích nguyên nhân vận hành & hành vi tiêu dùng số:**
  - Người tiêu dùng đô thị có thói quen mua sắm tích trữ giỏ hàng lớn (*stock-up mission*) vào cuối tuần, dịp cận Tết và cao điểm nắng nóng đầu hè (T5–T6), sau đó bước vào giai đoạn thắt chặt chi tiêu/nghỉ hè vào Tháng 7.
  - Về vận hành, việc áp dụng lịch đặt hàng đều theo tuần khiến lượng hàng bổ sung chưa đón đầu kịp cú nhảy **+32.2%** ngày T7–CN (đẩy đứt hàng cuối tuần lên **1.91 SKU/ngày**), đồng thời khi sức mua giảm đột ngột vào Thứ 2 và Tháng 7 (`DOS = 1.432x`, tồn kho TB **474.77 đv/ngày** — cao hơn cả mức trung bình tháng 6) lại gây ứ đọng vốn lưu động và tăng nguy cơ hủy hàng tươi sống.

---

### Nhận định 2: Nghịch lý "Đệm tồn kho đồng phẳng (Flat DOS ~1.40x)" khiến cả cụm siêu thị chủ lực lẫn cửa hàng ngoại thành cùng chịu tỷ lệ đứt hàng cao

- **Bằng chứng số liệu từ Sandbox:**
  - **Phân hóa sức mua rất mạnh giữa các cụm:** Trên chuỗi POS, `Urban_Supermarket` (`WMT_HN_01`) chiếm tới **45.38%** tổng sản lượng (**478.25 đv/ngày**, doanh thu TB **19.67 trđ/ngày**), cao gấp **1.50 lần** `Residential_MiniMart` (**318.69 đv/ngày**, 30.24%) và gấp **1.85 lần** `Suburban_Store` (**259.03 đv/ngày**, 24.38%). Tương tự, trên chuỗi 52 tuần, `Urban_High_Density` chiếm **55.43%** tổng sản lượng (**4,062.3 đv/dòng**) so với `Suburban_Residential` (**3,266.0 đv/dòng**, 44.57%).
  - **Nghịch lý tồn kho – đứt hàng:** Dù tốc độ bán chênh nhau gần gấp đôi, cả 3 cụm POS đều duy trì tỷ lệ tồn kho/bán hàng phẳng lì quanh **1.39x–1.41x**: `Urban_Supermarket` có DOS thấp nhất (**1.389x**) và chịu tần suất ngày đứt hàng cao nhất (**82.79% số ngày**, 227 SKU-days); nghịch lý hơn, `Suburban_Store` có sức bán thấp nhất nhưng lại có số SKU đứt hàng trung bình cao nhất chuỗi (**1.89 SKU/ngày**, 229 SKU-days, **80.99% số ngày**). Tính toàn chuỗi, có tới **290/365 ngày (79.45%)** phát sinh đứt hàng với tổng cộng **658 SKU-days**; riêng 19 ngày Tết, tỷ lệ đứt hàng là **100% số ngày** với **5.26 SKU/ngày** (100 SKU-days).
- **Giải thích nguyên nhân vận hành & hành vi tiêu dùng số:**
  - Hệ thống đặt hàng hiện hành đang phân bổ định mức tồn kho theo tỷ lệ tuyến tính cố định (~1.4 ngày bán) ở mức tổng cửa hàng thay vì tính *Safety Stock* theo độ biến thiên nhu cầu (`std` của `Urban_Supermarket` lên tới **105.0 đv**, gấp **2.1 lần** `Suburban_Store` là **49.8 đv**) và theo cấu trúc danh mục SKU chủ lực.
  - Với `Urban_Supermarket`, vòng quay hàng cực nhanh khiến đệm 1.39 ngày không chịu nổi cú sốc cuối tuần/Tết. Với `Suburban_Store`, khoảng cách xa Tổng kho (DC), tần suất giao hàng thưa hơn và sai lệch danh mục hàng hóa (tồn dư SKU chậm quay trong khi thiếu SKU thiết yếu) tạo ra tình trạng vừa chôn vốn (~362 đv tồn kho) vừa đứt hàng cục bộ nhiều nhất.

---

### Nhận định 3: Tác động thực chất của khuyến mãi bị thổi phồng bởi hiệu ứng mùa vụ và đang gây lãng phí chiết khấu trong cao điểm Tết

- **Bằng chứng số liệu từ Sandbox:**
  - **Bóc tách "ảo giác khuyến mãi" trên POS ngày:** So sánh thô cho thấy 53 ngày `promotion_active = 1` đạt **500.19 đv/ngày** (+52.91% sản lượng, +38.35% doanh thu so với 312 ngày không KM). Tuy nhiên, dữ liệu chứng minh **100% các ngày khuyến mãi ngoài Tết (34/34 ngày) đều rơi vào Cuối tuần** và **19/53 ngày còn lại rơi đúng Cao điểm Tết**. Khi so sánh có kiểm soát (*Cuối tuần Có KM ngoài Tết* vs *Cuối tuần Không KM ngoài Tết*): việc giảm giá **-9.52%** (`42,000 → 38,000 VND`) chỉ kéo sản lượng tăng thực chất **+17.13%** (từ **391.42 → 458.47 đv/ngày**; độ co giãn giá `ε = -1.80`) và tăng doanh thu ròng **+5.97%** (từ **16.44 → 17.42 trđ/ngày**).
  - **Rủi ro âm hiệu quả trên chuỗi 52 tuần:** Trên toàn chuỗi 416 dòng, 128 dòng có khuyến mãi áp dụng mức chiết khấu sâu bình quân **15.22%** (so với nền 1.31%) nhưng sản lượng chỉ tăng **+8.02%** (`3,575.9 → 3,862.7 đv/dòng`, `|ε| < 1`), cho thấy khuyến mãi diện rộng không bù đủ biên lợi nhuận bị cắt giảm.
  - **Lãng phí chiết khấu dịp Tết:** Trong tổng **106,040,000 VND** giá trị chiết khấu của 53 ngày khuyến mãi trên POS, có tới **43,688,000 VND (41.2%)** được chi trong 19 ngày Tết (`10,922 đv × 4,000 VND`) — đúng lúc nhu cầu tự nhiên đã đạt đỉnh và **100% số ngày đều cháy hàng 5.26 SKU/ngày**.
- **Giải thích nguyên nhân vận hành & hành vi tiêu dùng số:**
  - Chương trình khuyến mãi đang bị "chồng pha" lên đúng các khung thời gian có nhu cầu tự nhiên cao nhất (Cuối tuần và 4 tuần cận Tết `W2024_15`–`W2024_18` đang chiết khấu 13.6%–17.7%). Điều này vừa gây hiệu ứng *subsidizing existing demand* (trợ giá cho khách hàng vốn đã chắc chắn mua), vừa khuếch đại đột biến cầu vượt trần cung ứng làm bùng nổ đứt hàng, trong khi các khung thấp điểm (T3–T5 và Tháng 7) lại thiếu đòn bẩy kích cầu.

---

### Nhận định 4 (Bổ sung hạ tầng dữ liệu): Độ vênh chuẩn hóa Master Data đang chặn đứng khả năng liên kết dự báo đa cấp (POS ↔ Cửa hàng ↔ Ngành hàng)

- **Bằng chứng số liệu từ Sandbox:** Phép thử `INNER JOIN` giữa `wincommerce_pos_daily_demand.csv` và `wincommerce_store_cluster.csv` trả về **0 dòng (0.00% khớp)** trên cả `store_id` (`WMT_HN_01` vs `WCM_STR_001`) lẫn `store_cluster` (`Urban_Supermarket` vs `Urban_High_Density`). Trong khi đó, `wincommerce_seasonal_sales_series.csv` khớp 2/4 cụm với 20 cửa hàng nhưng thiếu hoàn toàn dữ liệu theo dõi cho 2 cụm còn lại (`Office_Express_CBD` — 10 cửa hàng có diện tích TB lớn nhất **152.0 m²** và `Rural_Township` — 10 cửa hàng có danh mục SKU cao nhất **2,617 SKU**).
- **Giải thích nguyên nhân vận hành:** Dữ liệu POS vận hành cửa hàng, hệ thống phân loại mặt bằng (Master Data) và hệ thống hoạch định mùa vụ theo ngành hàng đang sử dụng các bộ danh mục mã hóa rời rạc (Data Silos), làm mất khả năng tự động hóa phân bổ hàng từ cấp tổng công ty xuống từng điểm bán.

---

## Phần 3: Khuyến nghị hành động cho Ban Điều hành WinCommerce

Dựa trên 100% bằng chứng thực chứng từ Sandbox (nền doanh thu POS sạch **5.29 tỷ VND/năm**, giá trị tồn kho TB **20.27 triệu VND/ngày**, **658 SKU-days** đứt hàng và quỹ chiết khấu **106.04 triệu VND/năm**), đề xuất lộ trình hành động 4 trụ cột theo thứ tự ưu tiên **P1 → P3**:

| Ưu tiên | Hành động cụ thể theo Cụm cửa hàng / Mùa vụ | Nguồn lực cần thiết (Hệ thống POS/ERP, Nhân sự, Ngân sách) | Tác động tài chính & KPI kỳ vọng (dựa trên số liệu gốc) |
| :---: | :--- | :--- | :--- |
| **P1** *(Triển khai ngay — Quý tới)* | **Chuyển đổi sang Định mức Tồn kho Động (Dynamic Safety Stock) & Lịch châm hàng bất đối xứng (Asymmetric Replenishment):**<br>• **Theo nhịp tuần:** Tăng lượng châm hàng từ DC vào chiều T5/sáng T6 để nâng DOS đón đầu **T7–CN (`SI = 1.21–1.23`, cầu +32.2%)**, đồng thời hạ đơn đặt T2–T3 (`SI = 0.90–0.92`).<br>• **Theo cụm:** Nâng trần tồn kho an toàn cho `Urban_Supermarket` / `Urban_High_Density` (chiếm 45.4%–55.4% sản lượng, `std = 105 đv`); tăng tần suất châm hàng tinh gọn nhóm SKU bán chạy cho `Suburban_Store` (giảm đỉnh đứt hàng 1.89 SKU/ngày).<br>• **Theo mùa vụ:** Kích hoạt chế độ *Pre-Tet Surge* trước 4 tuần Tết (`W2024_15`–`W2024_18`, ưu tiên `Thuc pham tuoi song` +4.62% & `Do uong & Banh keo` +3.93%) và **hạ định mức tồn kho -10% vào Tháng 7** (`SI = 0.892`, đáy năm). | • **Hệ thống:** Cấu hình lại tham số *Reorder Point (ROP)* và *Seasonal Index* theo cụm/thứ trong module Inventory ERP/WMS & tích hợp cảnh báo đứt hàng theo thời gian thực từ POS.<br>• **Nhân sự:** Đội Demand Planning (2–3 chuyên viên), Quản lý Tổng kho DC và Cửa hàng trưởng 3 cụm.<br>• **Ngân sách:** Thấp (tận dụng hạ tầng ERP/POS hiện có; chi phí cấu hình rule & đào tạo vận hành). | • **Giảm cháy hàng & thu hồi doanh thu mất mát:** Đưa tỷ lệ ngày đứt hàng từ **79.45%** (100% dịp Tết) xuống mục tiêu **< 30%** (giảm 50–60% trên nền **658 SKU-days/năm**, đặc biệt cắt mạnh **100 SKU-days** đứt hàng dịp Tết nơi doanh thu đạt **21.84 trđ/ngày**).<br>• **Giải phóng dòng tiền:** Hạ DOS Tháng 7 từ **1.432x** xuống ~1.25–1.30x và giảm tồn dư Thứ 2 (`1.413x`) giúp giải phóng ước tính **8–12% vốn lưu động** trên nền tồn kho bình quân **20.27 trđ/ngày/chuỗi mẫu** (nhân rộng lên 40+ điểm bán mang lại dòng tiền rất lớn) và cắt giảm hao hụt hàng tươi sống. |
| **P1** *(Triển khai ngay — Trước mùa Tết)* | **Tái thiết kế Chiến lược Khuyến mãi theo độ co giãn cầu (Anti-Cannibalization Promo Strategy):**<br>• **Cắt giảm chiết khấu sâu dàn trải trong 19 ngày cao điểm Tết** (đang giảm -9.5% trên POS và 13.6%–17.7% trên chuỗi tuần dù cầu tự tăng +31% đến +86% và cháy hàng 100% ngày); chuyển sang cơ chế combo/giỏ quà bảo toàn đơn giá.<br>• **Dịch chuyển ngân sách khuyến mãi sang khung thấp điểm:** Áp dụng chương trình kích cầu mục tiêu (*Flash Deal / Hội viên Win*) vào **T3–T5 (`SI = 0.90–0.91`)** và **Tháng 7 (`SI = 0.89`)** cho nhóm co giãn giá cao (`|ε| ≥ 1.8` như mô hình cuối tuần POS) thay vì chiết khấu sâu 15% kém hiệu quả trên toàn danh mục (`+8.0%` sản lượng). | • **Hệ thống:** Kết nối dữ liệu POS + CRM/Loyalty để đo *Net Promo Uplift* (tách nhiễu cuối tuần/lễ) và theo dõi *Promo ROI* theo từng SKU trước khi phê duyệt ngân sách.<br>• **Nhân sự:** Phòng Trade Marketing, Pricing & Category Management phối hợp DA.<br>• **Ngân sách:** **0 đồng tăng thêm** (tái phân bổ lại quỹ chiết khấu hiện hữu **106.04 trđ/năm** trên tập POS mẫu, trọng tâm là khoản **43.69 trđ** chi dịp Tết). | • **Bảo vệ trực tiếp biên lợi nhuận gộp:** Giảm 40–50% chi phí chiết khấu không cần thiết trong 19 ngày Tết giúp tiết kiệm trực tiếp **~17.5–21.8 trđ** lợi nhuận ròng trên chuỗi POS mẫu (tương đương **~4.2–5.3% doanh thu Tết 415.04 trđ**), không làm suy giảm sản lượng bán nhờ cầu tự nhiên đang vượt cung.<br>• **San phẳng tải chuỗi cung ứng:** Kéo sản lượng ngày T3–T5 và Tháng 7 tăng thêm 5–8%, tăng vòng quay tồn kho và giảm áp lực quá tải nhân lực/vận tải cuối tuần. |
| **P2** *(Trung hạn — 1–2 tháng)* | **Chuẩn hóa Master Data & Xây dựng Bảng ánh xạ thống nhất (Single Source of Truth) giữa POS – Cửa hàng – Mùa vụ:**<br>• Ban hành bộ mã chuẩn duy nhất cho `store_id` và hệ phân cụm `store_cluster` xuyên suốt POS, ERP và hệ thống dự báo.<br>• Bổ sung luồng thu thập chuỗi doanh số tuần cho 2 cụm còn thiếu trong bảng mùa vụ là `Office_Express_CBD` (10 cửa hàng, diện tích TB **152 m²**) và `Rural_Township` (10 cửa hàng, **2,617 SKU/cửa hàng**).<br>• Thiết lập pipeline kiểm định tự động phát hiện & nội suy ngày khuyết POS theo chuẩn `Cluster × Day-of-Week` (MAPE 4.10%) để loại bỏ sai số dữ liệu đầu vào. | • **Hệ thống:** Data Warehouse / MDM (Master Data Management), tích hợp ETL tự động giữa POS, ERP và BI Dashboard.<br>• **Nhân sự:** Data Engineering (1–2 người), Data Governance & Supply Chain DA.<br>• **Ngân sách:** Trung bình (chi phí kỹ thuật tích hợp pipeline ETL và quản trị dữ liệu chuẩn). | • **Nâng độ chính xác dự báo toàn mạng lưới:** Cho phép nối 100% giao dịch POS với đặc tính vật lý 40 điểm bán (`floor_area_m2`, `skus_count`, `avg_daily_footfall`), mở khóa mô hình dự báo đa biến cho **Milestone 2**.<br>• **Loại bỏ rủi ro quyết định sai lệch:** Tránh sai số nội suy tới **16–40%** hoặc nhân bản dữ liệu **10x** (4,160 dòng) khi tổng hợp báo cáo điều hành. |
| **P3** *(Nâng cao — Quý 2–3)* | **Triển khai Predictive & Decision Support Agent tự động hóa đặt hàng theo Cụm & Ngành hàng:**<br>• Đưa mô hình dự báo chuỗi thời gian đa biến (tích hợp `Seasonal Index`, `is_weekend`, `is_tet_peak`, `price_index`, `promotional_discount_pct`) vào hệ thống gợi ý đặt hàng tự động (Auto-Replenishment) phân tầng theo 4 cụm cửa hàng và 4 ngành hàng cốt lõi.<br>• Gắn cảnh báo sớm (*Early Warning*) khi tồn kho dự kiến rơi dưới ngưỡng `1.5x` nhu cầu dự báo vào tuần lễ/cuối tuần hoặc vượt ngưỡng `1.4x` vào tuần thấp điểm. | • **Hệ thống:** Nền tảng AI/ML Forecasting Agent kết nối API 2 chiều với ERP/WMS và Dashboard điều hành của Cửa hàng trưởng.<br>• **Nhân sự:** Đội DA/DS (2 người), IT/Cloud và đại diện Vận hành chuỗi.<br>• **Ngân sách:** Trung bình – Cao (đầu tư hạ tầng vận hành mô hình và giám sát MLOps). | • **Tối ưu đồng thời Doanh thu – Tồn kho – Nhân lực:** Duy trì tỷ lệ sẵn có hàng hóa (On-Shelf Availability) > 95% xuyên suốt 2 mùa cao điểm (Tết T01 & Hè T05–06), rút ngắn chu kỳ chuyển đổi tiền mặt (*Cash Conversion Cycle*) và giảm giờ công lập đơn đặt hàng thủ công tại cửa hàng. |

---

*Báo cáo hoàn tất dựa trên 100% số liệu kiểm định thực chứng từ Python Sandbox (`outputs/m1_step1_audit.py` và `outputs/m1_step2_preprocess_decompose.py`). Toàn bộ tệp dữ liệu sạch, bảng chỉ số và biểu đồ đã sẵn sàng làm đầu vào trực tiếp cho Milestone 2 (Xây dựng mô hình dự báo nhu cầu & Decision Support Agent).*
