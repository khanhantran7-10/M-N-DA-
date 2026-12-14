# BÁO CÁO PHÂN TÍCH HIỆU SUẤT DANH MỤC SẢN PHẨM PNJ (KỲ 2024-10)

## Phần 1: Phương pháp phân tích và bảng số liệu kiểm chứng từ Sandbox

Báo cáo được thực hiện bằng Python Sandbox trên tệp `pnj_executive_kpi_snapshot.csv` kỳ `2024-10` (60 bản ghi, 11 cột), đối chiếu `DATA_DICTIONARY.md`. Dữ liệu sạch hoàn toàn: 0 giá trị khuyết thiếu, 0 trùng lặp, 0 lỗi khoảng trắng và 0 sai lệch phương sai từng dòng. Toàn bộ tỷ lệ tính gia quyền theo `product_line` và vượt qua 100% lệnh `assert` với 4 Control Totals gốc: doanh thu kế hoạch `2,451.88` tỷ VNĐ, doanh thu thực tế `2,446.70` tỷ VNĐ, lợi nhuận gộp `461.88` tỷ VNĐ và `88,376` khách VIP.

**Bảng đối chiếu tỷ trọng Doanh thu vs Lợi nhuận gộp theo `product_line` (Kỳ 2024-10)**

| `product_line` | `Revenue_Actual_Bil` | `Revenue_Budget_Bil` | `Revenue_Variance_Bil` | `Revenue_Share_%` | `Gross_Profit_Bil` | `Gross_Profit_Share_%` | `Gross_Margin_%` | `VIP_Customer_Count` |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| PNJSilver | 687.29 | 687.76 | -0.47 | 28.09% | 151.23 | 32.74% | 22.00% | 24,644 |
| Da Quy & Kim Cuong | 609.82 | 630.77 | -20.95 | 24.92% | 137.51 | 29.77% | 22.55% | 22,835 |
| Vang Tai Chinh | 606.92 | 598.61 | +8.31 | 24.81% | 11.90 | 2.58% | 1.96% | 22,253 |
| Trang Suc Vang | 542.67 | 534.74 | +7.93 | 22.18% | 161.24 | 34.91% | 29.71% | 18,644 |
| **GRAND TOTAL** | **2,446.70** | **2,451.88** | **-5.18** | **100.00%** | **461.88** | **100.00%** | **18.88%** | **88,376** |

---

## Phần 2: Nhận định chuyên sâu có dẫn chứng định lượng

1. **Nghịch lý Doanh thu vs Lợi nhuận gộp trong cơ cấu Product Mix:** Dòng doanh thu lớn nhất chưa chắc tạo lợi nhuận gộp lớn nhất vì biên lợi nhuận phân hóa mạnh. `PNJSilver` dẫn đầu doanh thu (`687.29` tỷ; `28.09%`) nhưng xếp #2 lợi nhuận gộp (`151.23` tỷ; `32.74%`, biên `22.00%`). Trái lại, `Trang Suc Vang` xếp #4 doanh thu (`542.67` tỷ; `22.18%`) song dẫn đầu #1 lợi nhuận gộp (`161.24` tỷ; `34.91%`, `Share_Gap_pp` `+12.73` pp) nhờ biên lõi `29.71%`. Ngược chiều, `Vang Tai Chinh` chiếm `24.81%` doanh thu (`606.92` tỷ) nhưng chỉ đóng góp `2.58%` lợi nhuận gộp (`11.90` tỷ; `Share_Gap_pp` `-22.23` pp) do biên siêu mỏng `1.96%`, kéo biên hợp nhất toàn PNJ xuống `18.88%`.

2. **Điểm nghẽn ngân sách tập trung vào Đá quý & Kim cương:** Tổng doanh thu hụt nhẹ `-5.18` tỷ (`99.79%` kế hoạch), nhưng `Da Quy & Kim Cuong` hụt sâu `-20.95` tỷ (`96.68%`), âm trên cả 5 vùng (sâu nhất Miền Trung `-5.91` tỷ, Miền Nam `-4.83` tỷ) và 3 kênh (`Retail_Stores` `-7.71` tỷ, `TT_ThuongMai` `-7.22` tỷ), dù biên thực tế đạt `22.55%` (vượt mục tiêu `+0.55` pp). Ngược lại, `Trang Suc Vang` vượt `+7.93` tỷ (`101.48%`), dẫn dắt bởi `Wholesale` (`+7.40` tỷ) và Miền Tây (`+6.40` tỷ, biên `30.22%`).

3. **Phân hóa hiệu suất lợi nhuận trên mỗi khách VIP:** Bình quân toàn hệ thống đạt `5.23` triệu VNĐ/khách VIP, song `Trang Suc Vang` (`18,644` khách) tạo `8.65` triệu VNĐ/khách — gấp hơn 16 lần `Vang Tai Chinh` (`0.53` triệu VNĐ trên `22,253` khách); `PNJSilver` và `Da Quy & Kim Cuong` đạt lần lượt `6.14` và `6.02` triệu VNĐ/khách.

---

## Phần 3: Khuyến nghị hành động cụ thể cho Ban quản lý PNJ

1. **Tái cấu trúc Product Mix và KPI thưởng theo lợi nhuận gộp:** Chuyển cơ chế thưởng từ chạy doanh số sang tăng trưởng `Gross_Profit_Bil`. Định vị `Vang Tai Chinh` là dòng hút lưu lượng, khóa biên không tụt dưới `2.00%` (Tây Nguyên `0.92%`, Miền Nam `1.73%`); nhân rộng tăng trưởng `Trang Suc Vang` từ `Wholesale` và Miền Tây sang `TT_ThuongMai` (`-0.31` tỷ) và Miền Trung (`-1.84` tỷ) để giữ biên mục tiêu `30.00%`.

2. **Chiến dịch CRM Cross-sell/Upsell tệp khách VIP:** Phân khúc `22,253` khách VIP `Vang Tai Chinh` trên CRM, áp dụng ưu đãi cá nhân hóa khi mua chéo `Trang Suc Vang` và `Da Quy & Kim Cuong`, nhằm đẩy `Gross_Profit_per_VIP_Mil` toàn công ty vượt mốc `5.23` triệu VNĐ.

3. **Cảnh báo hụt ngân sách theo dòng/kênh trên Dashboard BI:** Thiết lập cảnh báo tự động theo ma trận Sản phẩm × Vùng × Kênh để can thiệp ngay tại `Da Quy & Kim Cuong` (`Retail_Stores` Miền Nam `-3.62` tỷ, `Wholesale` Miền Bắc `-3.35` tỷ, `TT_ThuongMai` Miền Trung `-2.92` tỷ) và tối ưu `PNJSilver` Miền Tây (`-5.44` tỷ) mà vẫn giữ biên `22.00%`.
