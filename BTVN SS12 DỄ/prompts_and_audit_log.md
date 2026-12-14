# NHẬT KÝ ĐIỀU PHỐI & KIỂM TOÁN DỮ LIỆU (PROMPTS & AUDIT LOG)

**Đề tài:** Phân tích hiệu suất bán lẻ trang sức PNJ theo vùng miền và kênh bán (Kỳ `2024-10`)  
**Dữ liệu nguồn:** `pnj_executive_kpi_snapshot.csv` & `DATA_DICTIONARY.md`  
**Nguyên tắc áp dụng:** Zero-Hallucination Policy (100% kiểm định, tổng hợp gia quyền, đối soát `assert` và đếm từ trong Python Sandbox)

---

## 1. Tổng hợp 3 lệnh điều phối (Orchestration Prompts)

### Lệnh Bước 1 — Khảo sát cấu trúc & Tiền kiểm định dữ liệu đầu vào
> Đọc `DATA_DICTIONARY.md` và `pnj_executive_kpi_snapshot.csv` (UTF-8) trong Python Sandbox (chưa tính KPI hay viết báo cáo); in cấu trúc bảng (số dòng, số cột, 11 cột, `dtypes`, giá trị `unique` của `region_code`, `sales_channel`, `product_line`, `month_period`); kiểm tra giá trị khuyết thiếu (`NaN/null`), bản ghi trùng lặp toàn phần và theo khóa tổ hợp, giá trị `<= 0`, khoảng trắng thừa ở cột chuỗi, và logic nội bộ từng dòng (`revenue_actual_bil - revenue_budget_bil` so với `revenue_variance_bil`); đối chiếu Control Totals bằng `assert` và in trạng thái `PASS` / `FAIL`, giữ nguyên vẹn dữ liệu gốc.

- **Script thực thi:** `scripts/step1_audit.py`
- **Kết quả:** Toàn bộ kiểm định chất lượng và 6/6 chỉ tiêu Control Totals đạt **PASS**.

### Lệnh Bước 2 — Tính toán bảng KPI gia quyền, đối soát chéo & truy tìm nguyên nhân gốc rễ
> Thực thi 100% trong Python Sandbox (giữ nguyên 60 bản ghi gốc, chỉ `.str.strip()` nếu phát hiện khoảng trắng thừa); nhóm dữ liệu theo `(region_code, sales_channel)` và tính các chỉ số gia quyền từ tổng nhóm (`Revenue_Actual_Bil`, `Revenue_Budget_Bil`, `Revenue_Variance_Bil`, `Budget_Achievement_%`, `Gross_Profit_Bil`, `Gross_Margin_%`, `VIP_Customer_Count`, `Rev_per_VIP_Mil`, không dùng `mean()` trên cột tỷ lệ sẵn có); thêm dòng `GRAND TOTAL`; chạy `assert` đối soát chéo với 4 Control Totals gốc; xuất tệp `pnj_kpi_by_region_channel.csv` và lưu mã nguồn tại `scripts/analyze_pnj_kpi.py`; phân tích phụ trợ Top 2 cao nhất/thấp nhất theo `Budget_Achievement_%`, `Gross_Margin_%`, `Rev_per_VIP_Mil` và cơ cấu doanh thu theo `product_line` (`Vang Tai Chinh` vs Trang sức) để lý giải nguyên nhân gốc rễ.

- **Script thực thi:** `scripts/analyze_pnj_kpi.py`
- **Tệp xuất:** `pnj_kpi_by_region_channel.csv` (16 dòng gồm 15 cặp vùng–kênh + 1 `GRAND TOTAL`)
- **Kết quả:** Đối soát chéo 4/4 chỉ tiêu Control Totals đạt **PASS**; xác nhận tương quan nghịch cực mạnh giữa tỷ trọng `Vang Tai Chinh` và `Gross_Margin_%` (`r = -0.9563`).

### Lệnh Bước 3 — Soạn báo cáo điều hành, kiểm đếm số từ & xuất nhật ký kiểm toán
> Dựa hoàn toàn trên số liệu Bước 2, soạn tệp `Bao_cao_phan_tich_PNJ.md` gửi Giám đốc Bán lẻ PNJ theo góc nhìn Quản trị kinh doanh số với cấu trúc bắt buộc 3 phần (Phương pháp & Bảng KPI kiểm chứng; 03 Nhận định chuyên sâu có dẫn chứng định lượng; 03 Khuyến nghị hành động gắn công cụ số: CRM phân khúc VIP, tối ưu Product Mix, Dashboard BI cảnh báo sớm); dung lượng phần văn bản bắt buộc từ 450–600 từ, kiểm chứng tự động bằng Python; đồng thời tạo tệp `prompts_and_audit_log.md` lưu 3 lệnh điều phối và bảng đối soát Control Totals.

- **Script kiểm đếm từ:** `scripts/verify_word_count.py`
- **Tệp xuất:** `Bao_cao_phan_tich_PNJ.md`, `prompts_and_audit_log.md`
- **Kết quả:** Số từ phần văn bản đạt **570 từ** (lọc ký hiệu Markdown) / **578 từ** (tách khoảng trắng) — **PASS** chuẩn 450–600 từ.

---

## 2. Kết quả kiểm định chất lượng dữ liệu (Bước 1 — `scripts/step1_audit.py`)

| Hạng mục kiểm định | Kết quả Python Sandbox | Trạng thái |
| :--- | :--- | :---: |
| Kích thước bảng (`shape`) | `60 dòng × 11 cột` | **PASS** |
| Giá trị khuyết thiếu (`NaN/null`) | `0` ô trên toàn bộ 11 cột (`0.00%`) | **PASS** |
| Bản ghi trùng lặp toàn phần & theo khóa tổ hợp | `0` dòng trùng toàn phần; `0` dòng trùng khóa `(region_code, sales_channel, product_line, month_period)` | **PASS** |
| Giá trị bất thường (`<= 0`) ở 4 cột số chính | `0` dòng (`revenue_budget_bil`, `revenue_actual_bil`, `gross_profit_bil`, `vip_customer_count` đều `> 0`) | **PASS** |
| Khoảng trắng thừa ở 4 cột văn bản | `0` dòng có khoảng trắng đầu/cuối hoặc khoảng trắng kép → không cần `.str.strip()` | **PASS** |
| Logic nội bộ `revenue_actual_bil - revenue_budget_bil` vs `revenue_variance_bil` | Sai số tuyệt đối lớn nhất `0.0000000000` (`0` dòng lệch) | **PASS** |
| Logic nội bộ `(gross_profit_bil / revenue_actual_bil) * 100` vs `gross_margin_actual_pct` | Sai số lớn nhất `0.000229` điểm % (do làm tròn hiển thị, `0` dòng lệch `> 0.01`) | **PASS** |

---

## 3. Bảng đối soát hai chiều Control Totals (Bước 1 & Bước 2 — `assert` Verification)

| Chỉ tiêu đối soát | Chuẩn (`DATA_DICTIONARY.md`) | Thực tế trên bảng thô (Bước 1) | Tổng từ bảng KPI 15 nhóm (Bước 2) | Chênh lệch so với chuẩn | Dung sai kiểm định | Trạng thái |
| :--- | ---: | ---: | ---: | ---: | :---: | :---: |
| Tổng số dòng (`Row Count`) | 60 dòng | 60 dòng | 15 nhóm (từ 60 dòng) | 0 | `0` | **PASS** |
| Tổng số cột (`Column Count`) | 11 cột | 11 cột | 10 cột KPI | 0 | `0` | **PASS** |
| `SUM(revenue_budget_bil)` | 2,451.88 tỷ VNĐ | 2,451.8800 tỷ VNĐ | 2,451.8800 tỷ VNĐ | +0.000000 | `1e-2` | **PASS** |
| `SUM(revenue_actual_bil)` | 2,446.70 tỷ VNĐ | 2,446.7000 tỷ VNĐ | 2,446.7000 tỷ VNĐ | +0.000000 | `1e-2` | **PASS** |
| `SUM(gross_profit_bil)` | 461.88 tỷ VNĐ | 461.8788 tỷ VNĐ | 461.8788 tỷ VNĐ | -0.001200 | `1e-2` | **PASS** |
| `SUM(vip_customer_count)` | 88,376 khách hàng | 88,376 khách hàng | 88,376 khách hàng | 0 | `0` | **PASS** |

---

## 4. Nhật ký kiểm đếm số từ tự động (`scripts/verify_word_count.py`)

| Chỉ tiêu kiểm đếm trên `Bao_cao_phan_tich_PNJ.md` | Giá trị đo được (Python) | Chuẩn yêu cầu | Trạng thái |
| :--- | ---: | :---: | :---: |
| Số từ phần **văn bản** (không tính bảng, lọc ký hiệu Markdown) | **570 từ** | 450 – 600 từ | **PASS** |
| Số từ phần **văn bản** (không tính bảng, tách khoảng trắng thô) | **578 từ** | 450 – 600 từ | **PASS** |
| Số từ phần **bảng KPI** (lọc ký hiệu Markdown) | 213 từ | — | Ghi nhận |
| **Tổng số từ toàn tệp** (văn bản + bảng, lọc ký hiệu Markdown) | 783 từ | — | Ghi nhận |
| **Tổng số từ toàn tệp** (văn bản + bảng, tách khoảng trắng thô) | 989 từ | — | Ghi nhận |

---

## 5. Danh mục sản phẩm bàn giao trong thư mục làm việc

1. `scripts/step1_audit.py` — Mã nguồn Python tiền kiểm định dữ liệu và đối soát Control Totals (Bước 1).
2. `scripts/analyze_pnj_kpi.py` — Mã nguồn Python tính bảng KPI gia quyền, đối soát chéo và phân tích nguyên nhân gốc rễ (Bước 2).
3. `scripts/verify_word_count.py` — Mã nguồn Python kiểm đếm số từ tự động cho báo cáo quản trị (Bước 3).
4. `pnj_kpi_by_region_channel.csv` — Bảng dữ liệu KPI đã kiểm chứng theo 15 cặp `(region_code, sales_channel)` và dòng `GRAND TOTAL`.
5. `Bao_cao_phan_tich_PNJ.md` — Báo cáo phân tích quản trị điều hành gửi Giám đốc Bán lẻ PNJ (đạt chuẩn 450–600 từ phần văn bản).
6. `prompts_and_audit_log.md` — Tệp tổng hợp lệnh điều phối và minh chứng đối soát Control Totals đạt trạng thái PASS.
