# BÁO CÁO PHÂN TÍCH CƠ CẤU DANH MỤC & BIÊN LỢI NHUẬN — PHÚC LONG

## 1. Phương pháp phân tích & Bảng số liệu kiểm chứng từ Sandbox

Báo cáo thực hiện 100% qua Python Sandbox từ `phuclong_pos_orders.csv` (460 dòng) và `phuclong_menu_items.csv` (35 dòng). Dữ liệu không khuyết (`Null=0`), không trùng lặp và khớp toàn vẹn 100% khi Left Join theo khóa `SKU` (`unmatched SKU=0`). Số liệu sau nối khớp tuyệt đối Control Totals: **460 đơn hàng**, **683 sản phẩm**, **31,823,000 VNĐ** doanh thu thuần (`Net_Amount`), tỷ lệ đơn giao hàng GrabFood/ShopeeFood đạt **47.4%** (218/460 đơn). Ghi chú: Top 2 doanh thu thực tế là `SKU_PL_23` và `SKU_PL_21` (`Specialty`), khác mô tả `SKU_PL_01`/`SKU_PL_02` trong từ điển dữ liệu.

|Category|SL (%)|Doanh thu thuần (VNĐ)|Tỷ trọng DT|Margin_Pct TB|Biên thực tế|
|:---|:---:|:---:|:---:|:---:|:---:|
|Specialty|421 (61.64%)|21,587,000|67.83%|73.08%|72.70%|
|Da Xay & Latte|51 (7.47%)|2,892,000|9.09%|73.14%|72.61%|
|Tra Trai Cay|40 (5.86%)|1,970,000|6.19%|77.58%|77.16%|
|Ca Phe|47 (6.88%)|1,780,000|5.59%|75.47%|75.45%|
|Bakery|44 (6.44%)|1,553,000|4.88%|54.23%|52.99%|
|Tra Sua|25 (3.66%)|1,151,000|3.62%|73.15%|72.89%|
|Tra Nguyen Ban|15 (2.20%)|515,000|1.62%|77.14%|76.70%|
|Topping|40 (5.86%)|375,000|1.18%|77.12%|76.00%|
|**TỔNG CỘNG**|**683 (100%)**|**31,823,000**|**100.00%**|**72.69%**|**72.27%**|

## 2. Nhận định chuyên sâu (Business Insights)

- **Lệch pha quy mô doanh thu và biên lợi nhuận:** `Specialty` giữ vai trò kéo doanh thu chủ lực (`67.83%`, `21,587,000 VNĐ`, lợi nhuận gộp `15,693,000 VNĐ`) với biên thực tế `72.70%`. Trong khi đó, hai nhóm biên cao nhất là `Tra Trai Cay` (`Margin_Pct` `77.58%`, thực tế `77.16%`) và `Tra Nguyen Ban` (`77.14%`, thực tế `76.70%`) chỉ đóng góp lần lượt `6.19%` và `1.62%` doanh thu, còn dư địa mở rộng lợi nhuận lớn.
- **Rủi ro biên lợi nhuận của `Bakery` trên App Delivery:** Kênh giao hàng chiếm `47.74%` doanh thu (`15,193,000 VNĐ`) nhưng có biên thực tế (`71.81%`, riêng `GrabFood` `71.41%`) thấp hơn kênh trực tiếp (`72.68%`) ngay cả khi chưa trừ phí sàn. Đáng lo ngại, `Bakery` có biên thực tế thấp nhất (`52.99%`, giảm `1.23` đpt do chiết khấu) lại phụ thuộc tới `64.91%` doanh thu vào GrabFood (`34.77%`) và ShopeeFood (`30.14%`), dễ bị bào mòn lợi nhuận ròng sau hoa hồng ứng dụng.
- **Phân hóa kênh và rò rỉ chiết khấu `Topping`:** `Ca Phe` (`72.47%` tại quán, biên thực tế `75.45%`) và `Tra Nguyen Ban` (`74.76%` tại quán, `0.00%` trên ShopeeFood) giữ lưu lượng tại chỗ tốt. Ngược lại, `Topping` chịu chiết khấu tới `6.25%` (mất `1.12` đpt biên) từ `26` đơn tách lẻ.

## 3. Khuyến nghị hành động cho Ban quản lý Phúc Long

1. **Thiết kế Combo nâng biên trên GrabFood/ShopeeFood:** Ngừng giảm giá lẻ `Bakery`; đóng gói Combo `Bakery` cùng `Tra Trai Cay` (`77.16%`) hoặc `Specialty` (`72.70%`) trên App Delivery để duy trì biên gộp giỏ hàng trên `72.27%`, bù đắp hoa hồng sàn.
2. **Đẩy bán nhóm biên lợi nhuận trên `75%`:** Tăng nhận diện `Tra Trai Cay` (`77.16%`), `Ca Phe` (`75.45%`) tại POS và mở bán `Tra Nguyen Ban` (`76.70%`) trên ShopeeFood (hiện `0.00%` doanh thu).
3. **Siết ngưỡng chiết khấu & chuẩn hóa POS:** Đặt giá trị đơn tối thiểu áp mã giảm giá nhằm hạ tỷ lệ chiết khấu `Topping` từ `6.25%` xuống dưới `2.0%`; đồng thời khắc phục lỗi gán trùng `Store_Format` (15/15 cửa hàng) và bóc tách rõ 20 mã `Specialty`.
