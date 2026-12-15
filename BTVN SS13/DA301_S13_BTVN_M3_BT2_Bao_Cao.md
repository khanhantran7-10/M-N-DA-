# BÁO CÁO ĐIỀU HÀNH: MA TRẬN SẢN PHẨM × PHÂN KHÚC KHÁCH HÀNG NHẰM TỐI ƯU BIÊN LỢI NHUẬN GỘP TẠI DOJI

**Mã bài tập:** `DA301_S13_BTVN_M3_BT2` | **Công cụ:** Google Antigravity & Python Sandbox (`doji_m3_bt2_matrix.py`)

> **Kết luận trọng tâm (Minto Pyramid):** Toàn chuỗi DOJI (`450` giao dịch, `0` Null) đạt **`37,755 tỷ VNĐ`** doanh thu và **`6,153 tỷ VNĐ`** lợi nhuận gộp (`16,30%` biên gia quyền). Dòng **`Vang 24K`** chiếm **`44,47%`** doanh thu nhưng chỉ tạo **`11,66%`** lợi nhuận gộp (biên **`4,27%`**), trong khi **`Trang suc Kim cuong`** tạo tới **`54,12%`** tổng lợi nhuận gộp (biên **`28,34%`**). Triển khai 02 sáng kiến nâng cấp phân khúc `Wedding_Couple` và `VIP_Elite` từ `Vang 24K` sang Trang sức Cưới/Kim cương dự kiến tăng thêm **`+186,26 triệu VNĐ` lợi nhuận gộp/tháng** (`~2,24 tỷ VNĐ/năm`).

---

## 1. Phương pháp & Bảng Số liệu Kiểm chứng từ Python Sandbox

### 1.1. Cơ cấu Doanh thu vs Lợi nhuận gộp theo `Product_Line`
| Dòng sản phẩm (`Product_Line`) | Số đơn | Doanh thu (tỷ) | **Tỷ trọng DT (%)** | Lãi gộp (tỷ) | **Tỷ trọng GP (%)** | **`Actual_Margin_%`** |
| :--- | :---: | ---: | :---: | ---: | :---: | :---: |
| **`Trang suc Kim cuong`** | 125 | 11,751 | 31,12% | **3,330** | **54,12%** | **28,34%** |
| **`Trang suc Cuoi Wedding Land`** | 109 | 5,024 | 13,31% | 1,200 | 19,50% | **23,89%** |
| **`Dong ho Cao cap`** | 70 | 4,191 | 11,10% | 0,906 | 14,73% | 21,62% |
| **`Vang 24K`** | 146 | **16,790** | **44,47%** | 0,717 | **11,66%** | **4,27%** |
| **Tổng chuỗi** | **450** | **37,755** | **100%** | **6,153** | **100%** | **16,30%** |

### 1.2. Ma trận Chéo `Product_Line × Customer_Segment` (Tóm tắt 4 Phân khúc × 4 Dòng hàng)
*(Chi tiết 16 ô đầy đủ lưu tại `doji_product_x_segment_matrix.csv`).*

| Phân khúc (`Customer_Segment`) | Tổng DT (`%`) | Tổng GP (`%`) | Biên TB | Dòng mua nhiều nhất (DT / Biên) | Dòng lãi cao nhất (GP / Biên) |
| :--- | :---: | :---: | :---: | :--- | :--- |
| **`Investment_Buyer`** | 11,325 tỷ (`30,00%`) | 1,823 tỷ (`29,62%`) | 16,09% | `Vang 24K` (`5,064 tỷ` / `3,50%`) | `Kim cuong` (`1,117 tỷ` / `28,48%`) |
| **`VIP_Elite`** | 8,389 tỷ (`22,22%`) | 1,557 tỷ (`25,30%`) | **18,56%** | `Vang 24K` (`2,977 tỷ` / `5,19%`) | `Kim cuong` (`0,846 tỷ` / `28,56%`) |
| **`Wedding_Couple`** | 9,150 tỷ (`24,23%`) | 1,525 tỷ (`24,78%`) | 16,66% | `Vang 24K` (`3,764 tỷ` / `3,45%`) | `Kim cuong` (`0,842 tỷ` / `28,01%`) |
| **`Walk_In_Retail`** | 8,891 tỷ (`23,55%`) | 1,249 tỷ (`20,30%`) | **14,05%** | `Vang 24K` (`4,985 tỷ` / `5,13%`) | `Kim cuong` (`0,525 tỷ` / `28,22%`) |

---

## 2. Nhận định Chuyên sâu, Phản biện & Giới hạn Dữ liệu

1. **Lệch pha cực đại giữa tỷ trọng doanh thu và lợi nhuận gộp:** `Vang 24K` chiếm gần nửa doanh thu (`44,47%`) nhưng chỉ tạo `11,66%` lợi nhuận gộp; riêng nhóm `Wedding_Couple` chi tới **`3,764 tỷ` (`9,97%` DT toàn chuỗi) cho `Vang 24K` với biên chỉ `3,45%`**. Đây là phân khúc có nhu cầu cưới tự nhiên cao nhất để chuyển đổi sang `Trang suc Cuoi Wedding Land` (`24,12%` biên).
2. **Phân khúc `Investment_Buyer` không chỉ mua Vàng 24K:** Bất ngờ lớn là `Investment_Buyer` chính là nhóm mua **`Trang suc Kim cuong` lớn nhất (`3,922 tỷ`, tạo `1,117 tỷ` GP = `18,15%` tổng GP chuỗi)**, cho thấy khách đầu tư sẵn sàng mua kim cương cao cấp nếu được tư vấn đúng.
3. **Giới hạn dữ liệu & Human-in-the-loop (HITL):** Dữ liệu chỉ phản ánh 1 tháng (`450` giao dịch) và chưa tính chi phí ưu đãi/thu đổi khi bán chéo. Không được suy diễn rằng `100%` khách mua Vàng 24K (tích trữ) sẽ chuyển sang Trang sức. Mọi chính sách ưu đãi chuyển đổi phải qua **Giám đốc Ngành hàng & Tài chính phê duyệt (HITL)** để không làm tăng chi phí khuyến mãi vượt biên lợi nhuận tăng thêm.

---

## 3. Kế hoạch Hành động Ưu tiên & Dự toán Tác động Lợi nhuận Gộp

| Thứ tự | Sáng kiến bán chéo định lượng | Mục tiêu & Tác động Lợi nhuận gộp (Python Sandbox) |
| :---: | :--- | :--- |
| **Ưu tiên 1** | **Gói "Nâng tầm Sính lễ" cho `Wedding_Couple`:** Tặng voucher thiết kế/khắc tên khi chuyển đổi một phần ngân sách Vàng 24K sang nhẫn cưới/trang sức `Wedding Land` (`24,12%` vs `3,45%`). | Chuyển dịch **`15%`** doanh số `Vang 24K` của `Wedding_Couple` (`564,57 triệu`) $\rightarrow$ **`+116.696.619 VNĐ` GP/tháng**. |
| **Ưu tiên 2** | **Đặc quyền "Kim cương Đầu tư" cho `VIP_Elite`:** Tư vấn nâng cấp từ Vàng 24K (`5,19%`) sang `Trang suc Kim cuong` (`28,56%`) có chứng nhận GIA tại Flagship. | Chuyển dịch **`10%`** doanh số `Vang 24K` của `VIP_Elite` (`297,66 triệu`) $\rightarrow$ **`+69.563.142 VNĐ` GP/tháng**. |
| **Tổng hợp** | **Kết hợp cả 02 sáng kiến** | **`+186.259.761 VNĐ` GP/tháng (`~2,24 tỷ VNĐ/năm`)**. |

---

### Minh chứng Prompt điều phối AI Agent
```text
Chạy doji_m3_bt2_matrix.py trong Python Sandbox trên doji_store_transactions.csv (450 dòng): xây dựng ma trận Product_Line x Customer_Segment, tính Transaction_Value, Gross_Profit, Actual_Margin_% và tỷ trọng Doanh thu vs Lợi nhuận gộp; mô phỏng tác động lợi nhuận gộp từ 02 sáng kiến chuyển đổi Vang 24K sang Wedding Land và Kim cương.
```

