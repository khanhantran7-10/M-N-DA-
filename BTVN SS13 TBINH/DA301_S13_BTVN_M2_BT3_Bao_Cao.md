# BÁO CÁO PHÂN TÍCH: TIẾN ĐỘ HOÀN THÀNH MỤC TIÊU & XẾP HẠNG TRUNG TÂM DOJI

**Mã bài tập:** `DA301_S13_BTVN_M2_BT3` | **Công cụ:** Google Antigravity & Python Sandbox (`doji_bt3_branch_ranking.py`)

---

## 1. Phương pháp Phân tích & Bảng Số liệu Kiểm chứng từ Sandbox

### 1.1. Tiền kiểm định & Đối soát Control Totals
- **Nguồn dữ liệu:** `doji_store_transactions.csv` (`450` giao dịch, `19` cột, `0` Null) nối theo `Branch_ID` với `doji_regional_target.csv` (`30` trung tâm, `11` cột, `0` Null). Toàn bộ `30/30` trung tâm đều phát sinh giao dịch.
- **Control Totals:** `Actual_Revenue = 37.754.800.000 VNĐ` | `Monthly_Target = 40.080.000.000 VNĐ` (`Achievement = 94,20%`, Gap `-2.325.200.000 VNĐ`) | `Gross_Profit = 6.153.280.130 VNĐ` (`16,30%` biên gia quyền) | `Satisfaction = 4,40 / 5,0`.
- **Phân nhóm 30 trung tâm:** **17** chi nhánh `Vượt chỉ tiêu (>= 100%)` | **5** chi nhánh `Cận đạt (80–99%)` (`DOJI_BR_014`, `017`, `010`, `016`, `029`) | **8** chi nhánh `Cần cảnh báo (< 80%)`.

### 1.2. Bảng Xếp hạng 10 Trung tâm Tiêu biểu (Top 5 Dẫn đầu & 5 Trung tâm Cảnh báo sâu nhất)
*(Danh sách đầy đủ 30/30 trung tâm được xuất tại `doji_branch_ranking_summary.csv`).*

| Hạng | `Branch_ID` | Tên Trung tâm (`Region`) | Thực tế (tỷ) | Chỉ tiêu (tỷ) | Gap (tỷ) | `Achievement_%` | Lãi gộp (triệu) | Biên (%) | Phân nhóm |
| :---: | :--- | :--- | ---: | ---: | ---: | :---: | ---: | :---: | :--- |
| **1** | `DOJI_BR_020` | DOJI 20 (`South`) | 1,571 | 0,678 | **+0,893** | **231,68%** | 234,74 | 14,94% | Vượt (`>=100%`) |
| **2** | `DOJI_BR_030` | DOJI 30 (`South`) | 1,169 | 0,523 | +0,646 | **223,48%** | 173,87 | 14,88% | Vượt (`>=100%`) |
| **3** | `DOJI_BR_022` | DOJI 22 (`Central`) | 1,225 | 0,557 | +0,668 | **219,84%** | 211,54 | 17,28% | Vượt (`>=100%`) |
| **4** | `DOJI_BR_027` | DOJI 27 (`Central`) | 1,291 | 0,593 | +0,698 | **217,74%** | 176,57 | 13,68% | Vượt (`>=100%`) |
| **5** | `DOJI_BR_019` | DOJI 19 (`South`) | 1,240 | 0,593 | +0,647 | **209,02%** | 161,71 | 13,05% | Vượt (`>=100%`) |
| **26** | `DOJI_BR_008` | DOJI 8 (`South`) | 1,042 | 1,617 | -0,575 | **64,47%** | 152,12 | 14,59% | Cảnh báo (`<80%`) |
| **27** | `DOJI_BR_002` | DOJI 2 (`Central`) | 1,188 | 1,965 | -0,777 | **60,44%** | **121,13** | **10,20%** | Cảnh báo (`<80%`) |
| **28** | `DOJI_BR_004` | DOJI 4 (`South`) | 1,054 | 2,116 | -1,062 | **49,81%** | 153,80 | 14,59% | Cảnh báo (`<80%`) |
| **29** | `DOJI_BR_001` | DOJI 1 (`North`) | 1,158 | 3,756 | -2,598 | **30,84%** | **289,07** | **24,95%** | Cảnh báo (`<80%`) |
| **30** | `DOJI_BR_003` | DOJI 3 (`South`) | 1,233 | 4,575 | **-3,342** | **26,95%** | 172,91 | 14,02% | Cảnh báo (`<80%`) |

*(3 chi nhánh còn lại trong nhóm Cảnh báo `< 80%`: `DOJI_BR_005` `79,23%` [GP `286,35M`], `DOJI_BR_013` `77,96%`, `DOJI_BR_025` `71,14%`).*

---

## 2. Nhận định Chuyên sâu (Kèm Minh chứng Định lượng)

1. **Bất cập trong phân bổ chỉ tiêu (Target) khiến các Flagship Tower tụt hạng dù tạo lợi nhuận cao nhất:** Các chi nhánh top đầu (`DOJI_BR_020`, `030`, `022`) đạt `219%–232%` nhờ chỉ tiêu tháng rất thấp (`0,52–0,68 tỷ`), trong khi thực tế bán được `1,17–1,57 tỷ`. Ngược lại, `DOJI_BR_001` (`North`) đạt doanh thu `1,158 tỷ` và **tạo Lợi nhuận gộp cao nhất toàn hệ thống (`289,07 triệu VNĐ`, biên `24,95%`)** nhưng lại xếp áp chót (`30,84%`) vì gánh chỉ tiêu tới `3,756 tỷ` (tương tự `DOJI_BR_003` gánh `4,575 tỷ`).
2. **Cơ cấu ngành hàng quyết định biên lãi của trung tâm (`Kim cương` vs `Vàng 24K`):** Toàn chuỗi ghi nhận `Trang suc Kim cuong` có biên `28,34%` (`3,33 tỷ` GP), `Wedding Land` `23,89%`, `Dong ho Cao cap` `21,62%`, trong khi `Vang 24K` chiếm `44,47%` doanh thu (`16,79 tỷ`) nhưng biên chỉ `4,27%` (`717,19 triệu` GP). Đây là lý do `DOJI_BR_002` có biên chỉ `10,20%` (`121,13 triệu` GP) dù bán được `1,188 tỷ`.

---

## 3. Khuyến nghị Hành động cho Ban Quản lý DOJI

1. **Tái cân bằng công thức giao `Monthly_Target_VND` & bổ sung KPI Lợi nhuận gộp:** Chuẩn hóa chỉ tiêu dựa trên công suất thực và cơ cấu ngành hàng của từng Flagship Tower (`DOJI_BR_001`, `003`, `004`), đồng thời thưởng theo `Gross_Profit` để ghi nhận đúng đóng góp của các trung tâm bán tỷ trọng Kim cương cao như `DOJI_BR_001` (`289,07 triệu` GP).
2. **Gói hỗ trợ chuyển đổi cơ cấu cho 8 chi nhánh `< 80%` (trọng tâm `DOJI_BR_002` & `003`):** Điều chuyển tồn kho trưng bày `Trang suc Kim cuong` và `Wedding Land` sang `DOJI_BR_002` (đang có biên `10,20%`) để nâng biên gộp lên `>= 15%`, thu hồi tối thiểu `30–40%` mức hụt doanh thu ở cụm Flagship (`~3–4 tỷ VNĐ/tháng`).

---

### Minh chứng Prompt điều phối AI Agent
```text
Chạy doji_bt3_branch_ranking.py trong Python Sandbox: nối doji_store_transactions.csv (450 dòng) với doji_regional_target.csv (30 dòng) theo Branch_ID; tính Actual_Revenue, Monthly_Target_VND, Revenue_Gap_VND, Achievement_% và Gross_Profit; xếp hạng chi nhánh, phân 3 nhóm hiệu suất và đối soát Control Total (37.7548 tỷ; 40.080 tỷ; 6.1533 tỷ GP).
```

