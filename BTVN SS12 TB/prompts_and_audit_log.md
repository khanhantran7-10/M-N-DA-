# NHẬT KÝ ĐIỀU PHỐI PROMPT & KIỂM TOÁN DỮ LIỆU (PROMPTS & AUDIT LOG)
## Bài tập: DA301_S12_BTVN_M2_BT2 — Phân tích Hiệu suất Danh mục Sản phẩm PNJ (Kỳ 2024-10)

---

## 1. Chuỗi 03 Prompt Điều phối Quy trình Phân tích trong Python Sandbox

### Prompt Bước 1 — Tiền kiểm định dữ liệu (Data Audit)
> **Mục tiêu:** Đọc `DATA_DICTIONARY.md` và `pnj_executive_kpi_snapshot.csv` (UTF-8), kiểm tra cấu trúc (60 dòng × 11 cột, `dtypes`, `unique`), kiểm toán chất lượng dữ liệu (khuyết thiếu, trùng lặp hoàn toàn & theo khóa tổ hợp, khoảng trắng thừa, giá trị `<= 0`, tính nhất quán `revenue_actual_bil - revenue_budget_bil == revenue_variance_bil`) và đối chiếu Control Totals bằng `assert` mà không sửa đổi dữ liệu gốc.
> - **Script thực thi:** `scripts/audit_m2_data.py`
> - **Kết quả:** Dữ liệu sạch hoàn toàn (0 null, 0 trùng lặp, 0 khoảng trắng thừa, 0 giá trị `<= 0`, max sai lệch phương sai dòng = `0.0000000000`), đạt **5/5 PASS** Control Totals.

### Prompt Bước 2 — Tổng hợp KPI gia quyền & Drill-down nguyên nhân gốc rễ
> **Mục tiêu:** Nhóm dữ liệu theo `product_line` trên đủ 60 bản ghi, tính toàn bộ 11 chỉ tiêu KPI cốt lõi theo phương pháp **gia quyền từ tổng nhóm** (tuyệt đối không dùng `mean()` trên tỷ lệ sẵn có), xếp hạng `Rank_Revenue` và `Rank_Gross_Profit`, bổ sung dòng `GRAND TOTAL`, chạy `assert` đối soát chéo 100%, phân tích nguyên nhân gốc rễ theo vùng/kênh/biên mục tiêu và xuất tệp `pnj_product_line_kpi.csv`.
> - **Script thực thi:** `scripts/analyze_pnj_product_line.py`
> - **Đầu ra:** `pnj_product_line_kpi.csv` (đã kiểm chứng chéo lại từ tệp CSV xuất ra, đạt **PASS** 100%).

### Prompt Bước 3 — Viết Báo cáo Quản trị & Kiểm định dung lượng từ
> **Mục tiêu:** Dựa hoàn toàn trên số liệu Sandbox từ Bước 2, biên soạn báo cáo điều hành `Bao_cao_phan_tich_PNJ_M2.md` theo đúng 3 phần bắt buộc (Phương pháp & Bảng số liệu; 03 Nhận định định lượng giải thích nghịch lý Doanh thu vs Lợi nhuận gộp; 03 Khuyến nghị gắn KPI Quản trị kinh doanh số), giới hạn dung lượng văn bản thuần **500–650 từ**, chạy script đếm từ xác minh và lưu nhật ký kiểm toán tại `prompts_and_audit_log.md`.
> - **Script kiểm tra dung lượng:** `scripts/check_report_wordcount.py`
> - **Đầu ra:** `Bao_cao_phan_tich_PNJ_M2.md` & `prompts_and_audit_log.md`.

---

## 2. Bảng Đối soát Control Totals (Trạng thái `PASS`)

Toàn bộ đối soát được thực thi tự động bằng lệnh `assert` trên dữ liệu gốc (Bước 1) và bảng KPI cộng dồn sau nhóm `product_line` (Bước 2):

| Chỉ tiêu đối soát | Giá trị thực tế (Sandbox) | Chuẩn Control Total (`DATA_DICTIONARY.md`) | Chênh lệch tuyệt đối | Dung sai cho phép | Trạng thái |
| :--- | ---: | ---: | ---: | ---: | :---: |
| Tổng số dòng bản ghi | 60 dòng | 60 dòng | 0 | `0` | **PASS** |
| Số cột cấu trúc | 11 cột | 11 cột | 0 | `0` | **PASS** |
| `SUM(revenue_budget_bil)` | 2,451.8800 tỷ VNĐ | 2,451.88 tỷ VNĐ | 0.000000 | `1e-2` | **PASS** |
| `SUM(revenue_actual_bil)` | 2,446.7000 tỷ VNĐ | 2,446.70 tỷ VNĐ | 0.000000 | `1e-2` | **PASS** |
| `SUM(revenue_variance_bil)` | -5.1800 tỷ VNĐ | -5.18 tỷ VNĐ | 0.000000 | `1e-2` | **PASS** |
| `SUM(gross_profit_bil)` | 461.8788 tỷ VNĐ | 461.88 tỷ VNĐ | 0.001200 | `1e-2` | **PASS** |
| `SUM(vip_customer_count)` | 88,376 khách hàng | 88,376 khách hàng | 0 | `0` | **PASS** |
| `SUM(Revenue_Share_%)` | 100.000000% | 100.00% | 0.00000000 | `1e-6` | **PASS** |
| `SUM(Gross_Profit_Share_%)` | 100.000000% | 100.00% | 0.00000000 | `1e-6` | **PASS** |

---

## 3. Tóm tắt Kết quả Phân tích Nguyên nhân Gốc rễ (Drill-down từ Python Sandbox)

### 3.1. Đối chiếu Cơ cấu Đóng góp & Sự đảo chiều Thứ hạng (Product Mix)
- **`Trang Suc Vang`** (**#4 Doanh thu** `542.67` tỷ / `22.18%` → **#1 Lợi nhuận gộp** `161.24` tỷ / `34.91%`): Chênh lệch tỷ trọng `Share_Gap_pp = +12.73` pp, biên gộp thực tế `29.71%` (chỉ thấp hơn mục tiêu `30.00%` là `-0.29` pp nhưng LN gộp thực tế vẫn vượt kế hoạch `+0.82` tỷ nhờ doanh thu vượt `+7.93` tỷ), hiệu suất khách VIP cao nhất (`8.65` triệu VNĐ/khách).
- **`PNJSilver`** (**#1 Doanh thu** `687.29` tỷ / `28.09%` → **#2 Lợi nhuận gộp** `151.23` tỷ / `32.74%`): `Share_Gap_pp = +4.65` pp, biên gộp đạt chuẩn mục tiêu `22.00%` (`+0.00` pp), hiệu suất VIP `6.14` triệu VNĐ/khách.
- **`Da Quy & Kim Cuong`** (**#2 Doanh thu** `609.82` tỷ / `24.92%` → **#3 Lợi nhuận gộp** `137.51` tỷ / `29.77%`): `Share_Gap_pp = +4.85` pp, biên gộp đạt `22.55%` (vượt mục tiêu `22.00%` là `+0.55` pp), hiệu suất VIP `6.02` triệu VNĐ/khách, nhưng doanh thu hụt mạnh khiến LN gộp hụt `-1.26` tỷ so với kế hoạch.
- **`Vang Tai Chinh`** (**#3 Doanh thu** `606.92` tỷ / `24.81%` → **#4 Lợi nhuận gộp** `11.90` tỷ / `2.58%`): `Share_Gap_pp = -22.23` pp, biên gộp siêu mỏng `1.96%` (dưới mục tiêu `2.00%` là `-0.04` pp), hiệu suất VIP chỉ `0.53` triệu VNĐ/khách — kéo biên gộp chung toàn PNJ về `18.88%`.

### 3.2. Điểm nghẽn Kéo hụt Ngân sách (`Revenue_Variance_Bil < 0`)
- **`Da Quy & Kim Cuong` (`-20.95` tỷ VNĐ — nguồn hụt chính toàn công ty):**
  - Âm đồng loạt trên **5/5 vùng**: Miền Trung (`-5.91` tỷ), Miền Nam (`-4.83` tỷ), Miền Bắc (`-4.72` tỷ), Tây Nguyên (`-3.44` tỷ), Miền Tây (`-2.05` tỷ).
  - Âm đồng loạt trên **3/3 kênh**: `Retail_Stores` (`-7.71` tỷ), `TT_ThuongMai` (`-7.22` tỷ), `Wholesale` (`-6.02` tỷ).
  - Tổ hợp kéo hụt sâu nhất: `Mien Nam × Retail_Stores` (`-3.62` tỷ), `Mien Bac × Wholesale` (`-3.35` tỷ), `Mien Trung × TT_ThuongMai` (`-2.92` tỷ), `Mien Bac × TT_ThuongMai` (`-2.84` tỷ), `Tay Nguyen × Retail_Stores` (`-2.48` tỷ).
- **`PNJSilver` (`-0.47` tỷ VNĐ — hụt nhẹ cục bộ):**
  - Tập trung hụt tại vùng Miền Tây (`-5.44` tỷ) và Miền Nam (`-1.36` tỷ); theo kênh chỉ âm ở `Retail_Stores` (`-4.13` tỷ).
  - Điểm hụt sâu nhất: `Mien Tay × Wholesale` (`-3.37` tỷ) và `Mien Nam × Retail_Stores` (`-3.35` tỷ).

### 3.3. Điểm sáng Tăng trưởng ở Dòng Biên cao & Cảnh báo Biên mỏng Vàng Tài Chính
- **Động lực vượt kế hoạch tại `Trang Suc Vang` (`+7.93` tỷ VNĐ):** Dẫn dắt bởi kênh `Wholesale` (`+7.40` tỷ, biên `29.96%`) và vùng Miền Tây (`+6.40` tỷ, biên `30.22%`); tổ hợp vượt tốt nhất là `Mien Tay × Wholesale` (`+3.81` tỷ, biên `30.40%`) và `Mien Nam × Wholesale` (`+2.45` tỷ, biên `30.08%`). Hai điểm cần cải thiện là Miền Trung (`-1.84` tỷ) và kênh `TT_ThuongMai` (`-0.31` tỷ).
- **Cảnh báo "Ảo giác Doanh thu" ở `Vang Tai Chinh` (`+8.31` tỷ VNĐ):** Vượt kế hoạch mạnh tại Miền Nam (`+5.01` tỷ) và Tây Nguyên (`+2.24` tỷ), nhưng biên gộp tại hai vùng này tụt sâu xuống chỉ còn `1.73%` và `0.92%` (thấp hơn mục tiêu `2.00%`).
