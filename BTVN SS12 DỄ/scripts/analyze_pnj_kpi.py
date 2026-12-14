import os
import sys
import pandas as pd
import numpy as np

# Ensure UTF-8 console output on Windows
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DICT_PATH = os.path.join(BASE_DIR, "DATA_DICTIONARY.md")
CSV_PATH = os.path.join(BASE_DIR, "pnj_executive_kpi_snapshot.csv")
OUT_CSV_PATH = os.path.join(BASE_DIR, "pnj_kpi_by_region_channel.csv")

CONTROL_TOTALS = {
    "row_count": 60,
    "col_count": 11,
    "revenue_budget_bil": 2451.88,
    "revenue_actual_bil": 2446.70,
    "gross_profit_bil": 461.88,
    "vip_customer_count": 88376,
}

print("=" * 100)
print("BƯỚC 2: TÍNH TOÁN BẢNG CHỈ SỐ HIỆU SUẤT KPI GIA QUYỀN, ĐỐI SOÁT CHÉO & PHÂN TÍCH NGUYÊN NHÂN (PNJ)")
print("=" * 100)

# 1. Đọc dữ liệu & kiểm tra khoảng trắng thừa phòng ngừa
df = pd.read_csv(CSV_PATH, encoding="utf-8")
assert df.shape == (CONTROL_TOTALS["row_count"], CONTROL_TOTALS["col_count"]), f"Unexpected shape: {df.shape}"

str_cols = df.select_dtypes(include=["object", "string"]).columns.tolist()
stripped_cols = []
for col in str_cols:
    if (df[col] != df[col].str.strip()).any():
        df[col] = df[col].str.strip()
        stripped_cols.append(col)

print(f"\n[1] NẠP DỮ LIỆU & CHUẨN HÓA PHÒNG NGỪA")
print(f"- Số bản ghi nạp vào: {len(df)} dòng, {df.shape[1]} cột (giữ nguyên 100% bản ghi gốc).")
print(f"- Cột cần .str.strip(): {stripped_cols if stripped_cols else 'Không có (0 cột phát hiện khoảng trắng thừa)'}")

# 2. Nhóm theo (region_code, sales_channel) & tính KPI gia quyền (Weighted Average)
grp = (
    df.groupby(["region_code", "sales_channel"], as_index=False, sort=True)
    .agg(
        Revenue_Actual_Bil=("revenue_actual_bil", "sum"),
        Revenue_Budget_Bil=("revenue_budget_bil", "sum"),
        Gross_Profit_Bil=("gross_profit_bil", "sum"),
        VIP_Customer_Count=("vip_customer_count", "sum"),
    )
)

grp["Revenue_Variance_Bil"] = grp["Revenue_Actual_Bil"] - grp["Revenue_Budget_Bil"]
grp["Budget_Achievement_%"] = (grp["Revenue_Actual_Bil"] / grp["Revenue_Budget_Bil"]) * 100.0
grp["Gross_Margin_%"] = (grp["Gross_Profit_Bil"] / grp["Revenue_Actual_Bil"]) * 100.0
grp["Rev_per_VIP_Mil"] = (grp["Revenue_Actual_Bil"] * 1_000.0) / grp["VIP_Customer_Count"]

# Sắp xếp cột đúng thứ tự nghiệp vụ
col_order = [
    "region_code",
    "sales_channel",
    "Revenue_Actual_Bil",
    "Revenue_Budget_Bil",
    "Revenue_Variance_Bil",
    "Budget_Achievement_%",
    "Gross_Profit_Bil",
    "Gross_Margin_%",
    "VIP_Customer_Count",
    "Rev_per_VIP_Mil",
]
grp = grp[col_order]

# 3. Đối soát chéo (Cross-Reconciliation) bằng assert trên giá trị độ chính xác đầy đủ
sum_rev_budget = float(grp["Revenue_Budget_Bil"].sum())
sum_rev_actual = float(grp["Revenue_Actual_Bil"].sum())
sum_gp = float(grp["Gross_Profit_Bil"].sum())
sum_vip = int(grp["VIP_Customer_Count"].sum())

assert abs(sum_rev_budget - CONTROL_TOTALS["revenue_budget_bil"]) <= 1e-2, f"FAIL Budget: {sum_rev_budget}"
assert abs(sum_rev_actual - CONTROL_TOTALS["revenue_actual_bil"]) <= 1e-2, f"FAIL Actual: {sum_rev_actual}"
assert abs(sum_gp - CONTROL_TOTALS["gross_profit_bil"]) <= 1e-2, f"FAIL Gross Profit: {sum_gp}"
assert sum_vip == CONTROL_TOTALS["vip_customer_count"], f"FAIL VIP: {sum_vip}"

# Đối soát chéo thêm với tổng tính trực tiếp từ bảng thô (sai số máy tính < 1e-9)
assert abs(sum_rev_budget - float(df["revenue_budget_bil"].sum())) < 1e-9
assert abs(sum_rev_actual - float(df["revenue_actual_bil"].sum())) < 1e-9
assert abs(sum_gp - float(df["gross_profit_bil"].sum())) < 1e-9
assert sum_vip == int(df["vip_customer_count"].sum())

# Tạo dòng GRAND TOTAL (tính các tỷ lệ gia quyền từ tổng cộng toàn bảng)
grand_total = pd.DataFrame([{
    "region_code": "GRAND TOTAL",
    "sales_channel": "ALL CHANNELS",
    "Revenue_Actual_Bil": sum_rev_actual,
    "Revenue_Budget_Bil": sum_rev_budget,
    "Revenue_Variance_Bil": sum_rev_actual - sum_rev_budget,
    "Budget_Achievement_%": (sum_rev_actual / sum_rev_budget) * 100.0,
    "Gross_Profit_Bil": sum_gp,
    "Gross_Margin_%": (sum_gp / sum_rev_actual) * 100.0,
    "VIP_Customer_Count": sum_vip,
    "Rev_per_VIP_Mil": (sum_rev_actual * 1_000.0) / sum_vip,
}])

final_df = pd.concat([grp, grand_total], ignore_index=True)

print("\n[2] ĐỐI SOÁT CHÉO (CROSS-RECONCILIATION) BẢNG KPI VỚI 4 CONTROL TOTALS GỐC")
recon_rows = [
    ("SUM(Revenue_Budget_Bil)", CONTROL_TOTALS["revenue_budget_bil"], sum_rev_budget, 1e-2, "tỷ VNĐ"),
    ("SUM(Revenue_Actual_Bil)", CONTROL_TOTALS["revenue_actual_bil"], sum_rev_actual, 1e-2, "tỷ VNĐ"),
    ("SUM(Gross_Profit_Bil)", CONTROL_TOTALS["gross_profit_bil"], sum_gp, 1e-2, "tỷ VNĐ"),
    ("SUM(VIP_Customer_Count)", CONTROL_TOTALS["vip_customer_count"], sum_vip, 0, "khách hàng"),
]
print("| Chỉ tiêu đối soát chéo | Control Total gốc | Tổng từ bảng KPI (15 nhóm) | Chênh lệch | Trạng thái |")
print("| :--- | ---: | ---: | ---: | :---: |")
for label, exp, act, tol, unit in recon_rows:
    diff = act - exp
    status = "PASS" if abs(diff) <= tol else "FAIL"
    if tol == 0:
        print(f"| {label} | {exp:,} {unit} | {act:,} {unit} | {diff:+d} | {status} |")
    else:
        print(f"| {label} | {exp:,.2f} {unit} | {act:,.4f} {unit} | {diff:+.6f} | {status} |")

# 4. Xuất CSV (làm tròn 2 chữ số thập phân cho các cột float hiển thị) & In bảng Markdown
export_df = final_df.copy()
float_cols = [
    "Revenue_Actual_Bil",
    "Revenue_Budget_Bil",
    "Revenue_Variance_Bil",
    "Budget_Achievement_%",
    "Gross_Profit_Bil",
    "Gross_Margin_%",
    "Rev_per_VIP_Mil",
]
for c in float_cols:
    export_df[c] = export_df[c].round(2)
export_df["VIP_Customer_Count"] = export_df["VIP_Customer_Count"].astype(int)

export_df.to_csv(OUT_CSV_PATH, index=False, encoding="utf-8-sig")
print(f"\n[3] XUẤT TỆP CSV: Đã lưu bảng kết quả tại '{OUT_CSV_PATH}' ({len(export_df)} dòng gồm 15 cặp vùng-kênh + 1 GRAND TOTAL).")

print("\n[4] BẢNG KPI ĐẦY ĐỦ THEO VÙNG MIỀN & KÊNH BÁN (MARKDOWN)")
headers = [
    "region_code",
    "sales_channel",
    "Revenue_Actual_Bil",
    "Revenue_Budget_Bil",
    "Revenue_Variance_Bil",
    "Budget_Achievement_%",
    "Gross_Profit_Bil",
    "Gross_Margin_%",
    "VIP_Customer_Count",
    "Rev_per_VIP_Mil",
]
print("| " + " | ".join(headers) + " |")
print("| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
for _, r in final_df.iterrows():
    is_total = r["region_code"] == "GRAND TOTAL"
    fmt = lambda s: f"**{s}**" if is_total else s
    row_vals = [
        fmt(str(r["region_code"])),
        fmt(str(r["sales_channel"])),
        fmt(f"{r['Revenue_Actual_Bil']:,.2f}"),
        fmt(f"{r['Revenue_Budget_Bil']:,.2f}"),
        fmt(f"{r['Revenue_Variance_Bil']:+,.2f}"),
        fmt(f"{r['Budget_Achievement_%']:.2f}%"),
        fmt(f"{r['Gross_Profit_Bil']:,.2f}"),
        fmt(f"{r['Gross_Margin_%']:.2f}%"),
        fmt(f"{int(r['VIP_Customer_Count']):,}"),
        fmt(f"{r['Rev_per_VIP_Mil']:.2f}"),
    ]
    print("| " + " | ".join(row_vals) + " |")

# 5. PHÂN TÍCH PHỤ TRỢ & TRUY TÌM NGUYÊN NHÂN GỐC RỄ (ROOT-CAUSE ANALYSIS)
print("\n" + "=" * 100)
print("[5] PHÂN TÍCH PHỤ TRỢ & TRUY TÌM NGUYÊN NHÂN GỐC RỄ")
print("=" * 100)

# 5.1 Tổng hợp theo Vùng (region_code)
print("\n5.1. HIỆU SUẤT TỔNG HỢP THEO VÙNG MIỀN (region_code):")
reg_df = (
    df.groupby("region_code", as_index=False)
    .agg(
        Revenue_Actual_Bil=("revenue_actual_bil", "sum"),
        Revenue_Budget_Bil=("revenue_budget_bil", "sum"),
        Gross_Profit_Bil=("gross_profit_bil", "sum"),
        VIP_Customer_Count=("vip_customer_count", "sum"),
    )
)
reg_df["Revenue_Variance_Bil"] = reg_df["Revenue_Actual_Bil"] - reg_df["Revenue_Budget_Bil"]
reg_df["Budget_Achievement_%"] = (reg_df["Revenue_Actual_Bil"] / reg_df["Revenue_Budget_Bil"]) * 100.0
reg_df["Gross_Margin_%"] = (reg_df["Gross_Profit_Bil"] / reg_df["Revenue_Actual_Bil"]) * 100.0
reg_df["Rev_per_VIP_Mil"] = (reg_df["Revenue_Actual_Bil"] * 1_000.0) / reg_df["VIP_Customer_Count"]
reg_df["Rev_Share_%"] = (reg_df["Revenue_Actual_Bil"] / sum_rev_actual) * 100.0
reg_df = reg_df.sort_values("Budget_Achievement_%", ascending=False)

print("| region_code | Rev_Actual | Rev_Budget | Variance | Budget_Ach_% | Rev_Share_% | GP_Bil | Gross_Margin_% | VIP_Count | Rev_per_VIP_Mil |")
print("| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
for _, r in reg_df.iterrows():
    print(
        f"| {r['region_code']} | {r['Revenue_Actual_Bil']:.2f} | {r['Revenue_Budget_Bil']:.2f} | "
        f"{r['Revenue_Variance_Bil']:+.2f} | {r['Budget_Achievement_%']:.2f}% | {r['Rev_Share_%']:.2f}% | "
        f"{r['Gross_Profit_Bil']:.2f} | {r['Gross_Margin_%']:.2f}% | {int(r['VIP_Customer_Count']):,} | {r['Rev_per_VIP_Mil']:.2f} |"
    )

# 5.2 Tổng hợp theo Kênh (sales_channel)
print("\n5.2. HIỆU SUẤT TỔNG HỢP THEO KÊNH BÁN (sales_channel):")
ch_df = (
    df.groupby("sales_channel", as_index=False)
    .agg(
        Revenue_Actual_Bil=("revenue_actual_bil", "sum"),
        Revenue_Budget_Bil=("revenue_budget_bil", "sum"),
        Gross_Profit_Bil=("gross_profit_bil", "sum"),
        VIP_Customer_Count=("vip_customer_count", "sum"),
    )
)
ch_df["Revenue_Variance_Bil"] = ch_df["Revenue_Actual_Bil"] - ch_df["Revenue_Budget_Bil"]
ch_df["Budget_Achievement_%"] = (ch_df["Revenue_Actual_Bil"] / ch_df["Revenue_Budget_Bil"]) * 100.0
ch_df["Gross_Margin_%"] = (ch_df["Gross_Profit_Bil"] / ch_df["Revenue_Actual_Bil"]) * 100.0
ch_df["Rev_per_VIP_Mil"] = (ch_df["Revenue_Actual_Bil"] * 1_000.0) / ch_df["VIP_Customer_Count"]
ch_df["Rev_Share_%"] = (ch_df["Revenue_Actual_Bil"] / sum_rev_actual) * 100.0
ch_df = ch_df.sort_values("Budget_Achievement_%", ascending=False)

print("| sales_channel | Rev_Actual | Rev_Budget | Variance | Budget_Ach_% | Rev_Share_% | GP_Bil | Gross_Margin_% | VIP_Count | Rev_per_VIP_Mil |")
print("| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
for _, r in ch_df.iterrows():
    print(
        f"| {r['sales_channel']} | {r['Revenue_Actual_Bil']:.2f} | {r['Revenue_Budget_Bil']:.2f} | "
        f"{r['Revenue_Variance_Bil']:+.2f} | {r['Budget_Achievement_%']:.2f}% | {r['Rev_Share_%']:.2f}% | "
        f"{r['Gross_Profit_Bil']:.2f} | {r['Gross_Margin_%']:.2f}% | {int(r['VIP_Customer_Count']):,} | {r['Rev_per_VIP_Mil']:.2f} |"
    )

# 5.3 Tổng hợp theo Dòng sản phẩm (product_line) toàn hệ thống
print("\n5.3. HIỆU SUẤT TỔNG HỢP THEO DÒNG SẢN PHẨM (product_line):")
pl_df = (
    df.groupby("product_line", as_index=False)
    .agg(
        Revenue_Actual_Bil=("revenue_actual_bil", "sum"),
        Revenue_Budget_Bil=("revenue_budget_bil", "sum"),
        Gross_Profit_Bil=("gross_profit_bil", "sum"),
        VIP_Customer_Count=("vip_customer_count", "sum"),
    )
)
pl_df["Revenue_Variance_Bil"] = pl_df["Revenue_Actual_Bil"] - pl_df["Revenue_Budget_Bil"]
pl_df["Budget_Achievement_%"] = (pl_df["Revenue_Actual_Bil"] / pl_df["Revenue_Budget_Bil"]) * 100.0
pl_df["Gross_Margin_%"] = (pl_df["Gross_Profit_Bil"] / pl_df["Revenue_Actual_Bil"]) * 100.0
pl_df["Rev_Share_%"] = (pl_df["Revenue_Actual_Bil"] / sum_rev_actual) * 100.0
pl_df["GP_Share_%"] = (pl_df["Gross_Profit_Bil"] / sum_gp) * 100.0
pl_df["Rev_per_VIP_Mil"] = (pl_df["Revenue_Actual_Bil"] * 1_000.0) / pl_df["VIP_Customer_Count"]
pl_df = pl_df.sort_values("Gross_Margin_%", ascending=False)

print("| product_line | Rev_Actual | Rev_Share_% | Budget_Ach_% | GP_Bil | GP_Share_% | Gross_Margin_% | VIP_Count | Rev_per_VIP_Mil |")
print("| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
for _, r in pl_df.iterrows():
    print(
        f"| {r['product_line']} | {r['Revenue_Actual_Bil']:.2f} | {r['Rev_Share_%']:.2f}% | "
        f"{r['Budget_Achievement_%']:.2f}% | {r['Gross_Profit_Bil']:.2f} | {r['GP_Share_%']:.2f}% | "
        f"{r['Gross_Margin_%']:.2f}% | {int(r['VIP_Customer_Count']):,} | {r['Rev_per_VIP_Mil']:.2f} |"
    )

# 5.4 Top 2 Cao nhất & Top 2 Thấp nhất theo 3 chỉ số trọng yếu
print("\n5.4. TOP 2 CAO NHẤT & TOP 2 THẤP NHẤT THEO TỪNG CHỈ SỐ TRỌNG YẾU")
metrics = [
    ("Budget_Achievement_%", "%"),
    ("Gross_Margin_%", "%"),
    ("Rev_per_VIP_Mil", " triệu VNĐ/VIP"),
]

highlight_pairs = set()
for metric, unit in metrics:
    top2 = grp.nlargest(2, metric)
    bot2 = grp.nsmallest(2, metric)
    print(f"\n--- Chỉ số: {metric} ---")
    print("  * Top 2 CAO NHẤT:")
    for rank, (_, r) in enumerate(top2.iterrows(), start=1):
        highlight_pairs.add((r["region_code"], r["sales_channel"]))
        print(
            f"    {rank}. ({r['region_code']}, {r['sales_channel']}): {r[metric]:.2f}{unit} "
            f"| Rev_Actual={r['Revenue_Actual_Bil']:.2f}, Var={r['Revenue_Variance_Bil']:+.2f}, "
            f"GM={r['Gross_Margin_%']:.2f}%, VIP={int(r['VIP_Customer_Count']):,}, Rev/VIP={r['Rev_per_VIP_Mil']:.2f}"
        )
    print("  * Top 2 THẤP NHẤT:")
    for rank, (_, r) in enumerate(bot2.iterrows(), start=1):
        highlight_pairs.add((r["region_code"], r["sales_channel"]))
        print(
            f"    {rank}. ({r['region_code']}, {r['sales_channel']}): {r[metric]:.2f}{unit} "
            f"| Rev_Actual={r['Revenue_Actual_Bil']:.2f}, Var={r['Revenue_Variance_Bil']:+.2f}, "
            f"GM={r['Gross_Margin_%']:.2f}%, VIP={int(r['VIP_Customer_Count']):,}, Rev/VIP={r['Rev_per_VIP_Mil']:.2f}"
        )

# 5.5 Cơ cấu doanh thu & biên lợi nhuận gộp theo product_line cho các cặp nổi bật
print("\n5.5. CƠ CẤU SẢN PHẨM (PRODUCT MIX) & BIÊN LỢI NHUẬN GỘP TRONG CÁC CẶP VÙNG-KÊNH NỔI BẬT")
# Sắp xếp cặp nổi bật theo Gross_Margin_% giảm dần để dễ so sánh tương phản
highlight_df = grp[grp.apply(lambda x: (x["region_code"], x["sales_channel"]) in highlight_pairs, axis=1)].sort_values(
    "Gross_Margin_%", ascending=False
)

print("\nBảng tóm tắt tỷ trọng Vàng Tài Chính vs Trang Sức (3 dòng biên cao) cho toàn bộ 15 cặp (sắp theo Gross_Margin_% giảm dần):")
mix_summary_rows = []
for _, r in grp.sort_values("Gross_Margin_%", ascending=False).iterrows():
    sub = df[(df["region_code"] == r["region_code"]) & (df["sales_channel"] == r["sales_channel"])]
    tot_rev = sub["revenue_actual_bil"].sum()
    vtc_rev = sub.loc[sub["product_line"] == "Vang Tai Chinh", "revenue_actual_bil"].sum()
    tsv_rev = sub.loc[sub["product_line"] == "Trang Suc Vang", "revenue_actual_bil"].sum()
    dqkc_rev = sub.loc[sub["product_line"] == "Da Quy & Kim Cuong", "revenue_actual_bil"].sum()
    silv_rev = sub.loc[sub["product_line"] == "PNJSilver", "revenue_actual_bil"].sum()
    jewelry_rev = tsv_rev + dqkc_rev + silv_rev
    mix_summary_rows.append({
        "region_code": r["region_code"],
        "sales_channel": r["sales_channel"],
        "Budget_Ach_%": r["Budget_Achievement_%"],
        "Gross_Margin_%": r["Gross_Margin_%"],
        "Rev_per_VIP_Mil": r["Rev_per_VIP_Mil"],
        "VTC_Share_%": (vtc_rev / tot_rev) * 100.0,
        "Jewelry_Share_%": (jewelry_rev / tot_rev) * 100.0,
        "TSV_Share_%": (tsv_rev / tot_rev) * 100.0,
        "DQKC_Share_%": (dqkc_rev / tot_rev) * 100.0,
        "PNJSilver_Share_%": (silv_rev / tot_rev) * 100.0,
    })

mix_df = pd.DataFrame(mix_summary_rows)
corr_vtc_gm = mix_df["VTC_Share_%"].corr(mix_df["Gross_Margin_%"])
print(f"- Hệ số tương quan Pearson giữa Tỷ trọng Vàng Tài Chính (VTC_Share_%) và Gross_Margin_% trên 15 cặp: r = {corr_vtc_gm:.4f}")

print("\n| region_code | sales_channel | Gross_Margin_% | Budget_Ach_% | Rev/VIP | Vang Tai Chinh % | Tong Trang Suc % | Trang Suc Vang % | Da Quy & KC % | PNJSilver % |")
print("| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
for _, r in mix_df.iterrows():
    print(
        f"| {r['region_code']} | {r['sales_channel']} | {r['Gross_Margin_%']:.2f}% | {r['Budget_Ach_%']:.2f}% | "
        f"{r['Rev_per_VIP_Mil']:.2f} | {r['VTC_Share_%']:.2f}% | {r['Jewelry_Share_%']:.2f}% | "
        f"{r['TSV_Share_%']:.2f}% | {r['DQKC_Share_%']:.2f}% | {r['PNJSilver_Share_%']:.2f}% |"
    )

print("\nChi tiết từng product_line cho các cặp nằm trong Top 2 Cao nhất / Thấp nhất:")
for _, hr in highlight_df.iterrows():
    reg, ch = hr["region_code"], hr["sales_channel"]
    sub = df[(df["region_code"] == reg) & (df["sales_channel"] == ch)].copy()
    tot_rev = sub["revenue_actual_bil"].sum()
    sub["rev_share_pct"] = (sub["revenue_actual_bil"] / tot_rev) * 100.0
    sub["budget_ach_pct"] = (sub["revenue_actual_bil"] / sub["revenue_budget_bil"]) * 100.0
    sub["gm_pct"] = (sub["gross_profit_bil"] / sub["revenue_actual_bil"]) * 100.0
    sub["rev_per_vip"] = (sub["revenue_actual_bil"] * 1_000.0) / sub["vip_customer_count"]
    print(f"\n>>> ({reg}, {ch}) | Budget_Ach={hr['Budget_Achievement_%']:.2f}% | GM={hr['Gross_Margin_%']:.2f}% | Rev/VIP={hr['Rev_per_VIP_Mil']:.2f} tr")
    print("| product_line | Rev_Actual | Rev_Share_% | Rev_Budget | Variance | Budget_Ach_% | GP_Bil | GM_% | VIP | Rev/VIP |")
    print("| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
    for _, sr in sub.iterrows():
        print(
            f"| {sr['product_line']} | {sr['revenue_actual_bil']:.2f} | {sr['rev_share_pct']:.2f}% | "
            f"{sr['revenue_budget_bil']:.2f} | {sr['revenue_variance_bil']:+.2f} | {sr['budget_ach_pct']:.2f}% | "
            f"{sr['gross_profit_bil']:.4f} | {sr['gm_pct']:.2f}% | {int(sr['vip_customer_count']):,} | {sr['rev_per_vip']:.2f} |"
        )
