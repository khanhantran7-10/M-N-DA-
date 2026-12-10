# BÁO CÁO PHÂN TÍCH DỰ BÁO NHU CẦU WINCOMMERCE (BT2)

## Phần 1: Phương pháp phân tích và bảng số liệu kiểm chứng từ Sandbox

Từ `wincommerce_seasonal_sales_series.csv` (416 dòng, 11 cột, 0% Null, 0 trùng lặp, 0 giá trị âm), dữ liệu được gom theo `week_seq` từ 1 đến 52 (8 dòng/tuần = 4 ngành hàng × 2 cụm cửa hàng). Tổng sản lượng khớp tuyệt đối Control Total **1,524,294 đơn vị** (PASS 100%).

Bốn mô hình dự báo 1 bước (không rò rỉ dữ liệu tương lai) được đánh giá trên cùng cửa sổ 49 tuần (`W04–W52`):
- **Naive:** `F(t) = Y(t-1)`
- **WMA(3):** `F(t) = 0.5*Y(t-1) + 0.3*Y(t-2) + 0.2*Y(t-3)`
- **SES(0.3):** `F(1)=Y(1); F(t) = 0.3*Y(t-1) + 0.7*F(t-1)`
- **SES(0.6):** `F(1)=Y(1); F(t) = 0.6*Y(t-1) + 0.4*F(t-1)`

| Mô hình | MAE | RMSE | MAPE (%) | Cải thiện MAE | Cải thiện MAPE | Vượt Naive |
| :--- | --: | --: | --: | --: | --: | :--- |
| **Naive** | **974.37** | **2,264.99** | **3.19%** | 0.00% | 0.00% | Chuẩn gốc (#1) |
| **SES(0.6)** | 1,294.25 | 2,522.80 | 4.23% | -32.83% | -32.52% | Không vượt |
| **WMA(3)** | 1,401.46 | 2,672.74 | 4.58% | -43.83% | -43.49% | Không vượt |
| **SES(0.3)** | 1,792.40 | 2,909.77 | 5.80% | -83.95% | -81.85% | Không vượt |

**Kết luận:** Không mô hình làm mượt nào vượt được Naive Baseline trên cả MAE, RMSE và MAPE (đồng nhất trên toàn chuỗi và cả 4 ngành hàng).

## Phần 2: Nhận định chuyên sâu có dẫn chứng định lượng

**1. Độ nhạy dự báo giữa WMA(3), SES(0.3) và SES(0.6):**
Nhu cầu WinCommerce biến động dạng bậc thang mùa vụ với nhiễu thấp (MAE của Naive trên 43 tuần ổn định chỉ 383.9 đơn vị). Khi xảy ra bước nhảy đột ngột (`W15` tăng +36.07% lên 38,790; `W19` giảm -26.07% xuống 28,242), mô hình trọng số gần thấp chịu trễ kéo dài. `SES(0.6)` giảm 27.79% MAE so với `SES(0.3)` và tốt hơn `WMA(3)` 7.65%, nhưng vẫn kém Naive 32.83%. Theo ngành hàng, **Thực phẩm chế biến** biến động nhất (`CV = 11.17%`) và nhạy nhất với alpha cao (`SES(0.6)` giảm 23.53% MAE so với `SES(0.3)`), tiếp theo là **Thực phẩm tươi sống** (`Std = 1,034.4`, giảm 20.88% MAE).

**2. Chênh lệch tuần lễ/Tết và tác động tồn kho:**
Bình quân tuần lễ/Tết (`is_holiday_week = 1`) đạt **3,781.8 đơn vị/dòng**, cao hơn tuần thường (**3,645.9 đơn vị/dòng**) +3.73%, còn cao điểm cận Tết `W15–W18` (`seasonal_index = 1.35`) chạm 38,790 đơn vị/tuần. Dùng `SES(0.3)` hay `WMA(3)` gây dự báo thiếu trên 10,500 đơn vị ở `W15` (đứt hàng), rồi đặt dư 3 tuần hậu Tết `W19–W21` (riêng `SES(0.3)` dư +7,728, +5,323 và +3,994 đơn vị), gây tồn kho dư và hao hụt hàng tươi sống.

## Phần 3: Khuyến nghị hành động cho WinCommerce

**1. Chuẩn hóa mô hình POS/ERP:**
Lấy **Naive** (`MAPE <= 3.19%`) làm chuẩn tối thiểu; không triển khai `SES(0.3)` hay `WMA(3)` tự động. Nâng cấp sang mô hình có biến ngoại sinh (`seasonal_index`, lịch lễ/Tết, `promotional_discount_pct`) cho **Thực phẩm tươi sống** và **Thực phẩm chế biến**, đồng thời sửa 24 dòng lệch cờ khuyến mãi (`promotion_active = 0` nhưng giảm giá 10.1%–19.8%).

**2. Cơ chế chỉnh alpha động theo sự kiện:**
Trên ERP, tăng hệ số phản ứng (`alpha` 0.6–0.8) kèm hệ số mùa vụ trước cao điểm 1–2 tuần (`W15–W18`, `W34–W38`) để chống đứt hàng; ngay tại tuần hậu đỉnh (`W19`, `W39`), reset mức nền nhằm tránh tồn kho chết và tối ưu vốn lưu động.
