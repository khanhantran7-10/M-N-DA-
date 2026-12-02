# BÁO CÁO PHÂN TÍCH PHÂN PHỐI DOANH THU THUẦN & NGOẠI LAI — PHÚC LONG POS

## 1. Phương pháp phân tích & Bảng chỉ số kiểm chứng từ Sandbox

Quy trình tiền kiểm định và phân tích thống kê được thực thi 100% bằng Python Sandbox trên tệp `phuclong_pos_orders.csv` (`n = 460`, tháng 10/2024). Kết quả xác nhận dữ liệu sạch hoàn toàn: `0` giá trị thiếu, `0` dòng trùng lặp, `0` giao dịch âm, công thức doanh thu thuần (`Net_Amount == Quantity * Unit_Price - Discount_Amount`) khớp **100%** và trùng khớp Control Totals: **460 đơn hàng**, **31,823,000 VNĐ** doanh thu thuần, **683 sản phẩm**, **47.4%** (`47.39%`) đơn qua app giao hàng.

Trên biến `Net_Revenue`, phân tích sử dụng thước đo tập trung, phân tán mẫu (`ddof = 1`), độ lệch `.skew()`, độ nhọn dư `.kurt()`, quy tắc hàng rào Tukey (`Upper_Bound = Q3 + 1.5*IQR`) và kiểm định độ nhạy theo mức chiết khấu (xem `bieu_do_phan_phoi_net_revenue.png`).

| Chỉ số | Giá trị | Ghi chú |
| :--- | --: | :--- |
| `Mean` | 69,180.43 VNĐ | Cao hơn Median +33.04% |
| `Median` (`Q2`) | 52,000.00 VNĐ | Trùng `Q1` và `Mode` |
| `Mode` | 52,000 VNĐ | 195 đơn (42.39%) |
| `Variance` | 1,591,490,248.18 VNĐ² | `ddof = 1` |
| `Std` | 39,893.49 VNĐ | `ddof = 1` |
| `IQR` | 44,000.00 VNĐ | `Q1 = 52,000`; `Q3 = 96,000` |
| `CV` | 57.67% | Biến thiên cao |
| `Skewness` | 1.4883 | Lệch phải mạnh |
| `Kurtosis` | 2.1472 | Đỉnh nhọn, đuôi dày |
| `Upper_Bound` | 162,000.00 VNĐ | `Lower_Bound = -14,000` |
| Outliers | 14 đơn (3.04%) | 2,793,000 VNĐ (8.78%) |
| `Mean_No_Outliers` | 65,089.69 VNĐ | `n = 446`; `Trimmed_5% = 66,077.29` |

## 2. Nhận định chuyên sâu có dẫn chứng định lượng

**Thứ nhất, phân phối doanh thu thuần biến thiên cao và lệch phải mạnh.** Hệ số biến thiên `CV = 57.67%` (`Std = 39,893.49 VNĐ`) phản ánh chênh lệch lớn giữa các đơn hàng. `Skewness = 1.4883` và `Kurtosis = 2.1472` cho thấy phân phối lệch phải mạnh, đỉnh nhọn và đuôi phải dày: `Q1`, `Median` và `Mode` cùng nằm tại **52,000 VNĐ** (khách lẻ mua 1 ly chiếm **66.96%** số đơn), trong khi đuôi phải kéo tới `Max = 208,000 VNĐ`.

**Thứ hai, đơn hàng số lượng lớn (Outliers) là nguyên nhân chính kéo lệch `Mean`, không phải giảm giá mạnh.** Chỉ **14 đơn Outliers** vượt `162,000 VNĐ` (`3.04%` số đơn; gồm 13 đơn 4 ly, 1 đơn 3 ly) đóng góp **8.78%** doanh thu thuần (`2,793,000 VNĐ`), kéo `Mean` tăng **+4,090.75 VNĐ** (`+6.28%` so với `Mean_No_Outliers = 65,089.69 VNĐ`, bằng `7.87%` `Median`) và đẩy `Mean` cao hơn `Median` tới **+33.04%**. Ngược lại, nhóm **Giảm mạnh (> 15%)** chỉ có **2 đơn** (`0.43%`, `Mean = 10,000 VNĐ`), không đủ kéo tụt trung bình; ngay ở nhóm **Không giảm giá (0%)** (`396` đơn, `86.09%`), độ lệch đã đạt `1.9819`, còn nhóm **Giảm nhẹ (0%–15%]** (`62` đơn, `13.48%`) đạt `Mean = 119,032.26 VNĐ` vì ưu đãi áp dụng cho đơn từ 2 ly trở lên.

**Thứ ba, rủi ro quản trị nếu dùng `Mean` giao KPI hoặc đặt ngưỡng khuyến mãi đại trà.** Áp KPI theo `Mean` (`69,180.43 VNĐ`) sẽ đánh giá sai sức mua thực của tệp khách lẻ (`52,000 VNĐ`), tạo áp lực phi thực tế lên cửa hàng ít đơn nhóm và làm giảm hiệu quả kích cầu Voucher.

## 3. Khuyến nghị hành động cho Ban quản lý Phúc Long

1. **Neo ngưỡng Min Order Value (MOV) theo `Median` và `Q3`:** Thiết kế Voucher upsell lấy mốc `Q3` (**96,000 VNĐ**) làm ngưỡng áp dụng cho tệp khách lẻ `52,000 VNĐ` (`66.96%` đơn) nhằm thúc đẩy mua thêm món thứ hai; đo lường qua tỷ lệ đơn vượt `96,000 VNĐ` và mức tăng `Median` hàng tháng.
2. **Tách tệp Outliers sang chương trình Group Ordering / B2B Catering:** Tách đơn nhóm từ 3–4 ly (`8.78%` doanh thu từ `3.04%` đơn) khỏi KPI bán lẻ B2C, áp dụng chiết khấu bậc thang theo số lượng để giữ khách nhóm mà không phá giá bán lẻ.
3. **Chuẩn hóa báo cáo BI hàng tuần:** Theo dõi song song `Median`, `Trimmed_Mean_5pct` (`66,077.29 VNĐ`), `CV` và tỷ trọng doanh thu Outliers nhằm loại bỏ nhiễu ngoại lai trong đánh giá hiệu suất cửa hàng.
