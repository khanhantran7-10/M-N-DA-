import pandas as pd
import numpy as np
from scipy import stats
import sys

# Ensure UTF-8 output on Windows consoles
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

pd.set_option("display.max_columns", 30)
pd.set_option("display.width", 160)
pd.set_option("display.float_format", lambda x: f"{x:,.4f}")

ORDERS_PATH = "highlands_store_orders.csv"
WEATHER_PATH = "highlands_daily_weather.csv"
OUT_CSV = "highlands_merged_clean_data.csv"
OUT_XLSX = "highlands_merged_clean_data.xlsx"

print("=" * 95)
print("BƯỚC 2: GỘP DỮ LIỆU & KIỂM ĐỊNH TƯƠNG QUAN (DATA MERGING & BIVARIATE CORRELATION ANALYSIS)")
print("=" * 95)

# ==============================================================================
# PHẦN 1: TIỀN XỬ LÝ, ÁNH XẠ MIỀN & GỘP BẢNG (MERGE)
# ==============================================================================
orders = pd.read_csv(ORDERS_PATH)
weather = pd.read_csv(WEATHER_PATH)

# 1.1 Chuẩn hóa khóa ngày (date)
orders["order_dt"] = pd.to_datetime(orders["order_timestamp"], format="%Y-%m-%d %H:%M:%S")
orders["date"] = orders["order_dt"].dt.strftime("%Y-%m-%d")
weather["date"] = pd.to_datetime(weather["record_date"], format="%Y-%m-%d").dt.strftime("%Y-%m-%d")

# 1.2 Ánh xạ store_id -> region theo quy tắc đã chốt:
# HL_001 - HL_007: Mien Bac (7 quán)
# HL_008 - HL_013: Mien Trung (6 quán)
# HL_014 - HL_020: Mien Nam (7 quán)
orders["store_num"] = orders["store_id"].str.extract(r"HL_(\d+)").astype(int)

def map_store_to_region(num: int) -> str:
    if 1 <= num <= 7:
        return "Mien Bac"
    elif 8 <= num <= 13:
        return "Mien Trung"
    elif 14 <= num <= 20:
        return "Mien Nam"
    return "Unknown"

orders["region"] = orders["store_num"].apply(map_store_to_region)
store_count_map = {"Mien Bac": 7, "Mien Trung": 6, "Mien Nam": 7}

print("\n[1.1] KIỂM TRA ÁNH XẠ STORE_ID -> REGION")
print("-" * 95)
region_audit = orders.groupby("region").agg(
    num_stores=("store_id", "nunique"),
    store_range=("store_id", lambda s: f"{s.min()} -> {s.max()}"),
    total_orders=("order_id", "nunique"),
    total_cups=("quantity", "sum"),
    total_revenue=("total_amount_vnd", "sum")
).reindex(["Mien Bac", "Mien Trung", "Mien Nam"])
region_audit["aov_vnd"] = region_audit["total_revenue"] / region_audit["total_orders"]
region_audit["rev_per_store_vnd"] = region_audit["total_revenue"] / region_audit["num_stores"]
print(region_audit.to_string())
print(f"Số đơn không ánh xạ được (Unknown): {(orders['region'] == 'Unknown').sum()}")

# 1.3 Tổng hợp POS theo cấp độ [date, region]
pos_total = orders.groupby(["date", "region"], as_index=False).agg(
    daily_revenue=("total_amount_vnd", "sum"),
    daily_cups=("quantity", "sum"),
    daily_orders=("order_id", "nunique")
)
pos_total["daily_aov"] = (pos_total["daily_revenue"] / pos_total["daily_orders"]).round(2)

# Doanh thu & sản lượng tách riêng theo từng nhóm sản phẩm
cat_slug = {
    "Freeze": "freeze",
    "Tea": "tea",
    "Traditional Coffee": "traditional_coffee",
    "Bakery": "bakery"
}
orders["cat_slug"] = orders["drink_category"].map(cat_slug)

rev_pivot = orders.pivot_table(
    index=["date", "region"], columns="cat_slug", values="total_amount_vnd", aggfunc="sum", fill_value=0
).add_prefix("rev_").reset_index()

cups_pivot = orders.pivot_table(
    index=["date", "region"], columns="cat_slug", values="quantity", aggfunc="sum", fill_value=0
).add_prefix("cups_").reset_index()

pos_agg = pos_total.merge(rev_pivot, on=["date", "region"], how="left") \
                   .merge(cups_pivot, on=["date", "region"], how="left")

# 1.4 Gộp bảng POS tổng hợp với highlands_daily_weather.csv theo khóa [date, region]
merged_left = weather.merge(pos_agg, on=["date", "region"], how="left", indicator=True)
merged_inner = weather.merge(pos_agg, on=["date", "region"], how="inner")

print("\n[1.2] KIỂM TRA ĐỐI SOÁT SAU KHI MERGE (RECONCILIATION AUDIT)")
print("-" * 95)
print(f"- Số dòng weather gốc                 : {len(weather)}")
print(f"- Số dòng POS tổng hợp [date, region] : {len(pos_agg)}")
print(f"- Số dòng Left Join (weather -> POS)  : {len(merged_left)}")
print(f"- Số dòng Inner Join                  : {len(merged_inner)}")
print(f"- Phân bổ trạng thái _merge (Left)    : {merged_left['_merge'].value_counts().to_dict()}")

# Clean columns & add normalized / share metrics
merged = merged_left.drop(columns=["_merge"]).copy()
merged["num_stores"] = merged["region"].map(store_count_map)
merged["rev_per_store_day"] = (merged["daily_revenue"] / merged["num_stores"]).round(2)
merged["cups_per_store_day"] = (merged["daily_cups"] / merged["num_stores"]).round(4)

for slug in ["freeze", "tea", "traditional_coffee", "bakery"]:
    merged[f"rev_share_{slug}_pct"] = (merged[f"rev_{slug}"] / merged["daily_revenue"] * 100).round(2)
    merged[f"cups_share_{slug}_pct"] = (merged[f"cups_{slug}"] / merged["daily_cups"] * 100).round(2)

# Reorder columns cleanly
ordered_cols = [
    "date", "record_date", "region", "num_stores",
    "avg_temperature_c", "rainfall_mm", "weather_condition", "is_weekend", "peak_footfall_index",
    "daily_orders", "daily_cups", "daily_revenue", "daily_aov",
    "rev_per_store_day", "cups_per_store_day",
    "rev_freeze", "rev_tea", "rev_traditional_coffee", "rev_bakery",
    "cups_freeze", "cups_tea", "cups_traditional_coffee", "cups_bakery",
    "rev_share_freeze_pct", "rev_share_tea_pct", "rev_share_traditional_coffee_pct", "rev_share_bakery_pct",
    "cups_share_freeze_pct", "cups_share_tea_pct", "cups_share_traditional_coffee_pct", "cups_share_bakery_pct"
]
merged = merged[ordered_cols].sort_values(["date", "region"]).reset_index(drop=True)

# Reconciliation check
raw_rev = int(orders["total_amount_vnd"].sum())
raw_cups = int(orders["quantity"].sum())
raw_orders = int(orders["order_id"].nunique())

m_rev = int(merged["daily_revenue"].sum())
m_cups = int(merged["daily_cups"].sum())
m_orders = int(merged["daily_orders"].sum())
m_cat_rev = int(merged[["rev_freeze", "rev_tea", "rev_traditional_coffee", "rev_bakery"]].sum().sum())
m_cat_cups = int(merged[["cups_freeze", "cups_tea", "cups_traditional_coffee", "cups_bakery"]].sum().sum())

print(f"\n- Đối soát Control Totals trước & sau Merge:")
print(f"  + Tổng doanh thu : Gốc = {raw_rev:>12,} VNĐ | Sau merge = {m_rev:>12,} VNĐ | Tổng 4 nhóm = {m_cat_rev:>12,} VNĐ | Lệch = {m_rev - raw_rev}")
print(f"  + Tổng số ly     : Gốc = {raw_cups:>12,} ly  | Sau merge = {m_cups:>12,} ly  | Tổng 4 nhóm = {m_cat_cups:>12,} ly  | Lệch = {m_cups - raw_cups}")
print(f"  + Tổng số đơn    : Gốc = {raw_orders:>12,} đơn | Sau merge = {m_orders:>12,} đơn | Lệch = {m_orders - raw_orders}")
print(f"  + Tổng ô Null sau merge: {merged.isna().sum().sum()}")

assert m_rev == raw_rev == m_cat_rev, "THẤT THOÁT DOANH THU SAU MERGE!"
assert m_cups == raw_cups == m_cat_cups, "THẤT THOÁT SỐ LY SAU MERGE!"
assert m_orders == raw_orders, "THẤT THOÁT SỐ ĐƠN SAU MERGE!"

# Export clean merged dataset
merged.to_csv(OUT_CSV, index=False, encoding="utf-8-sig")
merged.to_excel(OUT_XLSX, index=False)
print(f"\n=> Đã xuất dữ liệu tổng hợp sạch thành công: {OUT_CSV} và {OUT_XLSX} ({merged.shape[0]} dòng x {merged.shape[1]} cột)")

# ==============================================================================
# HELPER FUNCTIONS FOR CORRELATION TESTS
# ==============================================================================
def sig_label(p: float) -> str:
    if p < 0.001:
        return "*** (p < 0.001)"
    elif p < 0.01:
        return "**  (p < 0.01)"
    elif p < 0.05:
        return "*   (p < 0.05)"
    elif p < 0.10:
        return ".   (p < 0.10 - cận biên)"
    return "ns  (không ý nghĩa)"

def strength_label(r: float) -> str:
    ar = abs(r)
    direction = "dương" if r >= 0 else "âm"
    if ar >= 0.7:
        return f"Rất mạnh ({direction})"
    elif ar >= 0.5:
        return f"Mạnh ({direction})"
    elif ar >= 0.3:
        return f"Trung bình ({direction})"
    elif ar >= 0.1:
        return f"Yếu ({direction})"
    return "Rất yếu / Không tương quan"

def run_corr_table(df, x_cols, y_cols):
    rows = []
    for x in x_cols:
        for y in y_cols:
            r, p = stats.pearsonr(df[x], df[y])
            rows.append({
                "Biến thời tiết (X)": x,
                "Biến kinh doanh (Y)": y,
                "n": len(df),
                "Pearson r": round(r, 4),
                "p-value": round(p, 6),
                "Mức ý nghĩa (α=0.05)": sig_label(p),
                "Độ mạnh": strength_label(r)
            })
    return pd.DataFrame(rows)

# ==============================================================================
# PHẦN 2: KIỂM ĐỊNH 1 (TỔNG THỂ, n = 93)
# ==============================================================================
print("\n" + "=" * 95)
print("[2.1] KIỂM ĐỊNH 1 (TỔNG THỂ - n = 93 [Ngày - Miền]): THỜI TIẾT vs DOANH THU, SẢN LƯỢNG, FOOTFALL")
print("=" * 95)

k1_df = run_corr_table(
    merged,
    x_cols=["avg_temperature_c", "rainfall_mm"],
    y_cols=["daily_revenue", "daily_cups", "daily_orders", "daily_aov", "rev_per_store_day", "peak_footfall_index"]
)
print(k1_df.to_string(index=False))

# Full symmetric Pearson r and p-value matrices for core variables
core_vars = ["avg_temperature_c", "rainfall_mm", "daily_revenue", "daily_cups", "peak_footfall_index"]
r_mat = pd.DataFrame(index=core_vars, columns=core_vars, dtype=float)
p_mat = pd.DataFrame(index=core_vars, columns=core_vars, dtype=float)
for c1 in core_vars:
    for c2 in core_vars:
        r_val, p_val = stats.pearsonr(merged[c1], merged[c2])
        r_mat.loc[c1, c2] = r_val
        p_mat.loc[c1, c2] = p_val

print("\nMa trận hệ số tương quan Pearson (r) - Toàn bộ biến cốt lõi (n = 93):")
print(r_mat.round(4).to_string())
print("\nMa trận p-value tương ứng (n = 93):")
print(p_mat.round(6).to_string())

# Also check is_weekend & footfall vs revenue for business context
print("\nKiểm định bổ sung (Bối cảnh vận hành: peak_footfall_index & is_weekend vs POS):")
k1_extra = run_corr_table(
    merged,
    x_cols=["peak_footfall_index", "is_weekend"],
    y_cols=["daily_revenue", "daily_cups", "daily_orders", "peak_footfall_index"]
)
k1_extra = k1_extra[k1_extra["Biến thời tiết (X)"] != k1_extra["Biến kinh doanh (Y)"]]
print(k1_extra.to_string(index=False))

# ==============================================================================
# PHẦN 3: KIỂM ĐỊNH 2 (THEO NHÓM SẢN PHẨM, n = 93)
# ==============================================================================
print("\n" + "=" * 95)
print("[2.2] KIỂM ĐỊNH 2 (THEO NHÓM SẢN PHẨM - n = 93): NHIỆT ĐỘ & LƯỢNG MƯA vs TỪNG NHÓM MÓN")
print("=" * 95)

cat_targets = [
    "rev_freeze", "cups_freeze", "rev_share_freeze_pct",
    "rev_tea", "cups_tea", "rev_share_tea_pct",
    "rev_traditional_coffee", "cups_traditional_coffee", "rev_share_traditional_coffee_pct",
    "rev_bakery", "cups_bakery", "rev_share_bakery_pct"
]
k2_temp = run_corr_table(merged, ["avg_temperature_c"], cat_targets)
print("--- Tương quan với Nhiệt độ (avg_temperature_c) ---")
print(k2_temp.to_string(index=False))

k2_rain = run_corr_table(merged, ["rainfall_mm"], ["rev_freeze", "cups_freeze", "rev_tea", "cups_tea", "rev_traditional_coffee", "cups_traditional_coffee", "rev_bakery", "cups_bakery"])
print("\n--- Tương quan với Lượng mưa (rainfall_mm) ---")
print(k2_rain.to_string(index=False))

# ==============================================================================
# PHẦN 4: KIỂM ĐỊNH 3 (THEO VÙNG MIỀN & NGƯỠNG NHIỆT ĐỘ)
# ==============================================================================
print("\n" + "=" * 95)
print("[2.3A] KIỂM ĐỊNH 3A (THEO VÙNG MIỀN - n = 31/miền): SO SÁNH ĐỘ NHẠY CẢM 3 MIỀN")
print("=" * 95)

reg_rows = []
for reg in ["Mien Bac", "Mien Trung", "Mien Nam"]:
    sub = merged[merged["region"] == reg]
    for x in ["avg_temperature_c", "rainfall_mm"]:
        for y in ["daily_revenue", "daily_cups", "peak_footfall_index", "rev_freeze", "rev_tea", "rev_traditional_coffee", "rev_bakery"]:
            r, p = stats.pearsonr(sub[x], sub[y])
            reg_rows.append({
                "Miền": reg,
                "Biến X": x,
                "Biến Y": y,
                "n": len(sub),
                "Pearson r": round(r, 4),
                "p-value": round(p, 6),
                "Ý nghĩa": sig_label(p)
            })
k3_reg_df = pd.DataFrame(reg_rows)
print(k3_reg_df.to_string(index=False))

# Regional summary table of category mix
print("\n--- Cơ cấu doanh thu & sản lượng theo vùng miền ---")
reg_mix_rows = []
for reg in ["Mien Bac", "Mien Trung", "Mien Nam"]:
    sub = merged[merged["region"] == reg]
    tot_r = sub["daily_revenue"].sum()
    tot_c = sub["daily_cups"].sum()
    reg_mix_rows.append({
        "Miền": reg,
        "Số quán": sub["num_stores"].iloc[0],
        "Nhiệt độ TB (°C)": round(sub["avg_temperature_c"].mean(), 2),
        "Mưa TB (mm/ngày)": round(sub["rainfall_mm"].mean(), 2),
        "Footfall TB": round(sub["peak_footfall_index"].mean(), 2),
        "DT TB/ngày (VNĐ)": round(sub["daily_revenue"].mean(), 0),
        "DT TB/quán/ngày (VNĐ)": round(sub["rev_per_store_day"].mean(), 0),
        "%DT Freeze": round(sub["rev_freeze"].sum() / tot_r * 100, 2),
        "%DT Tea": round(sub["rev_tea"].sum() / tot_r * 100, 2),
        "%DT Coffee": round(sub["rev_traditional_coffee"].sum() / tot_r * 100, 2),
        "%DT Bakery": round(sub["rev_bakery"].sum() / tot_r * 100, 2),
    })
print(pd.DataFrame(reg_mix_rows).to_string(index=False))

print("\n" + "=" * 95)
print("[2.3B] KIỂM ĐỊNH 3B (NGƯỠNG NHIỆT ĐỘ): SO SÁNH DOANH THU & TỶ TRỌNG NHÓM MÓN THEO NGƯỠNG")
print("=" * 95)

def summarize_threshold(df, mask, label_low, label_high):
    rows = []
    for cond_label, sub in [(label_low, df[~mask]), (label_high, df[mask])]:
        tot_r = sub["daily_revenue"].sum()
        tot_c = sub["daily_cups"].sum()
        rows.append({
            "Nhóm ngưỡng": cond_label,
            "Số ngày-miền (n)": len(sub),
            "DT TB/ngày-miền": round(sub["daily_revenue"].mean(), 0),
            "DT TB/quán/ngày": round(sub["rev_per_store_day"].mean(), 0),
            "Ly TB/ngày-miền": round(sub["daily_cups"].mean(), 2),
            "Footfall TB": round(sub["peak_footfall_index"].mean(), 2),
            "DT TB Freeze": round(sub["rev_freeze"].mean(), 0),
            "DT TB Tea": round(sub["rev_tea"].mean(), 0),
            "DT TB Coffee": round(sub["rev_traditional_coffee"].mean(), 0),
            "DT TB Bakery": round(sub["rev_bakery"].mean(), 0),
            "%DT Freeze": round(sub["rev_freeze"].sum() / tot_r * 100, 2),
            "%DT Tea": round(sub["rev_tea"].sum() / tot_r * 100, 2),
            "%DT Coffee": round(sub["rev_traditional_coffee"].sum() / tot_r * 100, 2),
            "%DT Bakery": round(sub["rev_bakery"].sum() / tot_r * 100, 2),
        })
    res = pd.DataFrame(rows)
    # % change row (High vs Low)
    low_row = res.iloc[0]
    high_row = res.iloc[1]
    pct_diff = {"Nhóm ngưỡng": f"Chênh lệch ({label_high} vs {label_low})", "Số ngày-miền (n)": ""}
    for col in ["DT TB/ngày-miền", "DT TB/quán/ngày", "Ly TB/ngày-miền", "Footfall TB",
                "DT TB Freeze", "DT TB Tea", "DT TB Coffee", "DT TB Bakery"]:
        pct_diff[col] = f"{(high_row[col] - low_row[col]) / low_row[col] * 100:+.2f}%"
    for col in ["%DT Freeze", "%DT Tea", "%DT Coffee", "%DT Bakery"]:
        pct_diff[col] = f"{(high_row[col] - low_row[col]):+.2f} đpt"
    # Welch's t-test for daily_revenue and rev_freeze
    t_rev, p_rev = stats.ttest_ind(df[mask]["daily_revenue"], df[~mask]["daily_revenue"], equal_var=False)
    t_frz, p_frz = stats.ttest_ind(df[mask]["rev_freeze"], df[~mask]["rev_freeze"], equal_var=False)
    t_ff, p_ff = stats.ttest_ind(df[mask]["peak_footfall_index"], df[~mask]["peak_footfall_index"], equal_var=False)
    return res, pd.DataFrame([pct_diff]), (t_rev, p_rev, t_frz, p_frz, t_ff, p_ff)

for thresh in [26.0, 28.0, 30.0]:
    res, diff, tvals = summarize_threshold(
        merged, merged["avg_temperature_c"] > thresh, f"<= {thresh:.0f}°C", f"> {thresh:.0f}°C"
    )
    print(f"\n--- Ngưỡng nhiệt độ {thresh:.0f}°C ---")
    print(res.to_string(index=False))
    print(diff.to_string(index=False))
    print(f"  Welch t-test (> {thresh:.0f}°C vs <= {thresh:.0f}°C): "
          f"daily_revenue p={tvals[1]:.4f} | rev_freeze p={tvals[3]:.4f} | peak_footfall p={tvals[5]:.4f}")

# Multi-band temperature buckets
print("\n--- Phân tích chi tiết theo 4 dải nhiệt độ (<24°C | 24-28°C | 28-30°C | >30°C) ---")
bins = [-np.inf, 24.0, 28.0, 30.0, np.inf]
labels = ["< 24°C (Mát/Lạnh)", "24–28°C (Ôn hòa)", "28–30°C (Nóng nhẹ)", "> 30°C (Nắng nóng)"]
merged["temp_band"] = pd.cut(merged["avg_temperature_c"], bins=bins, labels=labels)

band_rows = []
for band in labels:
    sub = merged[merged["temp_band"] == band]
    tot_r = sub["daily_revenue"].sum()
    tot_c = sub["daily_cups"].sum()
    band_rows.append({
        "Dải nhiệt độ": band,
        "n": len(sub),
        "DT TB/ngày-miền": round(sub["daily_revenue"].mean(), 0),
        "DT TB/quán/ngày": round(sub["rev_per_store_day"].mean(), 0),
        "Ly TB/ngày-miền": round(sub["daily_cups"].mean(), 2),
        "AOV TB": round(sub["daily_revenue"].sum() / sub["daily_orders"].sum(), 0),
        "Footfall TB": round(sub["peak_footfall_index"].mean(), 2),
        "%DT Freeze": round(sub["rev_freeze"].sum() / tot_r * 100, 2),
        "%DT Tea": round(sub["rev_tea"].sum() / tot_r * 100, 2),
        "%DT Coffee": round(sub["rev_traditional_coffee"].sum() / tot_r * 100, 2),
        "%DT Bakery": round(sub["rev_bakery"].sum() / tot_r * 100, 2),
        "%Ly Freeze": round(sub["cups_freeze"].sum() / tot_c * 100, 2),
        "%Ly Tea": round(sub["cups_tea"].sum() / tot_c * 100, 2),
        "%Ly Coffee": round(sub["cups_traditional_coffee"].sum() / tot_c * 100, 2),
    })
band_df = pd.DataFrame(band_rows)
print(band_df.to_string(index=False))

# Bonus: Weather condition & Rainfall thresholds & Weekend comparison (for Senior DA completeness)
print("\n--- Phân tích bổ sung theo Điều kiện thời tiết (weather_condition) & Cuối tuần (is_weekend) ---")
wc_rows = []
for cond in ["Sunny", "Cloudy", "Rainy"]:
    sub = merged[merged["weather_condition"] == cond]
    tot_r = sub["daily_revenue"].sum()
    wc_rows.append({
        "Thời tiết": cond,
        "n": len(sub),
        "Mưa TB (mm)": round(sub["rainfall_mm"].mean(), 2),
        "Footfall TB": round(sub["peak_footfall_index"].mean(), 2),
        "DT TB/ngày-miền": round(sub["daily_revenue"].mean(), 0),
        "Ly TB/ngày-miền": round(sub["daily_cups"].mean(), 2),
        "%DT Freeze": round(sub["rev_freeze"].sum() / tot_r * 100, 2),
        "%DT Tea": round(sub["rev_tea"].sum() / tot_r * 100, 2),
        "%DT Coffee": round(sub["rev_traditional_coffee"].sum() / tot_r * 100, 2),
    })
print(pd.DataFrame(wc_rows).to_string(index=False))

wk_rows = []
for wk, lbl in [(0, "Ngày thường (T2-T6)"), (1, "Cuối tuần (T7-CN)")]:
    sub = merged[merged["is_weekend"] == wk]
    tot_r = sub["daily_revenue"].sum()
    wk_rows.append({
        "Loại ngày": lbl,
        "n": len(sub),
        "Footfall TB": round(sub["peak_footfall_index"].mean(), 2),
        "Đơn TB/ngày-miền": round(sub["daily_orders"].mean(), 2),
        "Ly TB/ngày-miền": round(sub["daily_cups"].mean(), 2),
        "DT TB/ngày-miền": round(sub["daily_revenue"].mean(), 0),
        "AOV TB": round(sub["daily_revenue"].sum() / sub["daily_orders"].sum(), 0),
    })
wk_df = pd.DataFrame(wk_rows)
print("\nSo sánh Ngày thường vs Cuối tuần:")
print(wk_df.to_string(index=False))
t_wk_rev, p_wk_rev = stats.ttest_ind(merged[merged["is_weekend"]==1]["daily_revenue"], merged[merged["is_weekend"]==0]["daily_revenue"], equal_var=False)
t_wk_ff, p_wk_ff = stats.ttest_ind(merged[merged["is_weekend"]==1]["peak_footfall_index"], merged[merged["is_weekend"]==0]["peak_footfall_index"], equal_var=False)
print(f"  Welch t-test (Cuối tuần vs Ngày thường): daily_revenue p={p_wk_rev:.4f} | peak_footfall_index p={p_wk_ff:.4f}")
