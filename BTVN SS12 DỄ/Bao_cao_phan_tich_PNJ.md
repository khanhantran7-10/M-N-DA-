# BÁO CÁO PHÂN TÍCH HIỆU SUẤT BÁN LẺ PNJ (KỲ 2024-10)

**Kính gửi:** Giám đốc Bán lẻ PNJ | **Người lập:** Chuyên viên BI

## Phần 1: Phương pháp phân tích và bảng số liệu kiểm chứng từ Sandbox

Báo cáo được thực thi 100% bằng Python trong Sandbox nhằm loại bỏ sai lệch số liệu. Dữ liệu `pnj_executive_kpi_snapshot.csv` (60 dòng × 11 cột) đạt chuẩn: 0 khuyết thiếu, 0 trùng lặp, giữ nguyên 100% bản ghi gốc. Mọi chỉ số tỷ lệ và bình quân theo 15 cặp vùng và kênh đều tính gia quyền từ tổng nhóm, đối soát chéo khớp 100% (PASS) với 4 Control Totals: doanh thu kế hoạch **2,451.88 tỷ**, thực tế **2,446.70 tỷ**, lợi nhuận gộp **461.88 tỷ VNĐ** và **88,376 khách VIP**.

| region_code | sales_channel | DT Thực tế (tỷ) | DT Kế hoạch (tỷ) | Chênh lệch (tỷ) | Hoàn thành (%) | LN Gộp (tỷ) | Biên gộp (%) | Khách VIP | DT/VIP (tr) |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Mien Bac | Retail_Stores | 147.41 | 144.46 | +2.95 | 102.04% | 27.31 | 18.53% | 5,549 | 26.57 |
| Mien Bac | TT_ThuongMai | 186.06 | 184.43 | +1.63 | 100.88% | 34.38 | 18.48% | 7,337 | 25.36 |
| Mien Bac | Wholesale | 170.11 | 174.26 | -4.15 | 97.62% | 27.42 | 16.12% | 6,595 | 25.79 |
| Mien Nam | Retail_Stores | 212.92 | 220.07 | -7.15 | 96.75% | 43.64 | 20.49% | 7,493 | 28.42 |
| Mien Nam | TT_ThuongMai | 133.89 | 133.83 | +0.06 | 100.04% | 29.92 | 22.34% | 4,570 | 29.30 |
| Mien Nam | Wholesale | 157.36 | 152.17 | +5.19 | 103.41% | 28.67 | 18.22% | 5,604 | 28.08 |
| Mien Tay | Retail_Stores | 183.09 | 183.97 | -0.88 | 99.52% | 28.94 | 15.80% | 6,219 | 29.44 |
| Mien Tay | TT_ThuongMai | 127.32 | 129.76 | -2.44 | 98.12% | 22.26 | 17.49% | 4,139 | 30.76 |
| Mien Tay | Wholesale | 224.83 | 223.59 | +1.24 | 100.55% | 46.49 | 20.68% | 7,688 | 29.24 |
| Mien Trung | Retail_Stores | 171.41 | 171.63 | -0.22 | 99.87% | 34.60 | 20.19% | 6,117 | 28.02 |
| Mien Trung | TT_ThuongMai | 166.81 | 170.96 | -4.15 | 97.57% | 35.93 | 21.54% | 6,353 | 26.26 |
| Mien Trung | Wholesale | 115.68 | 116.23 | -0.55 | 99.53% | 23.05 | 19.93% | 4,275 | 27.06 |
| Tay Nguyen | Retail_Stores | 178.66 | 175.69 | +2.97 | 101.69% | 37.99 | 21.27% | 6,512 | 27.44 |
| Tay Nguyen | TT_ThuongMai | 149.78 | 154.14 | -4.36 | 97.17% | 25.32 | 16.90% | 4,995 | 29.99 |
| Tay Nguyen | Wholesale | 121.37 | 116.69 | +4.68 | 104.01% | 15.95 | 13.14% | 4,930 | 24.62 |
| **GRAND TOTAL** | **ALL CHANNELS** | **2,446.70** | **2,451.88** | **-5.18** | **99.79%** | **461.88** | **18.88%** | **88,376** | **27.69** |

## Phần 2: Nhận định chuyên sâu có dẫn chứng định lượng

1. **Phân hóa tiến độ ngân sách:** Toàn hệ thống đạt **99.79%** (hụt **-5.18 tỷ**), chênh **7.26 điểm %** giữa đỉnh và đáy. `Wholesale` dẫn đầu (**100.82%**, **+6.41 tỷ**), nổi bật là `Tay Nguyen – Wholesale` (**104.01%**) và `Mien Nam – Wholesale` (**103.41%**). Ngược lại, `TT_ThuongMai` hụt sâu nhất theo kênh (**98.80%**, **-9.26 tỷ**); `Mien Nam – Retail_Stores` thấp nhất (**96.75%**, **-7.15 tỷ**) do cả ba dòng trang sức đều hụt mục tiêu (`Da Quy & Kim Cuong` **93.47%**, `PNJSilver` **93.96%**, `Trang Suc Vang` **95.16%**), kế đến là `Tay Nguyen – TT_ThuongMai` (**97.17%**).
2. **Product Mix chi phối biên gộp:** Biên gộp lệch **9.20 điểm %** giữa `Mien Nam – TT_ThuongMai` (**22.34%**) và `Tay Nguyen – Wholesale` (**13.14%**), tương quan nghịch mạnh với tỷ trọng `Vang Tai Chinh` (**r = -0.9563**). `Vang Tai Chinh` chiếm **24.81%** doanh thu nhưng biên chỉ **1.96%** (**2.58%** lợi nhuận gộp), còn ba dòng trang sức tạo **97.42%** lợi nhuận gộp (`Trang Suc Vang` **29.71%**, `Da Quy & Kim Cuong` **22.55%**, `PNJSilver` **22.00%**). `Tay Nguyen – Wholesale` biên đáy vì `Vang Tai Chinh` chiếm **48.09%** (`Mien Tay – Retail_Stores` **35.58%**, biên **15.80%**), trái ngược `Mien Nam` và `Mien Trung – TT_ThuongMai` giữ dưới **14%** (**13.98%**, **13.90%**) và trang sức trên **86%**.
3. **Khai thác tệp VIP chưa đồng đều:** `Rev_per_VIP_Mil` đạt **27.69 triệu/VIP**, chênh **6.14 triệu/VIP** giữa `Mien Tay – TT_ThuongMai` (**30.76 triệu**) và `Tay Nguyen – Wholesale` (**24.62 triệu**). `Mien Bac – TT_ThuongMai` có tệp VIP lớn thứ ba (**7,337 khách**) nhưng giá trị khai thác thấp thứ hai (**25.36 triệu/VIP**) do `Trang Suc Vang` chỉ chiếm **18.93%**.

## Phần 3: Khuyến nghị hành động cụ thể cho PNJ

1. **Phân khúc CRM kích hoạt upsell VIP:** Áp dụng phân khúc RFM trên CRM cho **7,337 VIP** (`Mien Bac – TT_ThuongMai`) và **4,930 VIP** (`Tay Nguyen – Wholesale`), tự động gửi ưu đãi chuyển đổi sang `Trang Suc Vang`, `Da Quy & Kim Cuong` nhằm đưa `Rev_per_VIP_Mil` vượt **27.69 triệu/VIP**.
2. **Tái cân bằng Product Mix theo biên:** Đặt trần `Vang Tai Chinh` dưới **25%** trong KPI thưởng tại `Tay Nguyen – Wholesale`, `Mien Tay – Retail_Stores`; nhân rộng kịch bản upsell `Trang Suc Vang` từ `Mien Nam – TT_ThuongMai` sang `Mien Nam – Retail_Stores` để xóa hụt **-7.15 tỷ** và đưa biên gộp vượt **18.88%**.
3. **Dashboard BI cảnh báo sớm theo tuần:** Đồng bộ dữ liệu POS lên Dashboard, kích hoạt cảnh báo tự động (mức vàng dưới **98%**, mức đỏ dưới **97%**) theo dòng sản phẩm tại `Mien Nam – Retail_Stores`, `Tay Nguyen – TT_ThuongMai` và `Mien Trung – TT_ThuongMai` để điều phối tồn kho kịp thời.
