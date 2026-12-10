# PHIẾU TRÌNH BÀY BÀI LÀM THỰC HÀNH
## Học phần: DA301 – Kỹ năng Phân tích Dữ liệu cùng AI Agent
### Session 10: Tư duy xây dựng Predictive & Decision Support Agent
### Doanh nghiệp nghiên cứu: Chuỗi Bán lẻ WinCommerce (WinMart / WinMart+)

---

## PHẦN 1: THÔNG TIN SINH VIÊN

| Hạng mục | Thông tin chi tiết |
| :--- | :--- |
| **Họ và tên** | [Điền họ tên của bạn] |
| **Mã số sinh viên (MSSV)** | [Điền MSSV] |
| **Lớp** | [Điền lớp] |
| **Ngày thực hiện** | 10/12/2026 |
| **Vai trò giả lập** | Chuyên viên Phân tích Dữ liệu (DA) phụ trách Chuỗi cung ứng tại WinCommerce |
| **Bộ dữ liệu nguồn** | `DATA_DICTIONARY.md`, `wincommerce_pos_daily_demand.csv` (365 dòng × 11 cột, năm 2024) |

---

## PHẦN 2: BẢNG KẾ HOẠCH BREAK TASK (4 NHIỆM VỤ)

| Task | Tên nhiệm vụ | Mục tiêu nghiệp vụ | Đầu vào (Input) | Kỹ thuật & Công cụ thực thi (ReAct + Python Sandbox) | Đầu ra bàn giao (Deliverables) | Tiêu chí nghiệm thu (DoD) |
| :---: | :--- | :--- | :--- | :--- | :--- | :--- |
| **Task 1** | Khảo sát dữ liệu, Kiểm định chất lượng, Làm sạch & Thiết kế Quy trình 5 bước | Chuẩn hóa dữ liệu chuỗi thời gian POS 2024 và kiến trúc hóa quy trình dự báo → đặt hàng PO. | `DATA_DICTIONARY.md`, `wincommerce_pos_daily_demand.csv` | Kiểm định tính liên tục ngày, Null/NaN, trùng lặp, ràng buộc kế toán/tồn kho, ngoại lai IQR; nội suy tuyến tính thời gian phân tầng theo `(store_id, is_weekend, promotion_active, is_tet_peak)`; vẽ sơ đồ Mermaid & lập bảng đặc tả 5 bước. | `outputs/task1_eda_cleaning.py`, `outputs/wincommerce_pos_daily_demand_clean.csv` | Đối soát `365 = 365 + 0`; `0` NaN/Null; khớp Control Totals (`360` ngày gốc = `126,800` đv); đầy đủ sơ đồ Mermaid + bảng 5 bước. |
| **Task 2** | Phân rã Chuỗi thời gian, Chỉ số Mùa vụ & Mô hình Baseline WMA | Định lượng chính xác hiệu ứng cuối tuần, cao điểm giáp Tết và tối ưu mô hình dự báo WMA. | `outputs/wincommerce_pos_daily_demand_clean.csv` | Phân rã nhân cổ điển ($Y_t = T_t \times S_t \times E_t$, chu kỳ 7 ngày); tính chỉ số mùa vụ Cuối tuần/Ngày thường, tăng trưởng Giáp Tết & bảng Weekly Seasonal Index 52 tuần; grid search bộ trọng số WMA tăng nghiêm ngặt $w_1 < w_2 < w_3$. | `outputs/task2_seasonality_wma.py`, `outputs/task2_seasonal_wma_results.csv`, `outputs/task2_weekly_seasonal_index.csv` | Định lượng rõ % chênh lệch cuối tuần và hệ số tăng trưởng Tết; xuất đủ bảng Weekly Seasonal Index & tệp dự báo mẫu 365 ngày. |
| **Task 3** | Đánh giá Chuẩn sai số (MAE / RMSE / MAPE / Bias) & Chọn Champion Model | Xây dựng bảng xếp hạng đối chứng khách quan để chọn mô hình vận hành chuẩn và xác định vùng suy giảm độ chính xác dịp Tết. | `outputs/wincommerce_pos_daily_demand_clean.csv`, `outputs/task2_seasonal_wma_results.csv` | Chạy đối chứng 9 mô hình (Global Naive, Seasonal Naive, Global WMA, Store Naive, Store SMA, Store SES, Store WMA, Seasonal Store SES, Seasonal Store WMA) trên cùng cửa sổ $n=356$ ngày; tách sai số Ngoài Tết vs Cao điểm Tết. | `outputs/task3_model_benchmarks.csv` *(tích hợp thực thi trong `outputs/task4_whatif_simulation.py`)* | Có đủ MAE, RMSE, MAPE, Bias, Error Std cho cả 9 mô hình trên cùng cửa sổ kiểm định; chỉ rõ Champion Model và SLA vận hành. |
| **Task 4** | Mô phỏng Kịch bản What-If Cao điểm Tết & Xuất bản Khung Quyết định | Chuyển đổi dự báo thành Safety Stock, ROP, lệnh PO theo 3 kịch bản (`Bear +2%`, `Base +8%`, `Bull +20%`), định lượng rủi ro tài chính và tổng hợp báo cáo Minto Pyramid. | Kết quả thực chứng từ Task 1, 2, 3 (`clean.csv`, `task2_seasonal_wma_results.csv`) | Mô phỏng 3 kịch bản Tết (19 ngày), tính $SS = Z \cdot \sigma_D \cdot \sqrt{L}$, $\text{ROP}$, $\text{PO}$, phân bổ theo 3 cụm cửa hàng, lập ma trận rủi ro tài chính chéo 3×3 (vốn ứ đọng/xả hàng vs mất doanh thu/lãi gộp), viết tài liệu chuẩn Minto Pyramid. | `outputs/task4_whatif_simulation.py`, `outputs/task4_whatif_scenarios.csv`, `outputs/task4_financial_risk_matrix.csv`, `outputs/task4_cluster_po_allocation.csv`, `wincommerce_predictive_framework.md` | Hoàn chỉnh 3 kịch bản có công thức minh bạch; lượng hóa rõ rủi ro dòng tiền/doanh thu; xuất bản đúng tên tệp khung dự báo theo Minto Pyramid. |

---

## PHẦN 3: KẾT QUẢ THỰC THI CHI TIẾT 4 NHIỆM VỤ

### NHIỆM VỤ 1: KHẢO SÁT CHẤT LƯỢNG DỮ LIỆU, LÀM SẠCH & THIẾT KẾ QUY TRÌNH 5 BƯỚC

#### 1.1. Kỹ thuật xử lý & Số liệu thực chứng từ Python Sandbox
- **Khảo sát & Kiểm tra chất lượng dữ liệu gốc (`wincommerce_pos_daily_demand.csv`):**
  - Kích thước: **365 dòng × 11 cột** (`2024-01-01` → `2024-12-30`, 365 ngày liên tục tăng đơn điệu, 0 ngày trùng lặp, 0 dòng trùng lặp hoàn toàn, 0 lỗi định dạng ngày). *Ghi chú:* Năm 2024 là năm nhuận (366 ngày) nên `2024-12-31` nằm ngoài phạm vi 365 ngày đúng như đặc tả `DATA_DICTIONARY.md`.
  - Đối chiếu Control Totals với `DATA_DICTIONARY.md`: **360 ngày hợp lệ**, tổng sản lượng bán = **`126,800` đơn vị** (**khớp 100%**).
  - Giá trị Null/NaN: Đúng **5 dòng** (`1.37%`) khuyết đồng thời `daily_units_sold` và `daily_revenue_vnd` (`2024-02-15`, `2024-04-22`, `2024-07-17`, `2024-09-17`, `2024-11-11` — tất cả là ngày thường không KM, không Tết, đơn giá `42,000 VNĐ`).
  - Kiểm định logic nghiệp vụ: **0 giá trị âm** ở mọi cột số; **0 sai lệch doanh thu** (`max(|units × price - revenue|) = 0.00 VNĐ`); **0 dòng** vi phạm `inventory_units < daily_units_sold`; tỷ số `inventory_units / daily_units_sold` trên 360 ngày gốc nằm trong biên `[1.148, 1.650]` (TB `1.397`).
  - Kiểm định ngoại lai IQR 1.5x theo từng `store_cluster`: Phát hiện **13 điểm cao** (`Urban_Supermarket`: 4, `Residential_MiniMart`: 3, `Suburban_Store`: 6) — **100% (13/13)** đều nằm trong 19 ngày giáp Tết (`is_tet_peak = 1`, `2024-01-22` → `2024-02-09`) → là **tín hiệu mùa vụ thật**, giữ nguyên toàn bộ.
- **Quy tắc làm sạch & Bù đắp bán lẻ:**
  - Áp dụng **Nội suy tuyến tính theo trục thời gian phân tầng theo `(store_id, is_weekend, promotion_active, is_tet_peak)`** (làm tròn nguyên) và tính lại `daily_revenue_vnd = daily_units_sold × unit_price_vnd`:

| Ngày | `store_id` | `store_cluster` | `daily_units_sold` (Nội suy) | `daily_revenue_vnd` (Tính lại) | `inventory_units` | Tỷ số Tồn/Bán (Biên chuẩn `1.148–1.650`) |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: |
| `2024-02-15` | `WMT_HN_01` | `Urban_Supermarket` | **435** | 18,270,000 | 579 | **1.331** (Đạt) |
| `2024-04-22` | `WMP_HCM_02` | `Residential_MiniMart` | **278** | 11,676,000 | 438 | **1.576** (Đạt) |
| `2024-07-17` | `WMT_HN_01` | `Urban_Supermarket` | **390** | 16,380,000 | 538 | **1.379** (Đạt) |
| `2024-09-17` | `WMT_DN_03` | `Suburban_Store` | **216** | 9,072,000 | 290 | **1.343** (Đạt) |
| `2024-11-11` | `WMT_HN_01` | `Urban_Supermarket` | **410** | 17,220,000 | 611 | **1.490** (Đạt) |

- **Báo cáo đối soát bắt buộc:** `Tổng dòng gốc (365) = Tổng dòng sạch (365) + Tổng dòng cách ly (0)` → **PASS**; `0` giá trị `NaN/Null`; tổng sản lượng sạch 365 ngày = **`128,529` đơn vị** (`126,800` gốc + `1,729` bù đắp); tổng doanh thu sạch = **`5,292,178,000` VNĐ**.

- **Sơ đồ Quy trình 5 bước Dự báo Nhu cầu Bán lẻ WinCommerce (Mermaid):**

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

- **Bảng Đặc tả Kỹ thuật 5 bước:**

| Bước | Đầu vào (Input) | Kỹ thuật xử lý | Đầu ra (Output) | Tác động quản trị tồn kho |
| :--- | :--- | :--- | :--- | :--- |
| **1. Khảo sát chuỗi thời gian** | POS thô, `DATA_DICTIONARY.md`, lịch khuyến mãi/Tết. | Kiểm định liên tục, Null, âm, logic tồn kho & doanh thu; nội suy phân tầng theo cửa hàng & chế độ; giữ nguyên đỉnh Tết thật. | `wincommerce_pos_daily_demand_clean.csv` (0 NaN), báo cáo đối soát dòng. | Loại bỏ dữ liệu rác mà không cắt mất đỉnh mùa vụ Tết, tránh đặt thiếu hàng cao điểm. |
| **2. Phân tích Trend / Seasonality / Noise** | Chuỗi sạch 365 ngày + cờ `is_weekend`, `is_tet_peak`, `promotion_active`. | Phân rã nhân cổ điển ($m=7$); tính chỉ số mùa vụ thứ/tuần; đo hệ số nâng nhu cầu theo cụm. | Chuỗi $T_t, S_t, E_t$; bảng Weekly Seasonal Index 52 tuần. | Tách biến động quy luật khỏi nhiễu ngẫu nhiên, giảm Hiệu ứng Roi da (Bullwhip Effect). |
| **3. Lựa chọn mô hình Baseline** | Chuỗi sạch có gắn hệ số mùa vụ. | Huấn luyện đối chứng Naive, Seasonal Naive, SMA, SES, WMA; tối ưu trọng số tăng dần $w_1 < w_2 < w_3$. | Dự báo $\hat{Y}_t$ các mô hình & trọng số tối ưu $w^*=[0.10,0.35,0.55]$. | Tạo chuẩn đối chứng minh bạch, dễ vận hành tự động hằng ngày tại từng cụm cửa hàng. |
| **4. Đo lường sai số MAE / RMSE / MAPE** | Thực bán $y_t$ vs dự báo $\hat{y}_t$ trên tập đối chứng $n=356$. | Tính MAE, RMSE, MAPE, Bias, Error Std; tách đánh giá Ngoài Tết vs Cao điểm Tết. | Bảng xếp hạng 9 mô hình & chuẩn SLA sai số (`MAPE ≤ 8%` thường / `≤ 12%` Tết). | Giảm RMSE trực tiếp hạ vốn tồn kho an toàn; kiểm soát Bias ngăn thiếu hàng cục bộ cuối tuần. |
| **5. Chuyển đổi thành Quyết định PO** | Dự báo Tết, $\sigma_D$, tồn đầu kỳ $I_0$, $L=3$ ngày, CSL ($Z$), COGS & giá bán. | Mô phỏng What-If 3 kịch bản; tính $SS, \text{ROP}, \text{PO}$ & ma trận rủi ro tài chính 3×3. | Kế hoạch PO 2 đợt (`Base PO` + `Surge Option`) & phân bổ theo cụm. | Cân bằng giữa chi phí lưu kho/xả hàng sau Tết và doanh thu mất mát do cháy hàng. |

#### 1.2. Câu lệnh Prompt đã dùng, Tool kích hoạt & Nhận xét kiểm chứng ReAct Loop
- **Prompt đã sử dụng:** Yêu cầu đóng vai DA Chuỗi cung ứng WinCommerce, tuân thủ ReAct trên Python Sandbox: đọc `DATA_DICTIONARY.md` & `wincommerce_pos_daily_demand.csv`, kiểm tra toàn diện chất lượng dữ liệu, làm sạch & đối soát bắt buộc, vẽ sơ đồ Mermaid 5 bước, lập bảng đặc tả và lưu code tại `outputs/task1_eda_cleaning.py`.
- **Công cụ (Tools) kích hoạt:** `read_file` (đọc từ điển & kiểm tra dòng CSV), `run_command` (liệt kê tệp, chạy script Python kiểm tra chất lượng & đối soát), `write_file` (tạo mã nguồn `outputs/task1_eda_cleaning.py`).
- **Nhận xét kiểm chứng ReAct Loop:**
  - *Vòng 1 (Phát hiện sai lệch đường dẫn):* Khi gọi đọc `datasets/DATA_DICTIONARY.md`, hệ thống trả lỗi không tồn tại → **Observation** phát hiện tệp nằm ngay thư mục gốc → Agent tự thiết kế hàm `resolve_input_path()` hỗ trợ cả `datasets/` lẫn thư mục gốc.
  - *Vòng 2 (Phát hiện bẫy nội suy):* So sánh định lượng 3 phương pháp nội suy cho thấy nội suy tuyến tính toàn bảng gây vi phạm vật lý (`2024-09-17`: nội suy `346.5` > tồn kho `290`, tỷ số `0.837`), còn nội suy theo cửa hàng không tách chế độ bị kéo lệch bởi ngày cuối tuần kế cận (`2024-07-17`: `524.0`, tỷ số `1.027`). Nhờ kiểm chứng trên Sandbox, phương pháp nội suy phân tầng theo `(store_id, is_weekend, promotion_active, is_tet_peak)` đã đưa 5/5 điểm bù đắp về giữa biên vận hành chuẩn `1.331–1.576`.

#### 1.3. Business Insights gắn với bài toán Dòng tiền & Tồn kho WinCommerce
- Nếu bộ phận dữ liệu áp dụng quy tắc lọc ngoại lai máy móc (cắt bỏ các điểm > `Q3 + 1.5×IQR`), hệ thống sẽ xóa sạch **13/13 ngày đỉnh cao điểm Tết**, làm sai lệch nghiêm trọng dự báo mùa vụ năm sau và gây thiếu hàng hàng loạt ở 3 cụm điểm bán.
- Chuỗi POS thể hiện cấu trúc tỷ số dự trữ tồn kho/bán ra kỷ luật quanh mức `1.40x` (`1.15x–1.65x`), cho thấy quản trị dòng tiền ngày thường ổn định; rủi ro chỉ bùng phát khi đứt hàng tăng đột biến ở các giai đoạn sốc cầu (Tết, khuyến mãi sâu giảm giá từ `42,000` xuống `38,000 VNĐ`).

#### 1.4. Bảng tóm tắt minh chứng bàn giao (Nhiệm vụ 1)
| Tệp minh chứng | Quy mô / Cấu trúc | Kết quả kiểm chứng |
| :--- | :--- | :--- |
| `outputs/task1_eda_cleaning.py` | 301 dòng Python (15,797 bytes) | Chạy exit code `0`, vượt qua toàn bộ 4 câu lệnh `assert` đối soát |
| `outputs/wincommerce_pos_daily_demand_clean.csv` | 365 dòng × 11 cột (27,600 bytes) | `0` NaN/Null, `365 = 365 + 0`, tổng `128,529` đv / `5,292,178,000` VNĐ |

---

### NHIỆM VỤ 2: PHÂN RÃ CHUỖI THỜI GIAN, CHỈ SỐ MÙA VỤ & MÔ HÌNH BASELINE WMA

#### 2.1. Kỹ thuật xử lý & Số liệu thực chứng từ Python Sandbox
- **Phân rã chuỗi thời gian (Classical Multiplicative Decomposition, $m = 7$, $Y_t = T_t \times S_t \times E_t$):**
  - *Xu hướng ($T_t$):* Ổn định ngoài Tết (TB `340.91` đv/ngày, trung vị `339.29`), tăng vọt lên TB `554.98` đv/ngày và chạm đỉnh **`615.86` đv/ngày** trong cao điểm Tết.
  - *Mùa vụ theo thứ trong tuần ($S_{\text{dow}}$):* T2 (`0.9280`), T3 (`0.9045` — đáy tuần), T4 (`0.9166`), T5 (`0.9148`), T6 (`0.9130`), **T7 (`1.1972`)**, **CN (`1.2260` — đỉnh tuần)**.
  - *Nhiễu ($E_t$):* TB `0.9921`, độ lệch chuẩn `0.2281` (chủ yếu do biên độ xoay vòng giữa 3 cụm cửa hàng và 34 ngày khuyến mãi ngoài Tết).
- **Chỉ số Mùa vụ định lượng:**
  - **Cuối tuần (T7–CN) vs Ngày thường (T2–T6):** Toàn năm **`426.54`** vs **`322.49`** đv/ngày → **chênh lệch `+32.27%` (`1.3227x`)** *(ngoài Tết: **`+33.75%`**)*. Theo cụm: `Urban_Supermarket` **`+33.76%`**, `Residential_MiniMart` **`+33.41%`**, `Suburban_Store` **`+28.03%`**.
  - **Tăng trưởng Cao điểm Giáp Tết vs Tiêu chuẩn:**
    - 3 tuần giáp Tết (`W04–W06`, TB `3,860.33` đv/tuần) vs 49 tuần tiêu chuẩn 7 ngày (TB `2,381.20` đv/tuần): **`1.6212x` (`+62.12%`)**.
    - 2 tuần cao điểm trọn vẹn 7/7 ngày Tết (`W04–W05`, TB `4,116.00` đv/tuần): **`1.7285x` (`+72.85%`)**.
    - Cấp ngày (19 ngày `is_tet_peak=1` vs 346 ngày thường): `574.84` vs `339.90` đv/ngày → **`1.6912x` (`+69.12%`)**.
- **Trích yếu Bảng Hệ số Mùa vụ theo Tuần (Weekly Seasonal Index — đầy đủ 53 dòng tại `outputs/task2_weekly_seasonal_index.csv`):**

| Tuần | Khoảng ngày | Tổng SL (đv) | TB ngày (đv) | Weekly Seasonal Index | TB SKU đứt hàng/ngày | Phân loại |
| :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **W04** | `2024-01-22` – `2024-01-28` | **4,252** | **607.43** | **1.7250** | **5.86** | `Pre_Tet_Peak` (Cao nhất năm) |
| **W05** | `2024-01-29` – `2024-02-04` | **3,980** | **568.57** | **1.6146** | **6.14** | `Pre_Tet_Peak` (Đứt hàng cao nhất) |
| **W06** | `2024-02-05` – `2024-02-11` | **3,349** | **478.43** | **1.3587** | **2.86** | `Pre_Tet_Peak` (5/7 ngày Tết) |
| W31 | `2024-07-29` – `2024-08-04` | 2,594 | 370.57 | 1.0524 | 2.14 | `Standard_Week` (Cao nhất ngoài Tết) |
| W49 | `2024-12-02` – `2024-12-08` | 2,579 | 368.43 | 1.0463 | 1.57 | `Standard_Week` |
| W52 | `2024-12-23` – `2024-12-29` | 2,571 | 367.29 | 1.0430 | 1.43 | `Standard_Week` |
| W45 | `2024-11-04` – `2024-11-10` | 2,179 | 311.29 | 0.8840 | 1.71 | `Standard_Week` (Thấp nhất 52 tuần) |

- **Mô hình WMA tối ưu:** Áp dụng **Seasonal-Adjusted Store-Stratified WMA ($k=3$)** với bộ trọng số tăng nghiêm ngặt tối ưu qua tìm kiếm lưới $w^* = [0.10,\; 0.35,\; 0.55]$ (ưu tiên 55% cho chu kỳ gần nhất):
  $$\hat{Y}_{s,t} = S_{\text{dow}(t)} \times \left( 0.10 \cdot \frac{Y_{s,t-3}}{S_{\text{dow}(t-3)}} + 0.35 \cdot \frac{Y_{s,t-2}}{S_{\text{dow}(t-2)}} + 0.55 \cdot \frac{Y_{s,t-1}}{S_{\text{dow}(t-1)}} \right)$$
  Kết quả trên $n = 356$ ngày: **`MAE = 23.48`**, **`RMSE = 42.23`**, **`MAPE = 6.24%`**, **`Bias = +0.20`** (giảm 78.7% MAE so với Global WMA và 56.9% MAE so với Pure Store WMA).

#### 2.2. Câu lệnh Prompt đã dùng, Tool kích hoạt & Nhận xét kiểm chứng ReAct Loop
- **Prompt đã sử dụng:** Yêu cầu dùng tệp sạch chạy `outputs/task2_seasonality_wma.py` để phân rã chuỗi thời gian, tính chỉ số mùa vụ cuối tuần/giáp Tết, xuất bảng Weekly Seasonal Index, thiết lập mô hình WMA tối ưu trọng số, xuất `outputs/task2_seasonal_wma_results.csv` và đúc kết 2–3 Business Insights về rủi ro cháy hàng.
- **Công cụ (Tools) kích hoạt:** `write_file`, `run_command`, `read_file`.
- **Nhận xét kiểm chứng ReAct Loop:**
  - *Kiểm chứng môi trường:* Sandbox báo không có thư viện `statsmodels` → Agent chuyển sang cài đặt thuật toán phân rã nhân cổ điển thuần `pandas`/`numpy` tương đương toán học 100%, không bị gián đoạn.
  - *Kiểm chứng hiệu năng WMA:* Thử nghiệm cho thấy Global WMA bị `MAPE = 32.15%` do trộn 3 quy mô cửa hàng, và Pure Store WMA vẫn dự báo thiếu `+76.47` đv/ngày vào cuối tuần thường (`+135.06` đv/ngày vào cuối tuần Tết). Việc hiệu chỉnh khử mùa vụ theo $S_{\text{dow}}$ trước khi chạy WMA đã đưa sai lệch cuối tuần thường về gần `0` (`+0.34` đv/ngày) và hạ MAPE xuống `6.24%`.

#### 2.3. Business Insights gắn với bài toán Dòng tiền & Tồn kho WinCommerce
1. **Điểm nóng cháy hàng tại vùng cộng hưởng Cuối tuần × Giáp Tết:** 100% (19/19) ngày giáp Tết phát sinh đứt hàng; khi cuối tuần trùng Tết (4 ngày), sản lượng vọt lên TB **`734.50` đv/ngày** (đỉnh `950` đv) khiến số SKU cháy hàng tăng gấp **4.7 lần** ngày thường (`7.50` vs `1.58` SKU/ngày), trực tiếp làm thất thoát dòng tiền doanh thu giai đoạn biên lợi nhuận và lưu lượng khách cao nhất năm.
2. **Bẫy thiếu hàng cuối tuần khi đặt hàng theo WMA thuần:** Do T7–CN bán cao hơn T2–T6 từ `+28.0%` đến `+33.8%`, đặt PO theo trung bình trượt thuần sẽ luôn thiếu ~76 đv/ngày vào cuối tuần; cần nhân trước hệ số $S_{\text{Sat}} = 1.20$, $S_{\text{Sun}} = 1.23$ trong đơn đặt hàng phát từ Thứ 5.
3. **Độ trễ đầu kỳ Tết của WMA (`+179` đến `+279` đv/ngày trong 3 ngày đầu W04):** Mô hình chỉ nhìn quá khứ cần 2–3 chu kỳ để đuổi kịp bước nhảy Tết; do đó bắt buộc bổ sung kích hoạt **Event-Driven Uplift** (`1.62x–1.73x`) trước W04 từ 7–10 ngày.

#### 2.4. Bảng tóm tắt minh chứng bàn giao (Nhiệm vụ 2)
| Tệp minh chứng | Quy mô / Cấu trúc | Kết quả kiểm chứng |
| :--- | :--- | :--- |
| `outputs/task2_seasonality_wma.py` | 411 dòng Python (18,148 bytes) | Chạy exit code `0`, tối ưu lưới trọng số WMA thành công |
| `outputs/task2_seasonal_wma_results.csv` | 365 dòng × 21 cột (50,365 bytes) | Đầy đủ $T_t, S_t, E_t$, Weekly SI, 3 biến thể WMA và sai số |
| `outputs/task2_weekly_seasonal_index.csv` | 53 dòng × 13 cột (5,224 bytes) | Đủ 52 tuần đầy đủ (W01–W52) + W53 kèm `mean_stockout_sku` |

---

### NHIỆM VỤ 3: ĐO LƯỜNG CHUẨN SAI SỐ (MAE / RMSE / MAPE / BIAS) & CHỌN MÔ HÌNH VÔ ĐỊCH

#### 3.1. Kỹ thuật xử lý & Số liệu thực chứng từ Python Sandbox
Chạy đối chứng toàn diện **9 mô hình dự báo** trên cùng cửa sổ đánh giá chung **$n = 356$ ngày** (`outputs/task3_model_benchmarks.csv`):

| Hạng | Mô hình Dự báo | MAE (đv) | RMSE (đv) | MAPE (%) | Bias (`Actual - Pred`) | Độ lệch chuẩn sai số ($\sigma_e$) |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: |
| **1** | **Seasonal-Adjusted Store WMA ($k=3$, `[0.10, 0.35, 0.55]`)** | **23.48** | **42.23** | **6.24%** | **+0.20** | **42.29** |
| 2 | Seasonal-Adjusted Store SES ($\alpha = 0.55$) | 23.87 | 42.46 | 6.34% | +0.21 | 42.52 |
| 3 | Pure Store WMA ($k=3$, `[0.05, 0.45, 0.50]`) | 54.52 | 72.60 | 14.76% | +0.39 | 72.70 |
| 4 | Store SES ($\alpha = 0.50$) | 57.43 | 75.46 | 15.55% | +0.50 | 75.57 |
| 5 | Store SMA ($k=3$) | 57.46 | 76.39 | 15.57% | +0.45 | 76.50 |
| 6 | Store Naive ($Y_{s,t-1}$) | 70.42 | 92.71 | 19.24% | +0.37 | 92.84 |
| 7 | Global Daily WMA ($k=4$, `[0.10, 0.20, 0.30, 0.40]`) | 110.24 | 133.36 | 32.15% | +0.44 | 133.55 |
| 8 | Seasonal Naive ($Y_{t-7}$) | 148.55 | 173.81 | 40.44% | +0.53 | 174.05 |
| 9 | Global Naive ($Y_{t-1}$) | 149.75 | 177.10 | 41.54% | +0.09 | 177.35 |

- **Phân rã hiệu năng Champion Model theo chế độ:**
  - *Ngoài Tết ($n = 337$ ngày):* `MAE = 21.03`, `RMSE = 35.71`, **`MAPE = 5.92%`**, `Bias = -2.72`.
  - *Cao điểm Tết ($n = 19$ ngày):* `MAE = 66.88`, `RMSE = 103.94`, **`MAPE = 11.97%`**, **`Bias = +51.95`** (khẳng định bản chất dự báo thiếu ở đầu đợt sóng Tết và nhu cầu bắt buộc của kịch bản What-If + Safety Stock ở Nhiệm vụ 4).

#### 3.2. Câu lệnh Prompt đã dùng, Tool kích hoạt & Nhận xét kiểm chứng ReAct Loop
- **Prompt & Quy trình:** Yêu cầu chuẩn hóa bộ chỉ số sai số (MAE, RMSE, MAPE, Bias) từ kết quả thực chứng Nhiệm vụ 1–2 để thiết lập chuẩn sai số đầu vào cho mô phỏng What-If và Khung Dự báo WinCommerce.
- **Công cụ (Tools) kích hoạt:** `write_file`, `run_command` (thực thi module Part A trong `outputs/task4_whatif_simulation.py`).
- **Nhận xét kiểm chứng ReAct Loop:** Agent áp dụng đúng cửa sổ kiểm định chung (`common_mask`, $n = 356$) để đảm bảo so sánh công bằng (*apples-to-apples*) giữa các mô hình có độ trễ khởi động khác nhau ($k = 1, 3, 4, 7$), tránh thiên lệch đánh giá.

#### 3.3. Business Insights gắn với bài toán Dòng tiền & Tồn kho WinCommerce
- Hạ **RMSE từ `133.36` (Global WMA) và `72.60` (Pure Store WMA) xuống `42.23` (Seasonal Store WMA)** giúp giảm trực tiếp độ bất định sai số dự báo ($\sigma_e$) tới **42%–68%**, đồng nghĩa WinCommerce có thể cắt giảm mạnh lượng vốn lưu động phải chôn vào Tồn kho An toàn trong 49 tuần tiêu chuẩn mà vẫn duy trì tỷ lệ phục vụ `95%`.
- Khoảng cách giữa `MAPE Ngoài Tết (5.92%)` và `MAPE Tết (11.97%, Bias +51.95)` là cơ sở định lượng để Ban điều hành tách **2 ngưỡng SLA riêng biệt** (`≤ 8%` ngày thường, `≤ 12%` cao điểm lễ Tết) thay vì áp một ngưỡng cứng cho cả năm.

#### 3.4. Bảng tóm tắt minh chứng bàn giao (Nhiệm vụ 3)
| Tệp minh chứng | Quy mô / Cấu trúc | Kết quả kiểm chứng |
| :--- | :--- | :--- |
| `outputs/task3_model_benchmarks.csv` | 9 dòng × 8 cột (758 bytes) | Xếp hạng đầy đủ 9 mô hình trên cùng cửa sổ $n = 356$ ngày |

---

### NHIỆM VỤ 4: MÔ PHỎNG KỊCH BẢN WHAT-IF CAO ĐIỂM TẾT & KHUNG HỖ TRỢ QUYẾT ĐỊNH

#### 4.1. Kỹ thuật xử lý & Số liệu thực chứng từ Python Sandbox
- **Tham số thực chứng (19 ngày giáp Tết 2024):** $D_0 = 10,922$ đv, $\sigma_{D,0} = 177.51$ đv/ngày, giá Tết $P = 38,000$ VNĐ/đv, $I_{\text{opening}} = 455$ đv, Lead Time $L = 3$ ngày, biên lãi gộp `22%` (`COGS = 29,640` VNĐ, $C_u = 8,360$ VNĐ/đv), chi phí tồn dư/xả hàng `15% COGS` ($C_o = 4,446$ VNĐ/đv → Critical Fractile = `65.3%`).
- **Công thức:** $SS = Z \cdot (\sigma_{D,0} \cdot g) \cdot \sqrt{L}$; $\text{ROP} = \bar{D} \cdot L + SS$; $\text{PO} = \max(0, \hat{D}_{19\text{d}} + SS - I_{\text{opening}})$.

- **Bảng Mô phỏng 3 Kịch bản What-If Cao điểm Tết (19 ngày):**

| Kịch bản | Tăng trưởng | CSL / $Z$-score | Sản lượng dự báo | Doanh thu ước tính (VNĐ) | $\sigma_D$ ngày | Safety Stock ($SS$) | ROP (3 ngày) | **Khuyến nghị PO** | Ngân sách mua hàng PO (VNĐ) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Bear Case** | `+2%` | 90% / `1.2816` | **11,140 đv** | **423,320,000** | 181.06 | **402 đv** | 2,161 đv | **11,087 đv** | 328,618,680 |
| **Base Case** | **`+8%`** | **95% / `1.6449`** | **11,796 đv** | **448,248,000** | **191.71** | **546 đv** | **2,409 đv** | **11,887 đv** | **352,330,680** |
| **Bull Case** | `+20%` | 98% / `2.0537` | **13,106 đv** | **498,028,000** | 213.01 | **758 đv** | 2,827 đv | **13,409 đv** | 397,442,760 |

- **Phân bổ PO theo Cụm cửa hàng (Base Case `+8%`):** `WMT_HN_01` (`Urban_Supermarket`): Dự báo `5,878` / SS `300` / **PO `6,029` đv**; `WMP_HCM_02` (`Residential_MiniMart`): Dự báo `3,254` / SS `198` / **PO `3,286` đv**; `WMT_DN_03` (`Suburban_Store`): Dự báo `2,663` / SS `129` / **PO `2,652` đv**.
- **Tóm tắt Ma trận Rủi ro Tài chính Chéo (khi chốt đặt theo `Base PO = 11,887` đv):**
  - *Lệch sang Bear (`11,140` đv):* Dư **`1,202` đv** → **Ứ đọng `35,627,280` VNĐ vốn lưu động** | Chi phí lưu kho & xả hàng **`5,344,092` VNĐ**.
  - *Lệch sang Bull (`13,106` đv):* Thiếu **`764` đv** → **Mất doanh thu `29,032,000` VNĐ** | Mất lãi gộp trực tiếp **`6,387,040` VNĐ**.
  - *(So sánh biên cực đoan: Đặt Bear PO gặp Bull mất **`59.43 triệu VNĐ` doanh thu / `13.08 triệu VNĐ` lãi gộp**; đặt Bull PO gặp Bear chôn **`80.74 triệu VNĐ` vốn / `12.11 triệu VNĐ` chi phí xả hàng**).*

#### 4.2. Câu lệnh Prompt đã dùng, Tool kích hoạt & Nhận xét kiểm chứng ReAct Loop
- **Prompt đã sử dụng:** Yêu cầu chạy `outputs/task4_whatif_simulation.py` mô phỏng 3 kịch bản Tết (`Base +8%`, `Bull +20%`, `Bear +2%`), tính sản lượng, doanh thu, Safety Stock, PO, cảnh báo rủi ro tài chính và xuất bản tài liệu thiết kế hoàn chỉnh `wincommerce_predictive_framework.md` theo nguyên tắc Minto Pyramid.
- **Công cụ (Tools) kích hoạt:** `read_file` (kiểm tra thêm `wincommerce_store_cluster.csv` & `wincommerce_seasonal_sales_series.csv`), `write_file` (tạo `task4_whatif_simulation.py` và `wincommerce_predictive_framework.md`), `run_command` (chạy mô phỏng & đối soát toàn bộ CSV đầu ra).
- **Nhận xét kiểm chứng ReAct Loop:** Thay vì ước lượng tồn kho đầu kỳ hay biên độ dao động bằng cảm tính, Agent truy xuất trực tiếp tồn kho cuối ngày `19–21/01/2024` (`455` đv) và độ lệch chuẩn Tết thực chứng (`177.51` đv/ngày) từ dữ liệu sạch, đồng thời phát hiện thêm lợi ích **Risk Pooling (`14.8%`)** khi so sánh tổng SS tại 3 cửa hàng (`627` đv) với SS hợp nhất tại DC (`546` đv).

#### 4.3. Business Insights gắn với bài toán Dòng tiền & Tồn kho WinCommerce
- **Chiến lược Tối ưu Minimax Regret (Đặt hàng 2 đợt):** `Base PO = 11,887` đv là điểm cân bằng rủi ro tốt nhất (tổn thất tối đa chỉ `5.34–6.39 triệu VNĐ`, thấp hơn một nửa so với rủi ro cực đoan của Bear/Bull). Kết hợp ký trước **Flexible Surge Option `+1,522` đv** kích hoạt khi sức mua 3 ngày đầu W04 tăng `> +12%` giúp WinCommerce bảo vệ trọn vẹn dòng tiền vốn lưu động mà không đánh mất cơ hội doanh thu `Bull Case`.
- **Tập trung 35% Safety Stock tại Kho DC vùng (Risk Pooling):** Giúp giảm `14.8%` vốn chôn trong tồn kho an toàn và cho phép luân chuyển hàng nhanh sang cửa hàng có dấu hiệu chạm ngưỡng ROP trước.

#### 4.4. Bảng tóm tắt minh chứng bàn giao (Nhiệm vụ 4)
| Tệp minh chứng | Quy mô / Cấu trúc | Kết quả kiểm chứng |
| :--- | :--- | :--- |
| `outputs/task4_whatif_simulation.py` | 375 dòng Python (18,600 bytes) | Chạy exit code `0`, xuất đồng thời 4 bảng CSV đối chứng |
| `outputs/task4_whatif_scenarios.csv` | 3 dòng × 18 cột (805 bytes) | Đầy đủ chỉ tiêu 3 kịch bản `Bear / Base / Bull` |
| `outputs/task4_financial_risk_matrix.csv` | 9 dòng × 14 cột (1,090 bytes) | Ma trận rủi ro tài chính chéo 3×3 (vốn ứ đọng, xả hàng, mất doanh thu) |
| `outputs/task4_cluster_po_allocation.csv` | 9 dòng × 10 cột (893 bytes) | Phân bổ Safety Stock & PO chi tiết từng cụm điểm bán |
| `wincommerce_predictive_framework.md` | 200 dòng Markdown (28,074 bytes) | Chuẩn Minto Pyramid (SCQA + 4 trụ cột + Mermaid + bảng số liệu thật) |

---

## PHẦN 4: RÀ SOÁT & ĐỐI CHIẾU 4 TIÊU CHÍ DATA SANITY CHECK

| STT | Tiêu chí Data Sanity Check | Kết quả kiểm chứng thực tế bằng Python Sandbox | Trạng thái |
| :---: | :--- | :--- | :---: |
| **1** | **Đối soát số lượng bản ghi (`Dữ liệu gốc = Dữ liệu sạch + Cách ly`)** | `Tổng dòng gốc (365) = Tổng dòng sạch (365) + Tổng dòng cách ly (0)`. Khớp Control Totals `DATA_DICTIONARY.md` (`360` dòng gốc hợp lệ = `126,800` đv; sau nội suy 5 ngày = `128,529` đv / `5,292,178,000` VNĐ). | **ĐẠT (PASS)** |
| **2** | **Toàn vẹn dữ liệu (Không còn giá trị `NaN/Null` & lỗi logic)** | `clean_df.isnull().sum().sum() == 0` trên toàn bộ `365 × 11 = 4,015` ô; `0` giá trị âm; `0` sai lệch doanh thu (`max diff = 0.00 VNĐ`); `0` vi phạm `inventory_units < daily_units_sold`; 5/5 điểm nội suy nằm trong biên tỷ số tồn/bán chuẩn (`1.331–1.576`). | **ĐẠT (PASS)** |
| **3** | **Minh bạch số liệu 100% từ Python Sandbox (Không ước lượng thủ công)** | Toàn bộ số liệu từ đối soát, phân rã chuỗi, chỉ số mùa vụ tuần/thứ, xếp hạng 9 mô hình MAE/RMSE/MAPE/Bias, đến 3 kịch bản What-If & ma trận rủi ro 3×3 đều xuất trực tiếp từ 3 script `.py` thực thi thành công (exit code `0`) và lưu vết đầy đủ trong 7 tệp `.csv`. | **ĐẠT (PASS)** |
| **4** | **Trình bày Tài liệu Thiết kế chuẩn Nguyên tắc Kim tự tháp Minto** | Tệp `wincommerce_predictive_framework.md` mở đầu bằng Tầng 1 (SCQA & 3 Kết luận/Khuyến nghị điều hành ngay lập tức cho Ban Lãnh đạo Chuỗi cung ứng), theo sau bởi 4 Trụ cột chứng minh định lượng (Quy trình Mermaid 5 bước → Mùa vụ & WMA → Chuẩn sai số 9 mô hình → What-If & Rủi ro tài chính 3×3). | **ĐẠT (PASS)** |

---

## PHẦN 5: DANH MỤC TỆP ĐẦU RA NỘP BÀI (GOOGLE DRIVE / GITHUB)

### 5.1. Danh sách chính xác toàn bộ tệp trong thư mục `outputs/` (10 tệp)
1. `outputs/task1_eda_cleaning.py` — Mã nguồn Python Nhiệm vụ 1 (EDA, kiểm tra chất lượng, nội suy phân tầng & đối soát)
2. `outputs/wincommerce_pos_daily_demand_clean.csv` — Bộ dữ liệu POS sạch 365 ngày (`0` NaN/Null)
3. `outputs/task2_seasonality_wma.py` — Mã nguồn Python Nhiệm vụ 2 (Phân rã chuỗi thời gian, Seasonal Index & tối ưu WMA)
4. `outputs/task2_seasonal_wma_results.csv` — Kết quả phân rã và dự báo mẫu WMA 365 ngày
5. `outputs/task2_weekly_seasonal_index.csv` — Bảng Hệ số Mùa vụ theo tuần (52 tuần đầy đủ + W53)
6. `outputs/task3_model_benchmarks.csv` — Bảng đối chứng chuẩn sai số (MAE, RMSE, MAPE, Bias) của 9 mô hình
7. `outputs/task4_whatif_simulation.py` — Mã nguồn Python Nhiệm vụ 3–4 (Benchmarks, What-If Tết & Ma trận rủi ro tài chính)
8. `outputs/task4_whatif_scenarios.csv` — Bảng kết quả mô phỏng 3 kịch bản `Bear / Base / Bull` dịp Tết (19 ngày)
9. `outputs/task4_financial_risk_matrix.csv` — Ma trận rủi ro tài chính chéo 3×3 (vốn lưu động ứ đọng vs mất doanh thu)
10. `outputs/task4_cluster_po_allocation.csv` — Bảng phân bổ Tồn kho An toàn & Lượng đặt hàng PO theo 3 cụm cửa hàng

*(Lưu ý: Tệp `outputs/wincommerce_pos_quarantine.csv` không phát sinh do số dòng lỗi không thể giữ lại = `0` theo đúng kết quả đối soát `365 = 365 + 0`.)*

### 5.2. Danh sách tệp báo cáo tại thư mục gốc (2 tệp)
1. `wincommerce_predictive_framework.md` — Tài liệu Thiết kế Khung Dự báo & Hỗ trợ Quyết định chuẩn Minto Pyramid
2. `DA301_S10_Phieu_Trinh_Bay_Bai_Lam_[MSSV].md` — Phiếu trình bày bài làm thực hành hoàn chỉnh *(vui lòng thay `[MSSV]` ở tên tệp và điền Họ tên, MSSV, Lớp ở Phần 1 trước khi tải lên Google Drive/GitHub)*
