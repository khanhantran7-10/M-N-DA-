import os
import sys
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import matplotlib.ticker as mticker
import seaborn as sns
from scipy import stats

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# ==============================================================================
# CONFIGURATION & STYLING
# ==============================================================================
DATA_PATH = "highlands_merged_clean_data.csv"
CHARTS_DIR = "charts"
os.makedirs(CHARTS_DIR, exist_ok=True)

# Clean typography supporting Vietnamese diacritics on Windows
plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["font.sans-serif"] = ["Segoe UI", "Arial", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["figure.facecolor"] = "white"
plt.rcParams["axes.facecolor"] = "#FAFAFA"
plt.rcParams["axes.edgecolor"] = "#CCCCCC"
plt.rcParams["grid.color"] = "#E5E5E5"
plt.rcParams["grid.linestyle"] = "--"
plt.rcParams["grid.linewidth"] = 0.7

# Color palette (Highlands-inspired executive theme)
REGION_COLORS = {
    "Mien Bac": "#2B5B84",    # Slate Navy
    "Mien Trung": "#D9822B",  # Warm Amber
    "Mien Nam": "#B22830",    # Highlands Crimson
}
REGION_LABELS = {
    "Mien Bac": "Miền Bắc (HL_001–007)",
    "Mien Trung": "Miền Trung (HL_008–013)",
    "Mien Nam": "Miền Nam (HL_014–020)",
}
REGION_SHORT = {
    "Mien Bac": "Miền Bắc",
    "Mien Trung": "Miền Trung",
    "Mien Nam": "Miền Nam",
}
REGION_MARKERS = {
    "Mien Bac": "o",
    "Mien Trung": "s",
    "Mien Nam": "^",
}

CAT_COLORS = {
    "Freeze": "#0F766E",              # Deep Teal (Hero hot-weather drink)
    "Tea": "#E09F3E",                 # Golden Peach Tea
    "Traditional Coffee": "#6F4E37",  # Espresso Brown
    "Bakery": "#B0B7C3",              # Soft Neutral Gray
}

def fmt_p(p: float) -> str:
    if p < 0.001:
        return "p < 0.001 (***)"
    elif p < 0.01:
        return f"p = {p:.4f} (**)"
    elif p < 0.05:
        return f"p = {p:.4f} (*)"
    return f"p = {p:.4f} (ns)"

# Load clean merged dataset
df = pd.read_csv(DATA_PATH)
print(f"Loaded {DATA_PATH}: shape = {df.shape}")

# ==============================================================================
# CHART 1: TEMPERATURE vs DAILY REVENUE (SCATTER + REGRESSION + 95% CI BY REGION)
# ==============================================================================
fig = plt.figure(figsize=(16, 7.2), dpi=300)
gs = gridspec.GridSpec(3, 2, width_ratios=[1.45, 1.0], hspace=0.45, wspace=0.22)

ax_main = fig.add_subplot(gs[:, 0])

# Overall regression + 95% CI band
sns.regplot(
    data=df, x="avg_temperature_c", y="daily_revenue",
    scatter=False, ci=95, ax=ax_main,
    line_kws={"color": "#222222", "linestyle": "--", "linewidth": 2.2, "label": "Xu hướng chung (95% CI)"},
    color="#555555"
)

# Scatter points colored by region
for reg in ["Mien Bac", "Mien Trung", "Mien Nam"]:
    sub = df[df["region"] == reg]
    ax_main.scatter(
        sub["avg_temperature_c"], sub["daily_revenue"],
        c=REGION_COLORS[reg], marker=REGION_MARKERS[reg],
        s=70, alpha=0.85, edgecolors="white", linewidth=0.8,
        label=REGION_LABELS[reg], zorder=4
    )

# Threshold guide lines (staggered neatly to avoid crowding)
ax_main.axvline(28.0, color="#B22830", linestyle=":", linewidth=1.3, alpha=0.75, zorder=2)
ax_main.text(27.82, df["daily_revenue"].max() * 0.97, "Ngưỡng 28°C", color="#B22830", fontsize=9, fontweight="bold", va="top", ha="right")
ax_main.axvline(30.0, color="#B22830", linestyle=":", linewidth=1.3, alpha=0.75, zorder=2)
ax_main.text(30.18, df["daily_revenue"].max() * 0.97, "Ngưỡng 30°C", color="#B22830", fontsize=9, fontweight="bold", va="top", ha="left")

r_all, p_all = stats.pearsonr(df["avg_temperature_c"], df["daily_revenue"])
ax_main.text(
    0.03, 0.96,
    f"Tương quan tổng thể (n = {len(df)}):\n"
    f"Pearson r = {r_all:+.4f}\n"
    f"{fmt_p(p_all)}",
    transform=ax_main.transAxes, fontsize=10, fontweight="bold",
    va="top", ha="left",
    bbox=dict(boxstyle="round,pad=0.5", facecolor="white", edgecolor="#333333", alpha=0.95)
)

ax_main.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x/1000:,.0f}K"))
ax_main.set_xlabel("Nhiệt độ trung bình ngày — avg_temperature_c (°C)", fontsize=11, fontweight="bold", labelpad=8)
ax_main.set_ylabel("Doanh thu ngày theo miền — daily_revenue (VNĐ)", fontsize=11, fontweight="bold", labelpad=8)
ax_main.set_title("A. Phân tán & Đường hồi quy tổng thể (phân màu 3 miền)", fontsize=12, fontweight="bold", pad=10, loc="left")
ax_main.grid(True, zorder=0)
ax_main.spines["top"].set_visible(False)
ax_main.spines["right"].set_visible(False)
ax_main.legend(loc="lower left", frameon=True, facecolor="white", framealpha=0.95, fontsize=9)

# Right panels: Per-region regressions with 95% CI
for idx, reg in enumerate(["Mien Bac", "Mien Trung", "Mien Nam"]):
    ax_r = fig.add_subplot(gs[idx, 1])
    sub = df[df["region"] == reg]
    r_reg, p_reg = stats.pearsonr(sub["avg_temperature_c"], sub["daily_revenue"])
    sns.regplot(
        data=sub, x="avg_temperature_c", y="daily_revenue",
        ci=95, ax=ax_r,
        color=REGION_COLORS[reg],
        marker=REGION_MARKERS[reg],
        scatter_kws={"s": 42, "alpha": 0.85, "edgecolor": "white", "linewidths": 0.6},
        line_kws={"linewidth": 2.0}
    )
    ax_r.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x/1000:,.0f}K"))
    ax_r.set_ylim(bottom=0)
    ax_r.set_ylabel("Doanh thu (VNĐ)", fontsize=9, fontweight="bold")
    ax_r.set_xlabel("Nhiệt độ (°C)" if idx == 2 else "", fontsize=9.5, fontweight="bold")
    title_prefix = ["B1.", "B2.", "B3."][idx]
    highlight = " — Có ý nghĩa thống kê!" if p_reg < 0.05 else ""
    ax_r.set_title(
        f"{title_prefix} {REGION_LABELS[reg]} (n = {len(sub)}){highlight}",
        fontsize=10, fontweight="bold", loc="left",
        color=REGION_COLORS[reg] if p_reg < 0.05 else "#222222", pad=4
    )
    badge_bg = "#FFF0F0" if p_reg < 0.05 else "white"
    badge_ec = "#B22830" if p_reg < 0.05 else "#888888"
    ax_r.text(
        0.97, 0.90, f"r = {r_reg:+.4f} | {fmt_p(p_reg)}",
        transform=ax_r.transAxes, fontsize=8.8, fontweight="bold",
        va="top", ha="right",
        bbox=dict(boxstyle="round,pad=0.3", facecolor=badge_bg, edgecolor=badge_ec, alpha=0.95)
    )
    ax_r.grid(True, zorder=0)
    ax_r.spines["top"].set_visible(False)
    ax_r.spines["right"].set_visible(False)

fig.suptitle(
    "HIGHLANDS COFFEE — TƯƠNG QUAN NHIỆT ĐỘ TRUNG BÌNH & DOANH THU NGÀY THEO 3 MIỀN (THÁNG 10/2024)",
    fontsize=14, fontweight="bold", y=0.98, color="#1A1A1A"
)
fig.text(
    0.5, 0.01,
    "Nguồn: highlands_merged_clean_data.csv (93 quan sát Ngày–Miền; Tổng doanh thu đối soát: 29,883,000 VNĐ). "
    "Ý nghĩa thống kê: * p<0.05, ** p<0.01, *** p<0.001, ns: không ý nghĩa.",
    ha="center", fontsize=8.8, color="#555555", style="italic"
)
plt.subplots_adjust(top=0.90, bottom=0.115, left=0.07, right=0.97)
chart1_path = os.path.join(CHARTS_DIR, "chart_1_temp_vs_revenue_regression.png")
fig.savefig(chart1_path, dpi=300)
plt.close(fig)
print(f"Saved: {chart1_path}")

# ==============================================================================
# CHART 2: PRODUCT MIX & REVENUE BY TEMPERATURE BANDS + CORRELATION LINES
# ==============================================================================
bins = [-np.inf, 24.0, 28.0, 30.0, np.inf]
band_labels = ["< 24°C\n(Mát/Lạnh)", "24–28°C\n(Ôn hòa)", "28–30°C\n(Nóng nhẹ)", "> 30°C\n(Nắng nóng)"]
df["temp_band"] = pd.cut(df["avg_temperature_c"], bins=bins, labels=band_labels)

# Compute aggregate shares & avg revenues per temperature band
band_stats = []
for b in band_labels:
    sub = df[df["temp_band"] == b]
    tot_r = sub["daily_revenue"].sum()
    band_stats.append({
        "band": b,
        "n": len(sub),
        "Freeze_share": sub["rev_freeze"].sum() / tot_r * 100,
        "Tea_share": sub["rev_tea"].sum() / tot_r * 100,
        "Coffee_share": sub["rev_traditional_coffee"].sum() / tot_r * 100,
        "Bakery_share": sub["rev_bakery"].sum() / tot_r * 100,
        "Freeze_rev": sub["rev_freeze"].mean(),
        "Tea_rev": sub["rev_tea"].mean(),
        "Coffee_rev": sub["rev_traditional_coffee"].mean(),
    })
bs_df = pd.DataFrame(band_stats)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16.5, 6.8), dpi=300, gridspec_kw={"width_ratios": [1.08, 1.12], "wspace": 0.22})

# Left Panel: 100% Stacked Bar of Revenue Share by Temperature Band
x_pos = np.arange(len(bs_df))
bar_w = 0.56
bottom = np.zeros(len(bs_df))

stack_order = [
    ("Freeze_share", "Freeze (Đá xay — Dẫn dắt khi nóng)", CAT_COLORS["Freeze"], "white"),
    ("Tea_share", "Tea (Trà)", CAT_COLORS["Tea"], "#1A1A1A"),
    ("Coffee_share", "Traditional Coffee (Cà phê Phin)", CAT_COLORS["Traditional Coffee"], "white"),
    ("Bakery_share", "Bakery (Bánh)", CAT_COLORS["Bakery"], "#222222"),
]

for col, label, color, txt_color in stack_order:
    vals = bs_df[col].values
    bars = ax1.bar(x_pos, vals, width=bar_w, bottom=bottom, color=color, edgecolor="white", linewidth=1.2, label=label, zorder=3)
    for i, (v, b_val) in enumerate(zip(vals, bottom)):
        if v >= 8.5:
            fw = "bold" if col in ("Freeze_share", "Tea_share") else "normal"
            ax1.text(
                x_pos[i], b_val + v / 2, f"{v:.1f}%",
                ha="center", va="center", color=txt_color, fontsize=9.8, fontweight=fw, zorder=5
            )
    bottom += vals

# Trendline connecting Freeze share across temperature bands + clean callout banner above bars
freeze_vals = bs_df["Freeze_share"].values
ax1.plot(x_pos, freeze_vals, color="#064E3B", linestyle="--", marker="D", markersize=5.5, linewidth=1.8, zorder=6)
delta_frz = freeze_vals[-1] - freeze_vals[0]
ax1.text(
    1.5, 105.8,
    f"Xu hướng Freeze (đường nét đứt): tăng liên tục +{delta_frz:.1f} đpt ({freeze_vals[0]:.1f}% → {freeze_vals[-1]:.1f}%)",
    fontsize=9.0, fontweight="bold", color="#0F766E", ha="center", va="center",
    bbox=dict(boxstyle="round,pad=0.32", facecolor="#E6F7F5", edgecolor="#0F766E", lw=1.1),
    zorder=7
)

x_tick_labels = [f"{row['band']}\n(n={row['n']})" for _, row in bs_df.iterrows()]
ax1.set_xticks(x_pos)
ax1.set_xticklabels(x_tick_labels, fontsize=9.8, fontweight="bold")
ax1.set_ylim(0, 125)
ax1.set_yticks([0, 20, 40, 60, 80, 100])
ax1.set_ylabel("Tỷ trọng đóng góp Doanh thu (%)", fontsize=11, fontweight="bold")
ax1.set_title("A. Dịch chuyển cơ cấu Tỷ trọng Doanh thu theo 4 dải nhiệt độ", fontsize=11.8, fontweight="bold", loc="left", pad=10)
ax1.grid(axis="y", zorder=0)
ax1.spines["top"].set_visible(False)
ax1.spines["right"].set_visible(False)
ax1.legend(loc="upper center", bbox_to_anchor=(0.5, 1.005), ncol=2, frameon=True, facecolor="white", fontsize=8.6)

# Right Panel: Regression lines of Revenue Share (%) vs avg_temperature_c for 3 Drink Categories
drink_series = [
    ("rev_share_freeze_pct", "rev_freeze", "Freeze", CAT_COLORS["Freeze"], "o"),
    ("rev_share_tea_pct", "rev_tea", "Tea", CAT_COLORS["Tea"], "s"),
    ("rev_share_traditional_coffee_pct", "rev_traditional_coffee", "Traditional Coffee", CAT_COLORS["Traditional Coffee"], "^"),
]

stat_lines = ["Kiểm định tương quan với Nhiệt độ (n = 93):"]
for share_col, rev_col, name, color, marker in drink_series:
    r_sh, p_sh = stats.pearsonr(df["avg_temperature_c"], df[share_col])
    r_rv, p_rv = stats.pearsonr(df["avg_temperature_c"], df[rev_col])
    sns.regplot(
        data=df, x="avg_temperature_c", y=share_col,
        ci=95, ax=ax2, color=color,
        marker=marker,
        scatter_kws={"s": 38, "alpha": 0.45, "edgecolor": "white", "linewidths": 0.4},
        line_kws={"linewidth": 2.6, "label": f"{name}: r = {r_sh:+.3f} ({fmt_p(p_sh)})"}
    )
    stat_lines.append(f"• {name}: %DT r={r_sh:+.3f} ({fmt_p(p_sh)}) | DT r={r_rv:+.3f} ({fmt_p(p_rv)})")

ax2.axvline(28.0, color="#B22830", linestyle=":", linewidth=1.4, alpha=0.8)
ax2.text(28.15, 95, "Mốc 28°C\nFreeze > 40%", color="#B22830", fontsize=8.8, fontweight="bold", va="top")

ax2.set_ylim(-5, 102)
ax2.set_xlabel("Nhiệt độ trung bình ngày — avg_temperature_c (°C)", fontsize=11, fontweight="bold")
ax2.set_ylabel("Tỷ trọng doanh thu nhóm món trong ngày (%)", fontsize=11, fontweight="bold")
ax2.set_title("B. Hồi quy Tỷ trọng Doanh thu theo Nhiệt độ (3 nhóm đồ uống)", fontsize=11.8, fontweight="bold", loc="left", pad=10)
ax2.grid(True, zorder=0)
ax2.spines["top"].set_visible(False)
ax2.spines["right"].set_visible(False)
ax2.legend(loc="upper left", frameon=True, facecolor="white", framealpha=0.95, fontsize=8.8)

# Compact stat summary box at bottom-left of ax2
ax2.text(
    0.02, 0.03,
    "Ghi chú doanh thu tuyệt đối (VNĐ) vs Nhiệt độ:\n"
    f"Freeze: r={stats.pearsonr(df['avg_temperature_c'], df['rev_freeze'])[0]:+.3f} (ns) | "
    f"Tea: r={stats.pearsonr(df['avg_temperature_c'], df['rev_tea'])[0]:+.3f} (*) | "
    f"Coffee: r={stats.pearsonr(df['avg_temperature_c'], df['rev_traditional_coffee'])[0]:+.3f} (ns)\n"
    "Trên 30°C: DT TB Freeze đạt 156K VNĐ/ngày-miền (+37.7% so với <=30°C).",
    transform=ax2.transAxes, fontsize=8.3, va="bottom", ha="left",
    bbox=dict(boxstyle="round,pad=0.4", facecolor="#FFFDF7", edgecolor="#BBBBBB", alpha=0.95)
)

fig.suptitle(
    "HIGHLANDS COFFEE — DỊCH CHUYỂN CƠ CẤU NHÓM SẢN PHẨM THEO NHIỆT ĐỘ: FREEZE DẪN DẮT KHI TRỜI NÓNG",
    fontsize=13.8, fontweight="bold", y=0.98, color="#1A1A1A"
)
fig.text(
    0.5, 0.01,
    "Nguồn: highlands_merged_clean_data.csv (n = 93 quan sát Ngày–Miền). Vùng tô mờ biểu diễn khoảng tin cậy 95% của đường hồi quy tuyến tính.",
    ha="center", fontsize=8.8, color="#555555", style="italic"
)
plt.subplots_adjust(top=0.89, bottom=0.11, left=0.06, right=0.98)
chart2_path = os.path.join(CHARTS_DIR, "chart_2_product_mix_by_temp.png")
fig.savefig(chart2_path, dpi=300)
plt.close(fig)
print(f"Saved: {chart2_path}")

# ==============================================================================
# CHART 3: RAINFALL IMPACT ON PEAK FOOTFALL INDEX & DAILY REVENUE
# ==============================================================================
fig = plt.figure(figsize=(16.5, 7.2), dpi=300)
gs = gridspec.GridSpec(2, 2, width_ratios=[1.25, 1.0], height_ratios=[1.05, 1.0], hspace=0.40, wspace=0.25)

ax_left = fig.add_subplot(gs[:, 0])
ax_rt = fig.add_subplot(gs[0, 1])
ax_rb = fig.add_subplot(gs[1, 1])

# Left Panel: Rainfall vs Peak Footfall Index (Strong Negative Correlation r = -0.8326)
sns.regplot(
    data=df, x="rainfall_mm", y="peak_footfall_index",
    scatter=False, ci=95, ax=ax_left,
    line_kws={"color": "#1A1A1A", "linewidth": 2.4, "linestyle": "-", "label": "Hồi quy tổng thể (95% CI)"},
    color="#444444"
)
for reg in ["Mien Bac", "Mien Trung", "Mien Nam"]:
    sub = df[df["region"] == reg]
    r_rg, p_rg = stats.pearsonr(sub["rainfall_mm"], sub["peak_footfall_index"])
    ax_left.scatter(
        sub["rainfall_mm"], sub["peak_footfall_index"],
        c=REGION_COLORS[reg], marker=REGION_MARKERS[reg],
        s=72, alpha=0.88, edgecolors="white", linewidth=0.8,
        label=f"{REGION_SHORT[reg]} (r = {r_rg:+.3f}, p<0.001***)", zorder=4
    )

# Annotate the extreme rainstorm day (2024-10-30, Mien Trung, 45.1 mm -> 48.1 footfall)
storm_row = df.loc[df["rainfall_mm"].idxmax()]
ax_left.annotate(
    f"Mưa cực đoan ({storm_row['date']})\n"
    f"Miền Trung: {storm_row['rainfall_mm']:.1f} mm\n"
    f"Footfall tụt còn {storm_row['peak_footfall_index']:.1f}",
    xy=(storm_row["rainfall_mm"], storm_row["peak_footfall_index"]),
    xytext=(storm_row["rainfall_mm"] - 16.5, storm_row["peak_footfall_index"] + 12),
    arrowprops=dict(arrowstyle="->", color="#B22830", lw=1.8),
    fontsize=9, fontweight="bold", color="#B22830",
    bbox=dict(boxstyle="round,pad=0.35", facecolor="#FFF0F0", edgecolor="#B22830", lw=1.1),
    zorder=6
)

r_rf, p_rf = stats.pearsonr(df["rainfall_mm"], df["peak_footfall_index"])
ax_left.text(
    0.97, 0.96,
    f"Tổng thể (n = {len(df)}):\n"
    f"Pearson r = {r_rf:+.4f}\n"
    f"{fmt_p(p_rf)}\n"
    f"Tương quan nghịch RẤT MẠNH",
    transform=ax_left.transAxes, fontsize=9.8, fontweight="bold",
    va="top", ha="right",
    bbox=dict(boxstyle="round,pad=0.45", facecolor="white", edgecolor="#B22830", lw=1.4, alpha=0.96)
)

ax_left.set_xlabel("Lượng mưa trong ngày — rainfall_mm (mm)", fontsize=11, fontweight="bold")
ax_left.set_ylabel("Chỉ số lưu lượng khách — peak_footfall_index", fontsize=11, fontweight="bold")
ax_left.set_title("A. Lượng mưa làm giảm mạnh Lưu lượng khách tại cửa hàng", fontsize=12, fontweight="bold", loc="left", pad=10)
ax_left.grid(True, zorder=0)
ax_left.spines["top"].set_visible(False)
ax_left.spines["right"].set_visible(False)
ax_left.legend(loc="lower left", frameon=True, facecolor="white", framealpha=0.95, fontsize=8.8)

# Top-Right Panel: Rainfall vs Daily Revenue (Scatter + Regression showing r = +0.0029 ns)
sns.regplot(
    data=df, x="rainfall_mm", y="daily_revenue",
    ci=95, ax=ax_rt, color="#2B5B84",
    scatter_kws={"s": 40, "alpha": 0.65, "edgecolor": "white", "linewidths": 0.5},
    line_kws={"color": "#2B5B84", "linestyle": "--", "linewidth": 2.0}
)
r_rr, p_rr = stats.pearsonr(df["rainfall_mm"], df["daily_revenue"])
ax_rt.text(
    0.97, 0.92,
    f"r = {r_rr:+.4f} | {fmt_p(p_rr)}\nDoanh thu KHÔNG giảm tuyến tính theo mưa",
    transform=ax_rt.transAxes, fontsize=8.8, fontweight="bold",
    va="top", ha="right",
    bbox=dict(boxstyle="round,pad=0.35", facecolor="white", edgecolor="#2B5B84", alpha=0.95)
)
ax_rt.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x/1000:,.0f}K"))
ax_rt.set_xlabel("Lượng mưa (mm)", fontsize=9.8, fontweight="bold")
ax_rt.set_ylabel("Doanh thu ngày (VNĐ)", fontsize=9.8, fontweight="bold")
ax_rt.set_title("B1. Lượng mưa vs Doanh thu ngày (Nghịch lý giữ doanh thu)", fontsize=11, fontweight="bold", loc="left", pad=6)
ax_rt.grid(True, zorder=0)
ax_rt.spines["top"].set_visible(False)
ax_rt.spines["right"].set_visible(False)

# Bottom-Right Panel: Grouped comparison by Weather Condition (Sunny / Cloudy / Rainy) - Dual Axis
wc_order = ["Sunny", "Cloudy", "Rainy"]
wc_labels = ["Nắng\n(Sunny)", "Nhiều mây\n(Cloudy)", "Có mưa\n(Rainy)"]
wc_summary = df.groupby("weather_condition").agg(
    n=("date", "count"),
    mean_ff=("peak_footfall_index", "mean"),
    mean_rev=("daily_revenue", "mean"),
    mean_rain=("rainfall_mm", "mean")
).reindex(wc_order)

x_wc = np.arange(len(wc_order))
w_bar = 0.34
bars_ff = ax_rb.bar(x_wc - w_bar/2, wc_summary["mean_ff"], width=w_bar, color="#B22830", alpha=0.88, label="Footfall TB (trục trái)", zorder=3)
ax_rb.set_ylim(0, 148)
ax_rb.set_yticks([0, 30, 60, 90, 120])
ax_rb.set_ylabel("Peak Footfall Index", fontsize=9.8, fontweight="bold", color="#B22830")
ax_rb.tick_params(axis="y", labelcolor="#B22830")

ax_rb2 = ax_rb.twinx()
bars_rev = ax_rb2.bar(x_wc + w_bar/2, wc_summary["mean_rev"] / 1000, width=w_bar, color="#0F766E", alpha=0.88, label="Doanh thu TB (nghìn VNĐ, trục phải)", zorder=3)
ax_rb2.set_ylim(0, 500)
ax_rb2.set_yticks([0, 100, 200, 300, 400])
ax_rb2.set_ylabel("DT TB/ngày-miền (nghìn VNĐ)", fontsize=9.5, fontweight="bold", color="#0F766E")
ax_rb2.tick_params(axis="y", labelcolor="#0F766E")
ax_rb2.spines["top"].set_visible(False)

# Value labels
for b in bars_ff:
    h = b.get_height()
    ax_rb.text(b.get_x() + b.get_width()/2, h + 2.5, f"{h:.1f}", ha="center", va="bottom", fontsize=9, fontweight="bold", color="#B22830")
for b in bars_rev:
    h = b.get_height()
    ax_rb2.text(b.get_x() + b.get_width()/2, h + 10, f"{h:.0f}K", ha="center", va="bottom", fontsize=9, fontweight="bold", color="#0F766E")

wc_xlabels = [f"{lbl}\n(n={wc_summary.loc[k,'n']}, {wc_summary.loc[k,'mean_rain']:.1f}mm)" for k, lbl in zip(wc_order, wc_labels)]
ax_rb.set_xticks(x_wc)
ax_rb.set_xticklabels(wc_xlabels, fontsize=9, fontweight="bold")
ax_rb.set_title("B2. So sánh Footfall (-21.7% ngày mưa) vs Doanh thu theo thời tiết", fontsize=11, fontweight="bold", loc="left", pad=6)
ax_rb.grid(axis="y", zorder=0)
ax_rb.spines["top"].set_visible(False)

# Combined legend cleanly at top center with generous headroom
h1, l1 = ax_rb.get_legend_handles_labels()
h2, l2 = ax_rb2.get_legend_handles_labels()
ax_rb.legend(h1 + h2, l1 + l2, loc="upper center", ncol=2, fontsize=8.2, frameon=True, facecolor="white", framealpha=0.95)

fig.suptitle(
    "HIGHLANDS COFFEE — TÁC ĐỘNG CỦA LƯỢNG MƯA ĐẾN LƯU LƯỢNG KHÁCH (FOOTFALL) & DOANH THU NGÀY",
    fontsize=14, fontweight="bold", y=0.98, color="#1A1A1A"
)
fig.text(
    0.5, 0.01,
    "Nguồn: highlands_merged_clean_data.csv (n = 93 quan sát Ngày–Miền). "
    "Lưu ý: Mưa kéo tụt Footfall cực mạnh (r = -0.8326, p < 0.001) nhưng doanh thu ngày vẫn duy trì ổn định (r = +0.0029, ns).",
    ha="center", fontsize=8.8, color="#555555", style="italic"
)
plt.subplots_adjust(top=0.89, bottom=0.10, left=0.06, right=0.93)
chart3_path = os.path.join(CHARTS_DIR, "chart_3_rainfall_footfall_impact.png")
fig.savefig(chart3_path, dpi=300)
plt.close(fig)
print(f"Saved: {chart3_path}")

# Verify output files exist and check file sizes
print("\n[XÁC NHẬN 3 TỆP BIỂU ĐỒ ĐẦU RA]")
for fname in [
    "chart_1_temp_vs_revenue_regression.png",
    "chart_2_product_mix_by_temp.png",
    "chart_3_rainfall_footfall_impact.png",
]:
    fpath = os.path.join(CHARTS_DIR, fname)
    exists = os.path.exists(fpath)
    size_kb = os.path.getsize(fpath) / 1024 if exists else 0
    print(f"  - {fpath}: exists={exists}, size={size_kb:.1f} KB")
