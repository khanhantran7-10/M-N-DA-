# BÁO CÁO QUẢN TRỊ CHÍNH SÁCH GIÁ – TẬP ĐOÀN TH (TH TRUE MILK)

## 1. Phương pháp phân tích & Bảng kiểm chứng từ Sandbox

Dữ liệu gồm 360 bản ghi bán hàng (`thtruemilk_regional_sales.csv`, 0% NULL, 0 trùng lặp) được `LEFT JOIN` theo `Product_SKU = SKU` với 25 SKU chuẩn (`thtruemilk_product_master.csv`). Kết quả giữ đúng 360 dòng, khớp 100% 5 chỉ số Control Totals: doanh thu kỳ trước **100,000.00 triệu VNĐ**, thực tế **91,500.00 triệu VNĐ**, chênh lệch **-8,500.00 triệu VNĐ** (-8.50%), sản lượng **255,741 thùng** và OOS bình quân **6.83%**.

| `Sales_Channel` | Sản lượng | Chênh lệch DT (tr.VNĐ) | Mean Disc. | Weighted Disc. | Mean ΔGiá (VNĐ) | Actual Margin | Margin Gap |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| TH True Mart | 88,449 | -1,825.66 (-5.50%) | 1.47% | 1.40% | -5,425 | 35.80% | -2.44 pp |
| **Modern Trade (MT)** | **78,044** | **-4,837.22 (-14.76%)** | **1.55%** | **1.57%** | **-5,475** | **35.73%** | **-2.51 pp** |
| General Trade (GT) | 89,248 | -1,837.12 (-5.40%) | 1.44% | 1.45% | -5,292 | 35.81% | -2.43 pp |
| **Toàn mạng** | **255,741** | **-8,500.00 (-8.50%)** | **1.49%** | **1.47%** | **-5,397** | **35.78%** | **-2.46 pp** |

**`Modern Trade (MT)`** chịu áp lực giảm giá sâu nhất: chiết khấu gia quyền **1.57%**, đơn giá giảm **-5,475 VNĐ/thùng** (-1.55%), hụt **-4,837.22 triệu VNĐ** doanh thu (chiếm **56.91%** tổng mức sụt giảm toàn mạng).

## 2. Nhận định chuyên sâu có dẫn chứng định lượng

- **Xói mòn biên lợi nhuận và nghịch lý giảm giá tại MT:** Cả 3 kênh đều thấp hơn biên mục tiêu **38.24%** từ **-2.43** đến **-2.51 điểm %** (toàn mạng đạt **35.78%**). Riêng MT hạ giá sâu nhất (`Weighted Discount` **1.57%**) nhưng doanh thu vẫn rơi **-14.76%** cùng tỷ lệ OOS cao nhất (**7.88%**, so với **6.35%** ở TH True Mart và **6.27%** ở GT), chứng minh hạ giá không cứu được sản lượng khi đứt hàng.
- **Xung đột kênh phân phối:** Kênh trực tiếp **TH True Mart** lẽ ra neo giữ giá niêm yết (`Base_Price`) lại có `Mean Discount` **1.47%** (**-5,425 VNĐ**) sâu hơn kênh đại lý GT (**1.44%**, **-5,292 VNĐ**), làm suy yếu chuẩn giá thương hiệu và kích hoạt nguy cơ GT đòi tăng chiết khấu.
- **Điểm nóng vùng và SKU tại MT:** Chiết khấu sâu nhất tập trung ở **Miền Trung** (**1.91%**, **-6,500 VNĐ**, `Margin Gap` **-2.69 điểm %**), **Tây Nguyên** (**1.59%**, **-5,700 VNĐ**) và **Miền Nam** (**1.48%**, DT giảm **-15.66%**). Ba SKU giảm sâu nhất là `TH_SKU_03` – Sữa chua ăn TH TopKid (**1.77%**), `TH_SKU_05` – Sữa tươi ít đường 110ml (**1.71%**) và `TH_SKU_01` – Sữa tươi 180ml (**1.68%**). Bản ghi sâu nhất `TH_REC_0160` (`TH_SKU_05`, Miền Nam) giảm **3.60%** (250,000 xuống 241,000 VNĐ; `Margin Gap` **-3.96 điểm %**) dưới cờ `COMPETITOR_PROMO_PRESSURE`.

## 3. Khuyến nghị hành động cho Tập đoàn TH

1. **Thiết lập Price Floor Alert trên ERP/DMS:** Tự động cảnh báo và khóa phê duyệt theo Kênh × Vùng × SKU khi chiết khấu vượt bình quân toàn mạng (**1.47%**), ưu tiên MT Miền Trung, Tây Nguyên và 3 SKU trọng điểm (`TH_SKU_03`, `TH_SKU_05`, `TH_SKU_01`).
2. **Tái cấu trúc Trade Promotion theo hiệu suất biên:** Thay cắt giá thẳng trên hóa đơn bằng khuyến mãi có điều kiện gắn biên mục tiêu **38.24%** (combo, tích điểm ứng dụng TH True Mart), đồng thời khôi phục giá chuẩn tại **TH True Mart** để dập tắt xung đột với GT và MT.
3. **Tối ưu tồn kho thời gian thực kéo giảm OOS:** Đồng bộ dữ liệu POS siêu thị MT vào DMS/ERP để bổ sung hàng tự động, đưa OOS toàn mạng **6.83%** (trọng tâm MT **7.88%**) về tiệm cận mức GT (**6.27%**), phục hồi doanh thu mà không hy sinh biên lợi nhuận.
