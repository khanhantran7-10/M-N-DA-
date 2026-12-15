# TỪ ĐIỂN DỮ LIỆU & ĐẶC TẢ AUTONOMOUS BI AGENT (DATA DICTIONARY)
## Học phần: DA301 - Kỹ năng phân tích dữ liệu cùng AI Agent
### Session 13: Thực hành xây dựng Autonomous Business Intelligence Agent
### Doanh nghiệp nghiên cứu: Tập đoàn Vàng bạc Đá quý DOJI

---

### 1. Danh mục các tệp dữ liệu trong thư mục datasets/
| Tên tệp dữ liệu | Số bản ghi | Định dạng | Mục đích sử dụng |
| :--- | :---: | :---: | :--- |
| **`doji_store_transactions.csv`** | 450 dòng | CSV (UTF-8) | Giao dịch bán lẻ tại 30 trung tâm kim hoàn DOJI trên 3 miền (`North`, `Central`, `South`) thuộc 4 nhóm hàng (`Vang 24K`, `Trang suc Kim cuong`, `Trang suc Cuoi Wedding Land`, `Dong ho Cao cap`), gồm đầy đủ `Transaction_Value`, `COGS_VND`, `Gross_Profit`, `Margin_Percentage`, `Customer_Segment`, `Sales_Rep_ID` và `Satisfaction_Score`. |
| **`doji_regional_target.csv`** | 30 dòng | CSV (UTF-8) | Chỉ tiêu doanh thu kế hoạch (`Monthly_Target_VND`), chi phí thuê mặt bằng, nhân sự và bảo hiểm của 30 chi nhánh DOJI. |
| **`doji_branch_scorecard.csv`** | 30 dòng | CSV (UTF-8) | Thẻ điểm tổng hợp hiệu suất chi nhánh (`Achievement_Pct`, `OPEX_to_Revenue_Pct`, `Performance_Grade`). |

---

### 2. Bộ chỉ số đối soát chuẩn (Control Totals)
- **Tệp `doji_store_transactions.csv` (450 giao dịch) & `doji_regional_target.csv` (30 chi nhánh):**
  - Tổng Doanh thu thực tế toàn chuỗi (`SUM(Transaction_Value)`): **37,754,800,000 VNĐ**
  - Tổng Chỉ tiêu doanh thu kế hoạch (`SUM(Monthly_Target_VND)`): **40,080,000,000 VNĐ** *(Tỷ lệ hoàn thành kế hoạch toàn chuỗi = **94.2%**)*
  - Tổng Lợi nhuận gộp toàn chuỗi (`SUM(Gross_Profit)`): **6,153,280,130 VNĐ**
  - Biên lợi nhuận gộp bình quân gia quyền: **16.30%**
  - Điểm hài lòng trung bình (`MEAN(Satisfaction_Score)`): **4.40 / 5.0**
