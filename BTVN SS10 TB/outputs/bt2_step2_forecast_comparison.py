# -*- coding: utf-8 -*-
"""
BT2 - Step 2: 1-Step-Ahead Time Series Forecasting & Model Benchmark
Role: Forecasting Analyst - WinCommerce
Dataset: wincommerce_seasonal_sales_series.csv

Models (strictly 1-step-ahead, zero future leakage):
  1. Naive Baseline : F(t) = Y(t-1)
  2. WMA(3)         : F(t) = 0.5*Y(t-1) + 0.3*Y(t-2) + 0.2*Y(t-3)
  3. SES(alpha=0.3) : F(1) = Y(1); F(t) = 0.3*Y(t-1) + 0.7*F(t-1)
  4. SES(alpha=0.6) : F(1) = Y(1); F(t) = 0.6*Y(t-1) + 0.4*F(t-1)

Evaluation Window: week_seq >= 4 to 52 (49 weeks).
"""

import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import numpy as np
import pandas as pd

# Ensure UTF-8 console output on Windows
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "wincommerce_seasonal_sales_series.csv"
OUT_DIR = BASE_DIR / "outputs"

BENCHMARK_OUT = OUT_DIR / "bt2_model_benchmark.csv"
WEEKLY_FORECAST_OUT = OUT_DIR / "bt2_weekly_forecasts.csv"
CATEGORY_BENCHMARK_OUT = OUT_DIR / "bt2_category_benchmark.csv"
CHART_OUT = OUT_DIR / "bt2_forecast_comparison.png"

CONTROL_TOTAL_VOLUME = 1_524_294
EVAL_START_WEEK = 4
EVAL_END_WEEK = 52
EXPECTED_EVAL_WEEKS = 49


def run_four_models(y: np.ndarray) -> dict[str, np.ndarray]:
    """
    Compute strict 1-step-ahead forecasts F(t) using only Y(1..t-1).
    Array index i corresponds to week_seq = i + 1 (0-indexed).
    """
    n = len(y)
    y_float = y.astype(float)

    # 1. Naive Baseline: F(t) = Y(t-1) for t >= 2
    f_naive = np.full(n, np.nan, dtype=float)
    f_naive[1:] = y_float[:-1]

    # 2. WMA(3): F(t) = 0.5*Y(t-1) + 0.3*Y(t-2) + 0.2*Y(t-3) for t >= 4
    f_wma3 = np.full(n, np.nan, dtype=float)
    for i in range(3, n):
        f_wma3[i] = 0.5 * y_float[i - 1] + 0.3 * y_float[i - 2] + 0.2 * y_float[i - 3]

    # 3. SES(alpha=0.3): F(1) = Y(1); F(t) = 0.3*Y(t-1) + 0.7*F(t-1)
    f_ses03 = np.full(n, np.nan, dtype=float)
    f_ses03[0] = y_float[0]
    for i in range(1, n):
        f_ses03[i] = 0.3 * y_float[i - 1] + 0.7 * f_ses03[i - 1]

    # 4. SES(alpha=0.6): F(1) = Y(1); F(t) = 0.6*Y(t-1) + 0.4*F(t-1)
    f_ses06 = np.full(n, np.nan, dtype=float)
    f_ses06[0] = y_float[0]
    for i in range(1, n):
        f_ses06[i] = 0.6 * y_float[i - 1] + 0.4 * f_ses06[i - 1]

    return {
        "Naive": f_naive,
        "WMA(3)": f_wma3,
        "SES(0.3)": f_ses03,
        "SES(0.6)": f_ses06,
    }


def compute_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> dict[str, float]:
    """Compute MAE, RMSE, MAPE (%) on aligned non-null evaluation array."""
    err = y_true - y_pred
    abs_err = np.abs(err)
    mae = float(np.mean(abs_err))
    rmse = float(np.sqrt(np.mean(err ** 2)))
    mape = float(np.mean(abs_err / y_true) * 100.0)
    bias = float(np.mean(err))
    return {"MAE": mae, "RMSE": rmse, "MAPE_pct": mape, "Bias": bias}


def evaluate_series(
    week_seqs: np.ndarray,
    y_actual: np.ndarray,
    series_label: str = "Total Chain",
) -> tuple[pd.DataFrame, dict[str, np.ndarray]]:
    """Run all 4 models and build benchmark table on week_seq >= 4..52."""
    forecasts = run_four_models(y_actual)
    eval_mask = (week_seqs >= EVAL_START_WEEK) & (week_seqs <= EVAL_END_WEEK)
    n_eval = int(eval_mask.sum())
    if n_eval != EXPECTED_EVAL_WEEKS:
        raise ValueError(f"[{series_label}] Expected {EXPECTED_EVAL_WEEKS} eval weeks, got {n_eval}")

    y_eval = y_actual[eval_mask].astype(float)

    raw_metrics = {}
    for model_name, f_arr in forecasts.items():
        f_eval = f_arr[eval_mask]
        if np.isnan(f_eval).any():
            raise ValueError(f"[{series_label}] NaN found in eval window for {model_name}")
        raw_metrics[model_name] = compute_metrics(y_eval, f_eval)

    naive_m = raw_metrics["Naive"]

    rows = []
    for model_name in ["Naive", "WMA(3)", "SES(0.3)", "SES(0.6)"]:
        m = raw_metrics[model_name]
        mae_imp = ((naive_m["MAE"] - m["MAE"]) / naive_m["MAE"]) * 100.0
        rmse_imp = ((naive_m["RMSE"] - m["RMSE"]) / naive_m["RMSE"]) * 100.0
        mape_imp = ((naive_m["MAPE_pct"] - m["MAPE_pct"]) / naive_m["MAPE_pct"]) * 100.0

        if model_name == "Naive":
            beat_mae = False
            beat_rmse = False
            beat_mape = False
            beat_flag = "BASELINE"
        else:
            beat_mae = m["MAE"] < naive_m["MAE"]
            beat_rmse = m["RMSE"] < naive_m["RMSE"]
            beat_mape = m["MAPE_pct"] < naive_m["MAPE_pct"]
            beats_cnt = sum([beat_mae, beat_rmse, beat_mape])
            if beats_cnt == 3:
                beat_flag = "PASS - BEAT NAIVE (All 3)"
            elif beats_cnt > 0:
                beat_flag = f"PARTIAL ({beats_cnt}/3)"
            else:
                beat_flag = "FAIL - BELOW NAIVE"

        rows.append(
            {
                "model": model_name,
                "eval_weeks": n_eval,
                "eval_window": f"W{EVAL_START_WEEK:02d}-W{EVAL_END_WEEK:02d}",
                "MAE": round(m["MAE"], 2),
                "RMSE": round(m["RMSE"], 2),
                "MAPE_pct": round(m["MAPE_pct"], 4),
                "Bias": round(m["Bias"], 2),
                "MAE_improv_vs_Naive_pct": round(mae_imp, 2),
                "RMSE_improv_vs_Naive_pct": round(rmse_imp, 2),
                "MAPE_improv_vs_Naive_pct": round(mape_imp, 2),
                "beat_naive_MAE": beat_mae,
                "beat_naive_RMSE": beat_rmse,
                "beat_naive_MAPE": beat_mape,
                "beat_naive_status": beat_flag,
            }
        )

    bench_df = pd.DataFrame(rows)
    bench_df["rank_by_MAE"] = bench_df["MAE"].rank(method="min").astype(int)
    bench_df["rank_by_MAPE"] = bench_df["MAPE_pct"].rank(method="min").astype(int)
    return bench_df, forecasts


def plot_comparison(
    weekly_df: pd.DataFrame,
    bench_df: pd.DataFrame,
    out_path: Path,
) -> None:
    """Create high-contrast white-background comparison chart (time series + MAE/MAPE bars)."""
    plt.rcParams.update(
        {
            "figure.facecolor": "white",
            "axes.facecolor": "white",
            "savefig.facecolor": "white",
            "axes.edgecolor": "#333333",
            "axes.linewidth": 0.9,
            "font.family": "DejaVu Sans",
            "font.size": 10,
        }
    )

    fig = plt.figure(figsize=(16, 10.5), dpi=200)
    gs = fig.add_gridspec(2, 2, height_ratios=[1.35, 1.0], hspace=0.34, wspace=0.22)

    ax_ts = fig.add_subplot(gs[0, :])
    ax_mae = fig.add_subplot(gs[1, 0])
    ax_mape = fig.add_subplot(gs[1, 1])

    # High-contrast colorblind-safe palette
    colors = {
        "Actual": "#111827",      # Near-black
        "Naive": "#2563EB",       # Royal Blue
        "WMA(3)": "#DC2626",      # Crimson Red
        "SES(0.3)": "#D97706",    # Amber/Orange
        "SES(0.6)": "#059669",    # Emerald Green
    }

    weeks = weekly_df["week_seq"].values
    actual = weekly_df["weekly_total_volume"].values

    # Shade warmup weeks (W1-W3) and seasonal peak (W15-W18)
    ax_ts.axvspan(1, 3.5, color="#F3F4F6", alpha=0.95, zorder=0, label="Warm-up (W1-W3, excluded from eval)")
    ax_ts.axvline(3.5, color="#6B7280", linestyle=":", linewidth=1.2, zorder=1)

    # Highlight holiday weeks with subtle vertical bands
    hol_weeks = weekly_df.loc[weekly_df["is_holiday_week"] == 1, "week_seq"].values
    for idx, hw in enumerate(hol_weeks):
        ax_ts.axvspan(
            hw - 0.4,
            hw + 0.4,
            color="#FEF3C7",
            alpha=0.55,
            zorder=0,
            label="Holiday / Tet week (is_holiday_week=1)" if idx == 0 else None,
        )

    # Plot Actual & 4 forecast curves
    ax_ts.plot(
        weeks,
        actual,
        color=colors["Actual"],
        linewidth=2.6,
        marker="o",
        markersize=4.2,
        label="Actual Weekly Volume",
        zorder=6,
    )
    ax_ts.plot(
        weeks,
        weekly_df["forecast_Naive"].values,
        color=colors["Naive"],
        linewidth=1.8,
        linestyle="--",
        label="Naive: F(t) = Y(t-1)",
        zorder=5,
    )
    ax_ts.plot(
        weeks,
        weekly_df["forecast_SES_06"].values,
        color=colors["SES(0.6)"],
        linewidth=1.9,
        linestyle="-.",
        label="SES (alpha = 0.6)",
        zorder=4,
    )
    ax_ts.plot(
        weeks,
        weekly_df["forecast_WMA3"].values,
        color=colors["WMA(3)"],
        linewidth=1.8,
        linestyle="-",
        alpha=0.88,
        label="WMA(3): [0.5, 0.3, 0.2]",
        zorder=3,
    )
    ax_ts.plot(
        weeks,
        weekly_df["forecast_SES_03"].values,
        color=colors["SES(0.3)"],
        linewidth=1.8,
        linestyle=":",
        label="SES (alpha = 0.3)",
        zorder=3,
    )

    # Annotate peak week & post-Tet drop
    peak_idx = int(np.argmax(actual))
    peak_w = int(weeks[peak_idx])
    peak_v = int(actual[peak_idx])
    ax_ts.annotate(
        f"Peak W{peak_w:02d} (Tet)\n{peak_v:,} units",
        xy=(peak_w, peak_v),
        xytext=(peak_w + 3.0, peak_v + 1600),
        fontsize=9,
        fontweight="bold",
        color="#111827",
        bbox=dict(boxstyle="round,pad=0.3", facecolor="white", edgecolor="#111827", lw=0.9),
        arrowprops=dict(arrowstyle="->", color="#111827", lw=1.1),
        zorder=7,
    )

    ax_ts.set_title(
        "WinCommerce Weekly Total Sales Volume: Actual vs. 4 1-Step-Ahead Forecast Models (W01–W52)",
        fontsize=13,
        fontweight="bold",
        pad=12,
        color="#111827",
    )
    ax_ts.set_xlabel("Week Sequence (week_seq: 1 to 52 | Fair Evaluation Window: W04–W52, N = 49 weeks)", fontsize=10, fontweight="bold")
    ax_ts.set_ylabel("Weekly Total Volume (Units)", fontsize=10, fontweight="bold")
    ax_ts.set_xlim(0.5, 52.8)
    ax_ts.set_ylim(21000, peak_v + 4800)
    ax_ts.set_xticks(range(1, 53, 3))
    ax_ts.set_xticklabels([f"W{w:02d}" for w in range(1, 53, 3)], fontsize=9)
    ax_ts.yaxis.set_major_formatter(mtick.StrMethodFormatter("{x:,.0f}"))
    ax_ts.grid(True, linestyle="--", linewidth=0.5, color="#D1D5DB", alpha=0.8)
    ax_ts.spines["top"].set_visible(False)
    ax_ts.spines["right"].set_visible(False)
    ax_ts.legend(loc="upper right", ncol=2, frameon=True, facecolor="white", edgecolor="#D1D5DB", fontsize=8.8)

    # Bottom Panel 1: MAE & RMSE Comparison
    models = bench_df["model"].tolist()
    bar_colors = [colors[m] for m in models]
    x = np.arange(len(models))
    mae_vals = bench_df["MAE"].values
    mae_imps = bench_df["MAE_improv_vs_Naive_pct"].values
    rmse_vals = bench_df["RMSE"].values

    bars_mae = ax_mae.bar(x, mae_vals, width=0.55, color=bar_colors, edgecolor="#111827", linewidth=0.9, zorder=3)
    ax_mae.axhline(mae_vals[0], color=colors["Naive"], linestyle="--", linewidth=1.2, alpha=0.75, zorder=2, label=f"Naive MAE = {mae_vals[0]:,.2f}")

    for i, (bar, val, imp, rmse) in enumerate(zip(bars_mae, mae_vals, mae_imps, rmse_vals)):
        if i == 0:
            lbl = f"{val:,.1f}\n(Baseline)\nRMSE: {rmse:,.1f}"
        else:
            sign = "+" if imp > 0 else ""
            tag = "Beat Naive" if imp > 0 else "vs Naive"
            lbl = f"{val:,.1f}\n({sign}{imp:.1f}% {tag})\nRMSE: {rmse:,.1f}"
        ax_mae.text(
            bar.get_x() + bar.get_width() / 2,
            val + max(mae_vals) * 0.025,
            lbl,
            ha="center",
            va="bottom",
            fontsize=8.6,
            fontweight="bold" if i == 0 or imp > 0 else "normal",
            color="#111827",
        )

    ax_mae.set_title("Model Error Comparison: MAE (Units) — W04–W52 (Lower is Better)", fontsize=11.5, fontweight="bold", pad=10, color="#111827")
    ax_mae.set_xticks(x)
    ax_mae.set_xticklabels(models, fontsize=10, fontweight="bold")
    ax_mae.set_ylabel("MAE (Units / Week)", fontsize=10, fontweight="bold")
    ax_mae.set_ylim(0, max(mae_vals) * 1.32)
    ax_mae.yaxis.set_major_formatter(mtick.StrMethodFormatter("{x:,.0f}"))
    ax_mae.grid(True, axis="y", linestyle="--", linewidth=0.5, color="#D1D5DB", alpha=0.8, zorder=0)
    ax_mae.spines["top"].set_visible(False)
    ax_mae.spines["right"].set_visible(False)
    ax_mae.legend(loc="upper left", frameon=True, facecolor="white", edgecolor="#D1D5DB", fontsize=8.8)

    # Bottom Panel 2: MAPE (%) Comparison
    mape_vals = bench_df["MAPE_pct"].values
    mape_imps = bench_df["MAPE_improv_vs_Naive_pct"].values
    statuses = bench_df["beat_naive_status"].tolist()

    bars_mape = ax_mape.bar(x, mape_vals, width=0.55, color=bar_colors, edgecolor="#111827", linewidth=0.9, zorder=3)
    ax_mape.axhline(mape_vals[0], color=colors["Naive"], linestyle="--", linewidth=1.2, alpha=0.75, zorder=2, label=f"Naive MAPE = {mape_vals[0]:.2f}%")

    for i, (bar, val, imp, st) in enumerate(zip(bars_mape, mape_vals, mape_imps, statuses)):
        if i == 0:
            lbl = f"{val:.2f}%\n(Baseline)"
        else:
            sign = "+" if imp > 0 else ""
            verdict = "BEAT NAIVE" if "PASS" in st else ("PARTIAL" if "PARTIAL" in st else "BELOW NAIVE")
            lbl = f"{val:.2f}%\n({sign}{imp:.1f}%)\n[{verdict}]"
        ax_mape.text(
            bar.get_x() + bar.get_width() / 2,
            val + max(mape_vals) * 0.025,
            lbl,
            ha="center",
            va="bottom",
            fontsize=8.6,
            fontweight="bold" if i == 0 or "PASS" in st else "normal",
            color="#065F46" if "PASS" in st else ("#991B1B" if "FAIL" in st else "#111827"),
        )

    ax_mape.set_title("Model Error Comparison: MAPE (%) — W04–W52 (Lower is Better)", fontsize=11.5, fontweight="bold", pad=10, color="#111827")
    ax_mape.set_xticks(x)
    ax_mape.set_xticklabels(models, fontsize=10, fontweight="bold")
    ax_mape.set_ylabel("MAPE (%)", fontsize=10, fontweight="bold")
    ax_mape.set_ylim(0, max(mape_vals) * 1.32)
    ax_mape.yaxis.set_major_formatter(mtick.PercentFormatter(decimals=1))
    ax_mape.grid(True, axis="y", linestyle="--", linewidth=0.5, color="#D1D5DB", alpha=0.8, zorder=0)
    ax_mape.spines["top"].set_visible(False)
    ax_mape.spines["right"].set_visible(False)
    ax_mape.legend(loc="upper left", frameon=True, facecolor="white", edgecolor="#D1D5DB", fontsize=8.8)

    fig.suptitle(
        "WinCommerce Seasonal Demand Forecasting — Baseline & Smoothing Models Benchmark (BT2 - Step 2)",
        fontsize=14.5,
        fontweight="bold",
        y=0.985,
        color="#111827",
    )

    fig.savefig(out_path, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(DATA_PATH, encoding="utf-8")

    print("=" * 95)
    print("WINCOMMERCE FORECASTING ANALYTICS - STEP 2: 1-STEP-AHEAD MODEL COMPARISON")
    print("=" * 95)

    # ------------------------------------------------------------------
    # 1. Aggregate total weekly time series (week_seq 1..52) & Reconcile
    # ------------------------------------------------------------------
    weekly_df = (
        df.groupby(["week_seq", "week_id", "start_date"], as_index=False)
        .agg(
            weekly_total_volume=("actual_sales_volume", "sum"),
            is_holiday_week=("is_holiday_week", "max"),
            seasonal_index=("seasonal_index", "first"),
            avg_price_index=("price_index", "mean"),
            avg_promo_discount_pct=("promotional_discount_pct", "mean"),
        )
        .sort_values("week_seq")
        .reset_index(drop=True)
    )

    total_vol = int(weekly_df["weekly_total_volume"].sum())
    vol_pass = total_vol == CONTROL_TOTAL_VOLUME

    print("\n[1] TỔNG HỢP CHUỖI THỜI GIAN TUẦN (week_seq 1 -> 52) & ĐỐI SOÁT:")
    print(f"  - Số tuần tổng hợp            : {len(weekly_df)} (min={weekly_df['week_seq'].min()}, max={weekly_df['week_seq'].max()})")
    print(f"  - SUM(weekly_total_volume)    : {total_vol:,} đơn vị (Chuẩn: {CONTROL_TOTAL_VOLUME:,}) -> {'PASS' if vol_pass else 'FAIL'}")
    print(
        f"  - Thống kê mô tả sản lượng/tuần: Mean={weekly_df['weekly_total_volume'].mean():,.2f}, "
        f"Std={weekly_df['weekly_total_volume'].std(ddof=1):,.2f}, "
        f"CV={(weekly_df['weekly_total_volume'].std(ddof=1)/weekly_df['weekly_total_volume'].mean())*100:.2f}%, "
        f"Min={weekly_df['weekly_total_volume'].min():,}, Max={weekly_df['weekly_total_volume'].max():,}"
    )
    if not vol_pass:
        raise AssertionError(f"Control total mismatch: got {total_vol}, expected {CONTROL_TOTAL_VOLUME}")

    # ------------------------------------------------------------------
    # 2 & 3. Run 4 Models & Evaluate on W04..W52 (49 weeks)
    # ------------------------------------------------------------------
    week_seqs = weekly_df["week_seq"].values
    y_total = weekly_df["weekly_total_volume"].values

    bench_df, total_forecasts = evaluate_series(week_seqs, y_total, series_label="Total Chain")

    # Populate detailed 52-week forecast dataframe
    weekly_df["in_eval_window"] = (weekly_df["week_seq"] >= EVAL_START_WEEK) & (weekly_df["week_seq"] <= EVAL_END_WEEK)
    weekly_df["forecast_Naive"] = np.round(total_forecasts["Naive"], 2)
    weekly_df["forecast_WMA3"] = np.round(total_forecasts["WMA(3)"], 2)
    weekly_df["forecast_SES_03"] = np.round(total_forecasts["SES(0.3)"], 2)
    weekly_df["forecast_SES_06"] = np.round(total_forecasts["SES(0.6)"], 2)

    for col_suffix, key in [
        ("Naive", "Naive"),
        ("WMA3", "WMA(3)"),
        ("SES_03", "SES(0.3)"),
        ("SES_06", "SES(0.6)"),
    ]:
        f_vals = total_forecasts[key]
        weekly_df[f"abs_err_{col_suffix}"] = np.round(np.abs(y_total - f_vals), 2)
        weekly_df[f"ape_pct_{col_suffix}"] = np.round(np.abs(y_total - f_vals) / y_total * 100.0, 4)

    print("\n" + "=" * 95)
    print("[2 & 3] BẢNG SO SÁNH HIỆU NĂNG TOÀN CHUỖI (CỬA SỔ KIỂM THỬ W04–W52 | 49 TUẦN)")
    print("=" * 95)
    print(bench_df.to_string(index=False))

    # Print largest error weeks to explain WHY models perform as they do
    eval_slice = weekly_df[weekly_df["in_eval_window"]].copy()
    print("\n  [*] Top 5 tuần có sai số tuyệt đối lớn nhất (Naive vs SES(0.6) vs WMA(3) vs SES(0.3)):")
    top_err_weeks = eval_slice.sort_values("abs_err_Naive", ascending=False).head(6)[
        [
            "week_seq",
            "week_id",
            "start_date",
            "is_holiday_week",
            "seasonal_index",
            "weekly_total_volume",
            "abs_err_Naive",
            "abs_err_WMA3",
            "abs_err_SES_03",
            "abs_err_SES_06",
        ]
    ]
    print(top_err_weeks.to_string(index=False))

    # Breakdown: Regime-change weeks vs Stable weeks
    eval_slice["seasonal_shift"] = weekly_df["seasonal_index"].diff().loc[eval_slice.index].fillna(0) != 0
    print("\n  [*] Phân tách MAE theo tuần chuyển pha mùa vụ (seasonal_index đổi so với tuần t-1) vs tuần ổn định:")
    for is_shift, grp in eval_slice.groupby("seasonal_shift"):
        label = "Tuần chuyển pha mùa vụ (regime shift)" if is_shift else "Tuần ổn định (cùng pha mùa vụ)"
        print(
            f"    - {label} (n={len(grp):2d} tuần): "
            f"Naive={grp['abs_err_Naive'].mean():,.1f} | "
            f"WMA(3)={grp['abs_err_WMA3'].mean():,.1f} | "
            f"SES(0.3)={grp['abs_err_SES_03'].mean():,.1f} | "
            f"SES(0.6)={grp['abs_err_SES_06'].mean():,.1f}"
        )

    # ------------------------------------------------------------------
    # 4. Category-Level Benchmark (4 categories x 52 weeks)
    # ------------------------------------------------------------------
    print("\n" + "=" * 95)
    print("[4] KIỂM TRA BỔ SUNG THEO TỪNG NGÀNH HÀNG (category_name | CỬA SỔ W04–W52)")
    print("=" * 95)

    cat_weekly = (
        df.groupby(["category_name", "week_seq"], as_index=False)
        .agg(weekly_category_volume=("actual_sales_volume", "sum"))
        .sort_values(["category_name", "week_seq"])
    )

    cat_sum_check = int(cat_weekly["weekly_category_volume"].sum())
    print(f"  - Kiểm tra đối soát tổng 4 ngành hàng x 52 tuần: {cat_sum_check:,} (Khớp 1,524,294: {'PASS' if cat_sum_check == CONTROL_TOTAL_VOLUME else 'FAIL'})")

    cat_bench_frames = []
    cat_summary_rows = []
    for cat_name, g in cat_weekly.groupby("category_name", sort=True):
        g = g.sort_values("week_seq")
        y_cat = g["weekly_category_volume"].values
        w_cat = g["week_seq"].values

        c_bench, _ = evaluate_series(w_cat, y_cat, series_label=cat_name)
        mean_v = float(np.mean(y_cat))
        std_v = float(np.std(y_cat, ddof=1))
        cv_pct = (std_v / mean_v) * 100.0
        peak_trough = float(np.max(y_cat) / np.min(y_cat))

        c_bench.insert(0, "category_name", cat_name)
        c_bench["cat_weekly_mean"] = round(mean_v, 2)
        c_bench["cat_weekly_std"] = round(std_v, 2)
        c_bench["cat_CV_pct"] = round(cv_pct, 2)
        c_bench["cat_peak_to_trough"] = round(peak_trough, 3)
        cat_bench_frames.append(c_bench)

        # Summary of best model & alpha sensitivity
        best_mae_row = c_bench.loc[c_bench["MAE"].idxmin()]
        ses03_mae = float(c_bench.loc[c_bench["model"] == "SES(0.3)", "MAE"].iloc[0])
        ses06_mae = float(c_bench.loc[c_bench["model"] == "SES(0.6)", "MAE"].iloc[0])
        ses03_mape = float(c_bench.loc[c_bench["model"] == "SES(0.3)", "MAPE_pct"].iloc[0])
        ses06_mape = float(c_bench.loc[c_bench["model"] == "SES(0.6)", "MAPE_pct"].iloc[0])
        alpha_gain_mae_pct = ((ses03_mae - ses06_mae) / ses03_mae) * 100.0
        alpha_gain_mape_pct = ((ses03_mape - ses06_mape) / ses03_mape) * 100.0

        cat_summary_rows.append(
            {
                "category_name": cat_name,
                "weekly_mean": round(mean_v, 1),
                "weekly_std": round(std_v, 1),
                "CV_pct": round(cv_pct, 2),
                "peak_to_trough": round(peak_trough, 3),
                "best_model_MAE": best_mae_row["model"],
                "best_MAE": best_mae_row["MAE"],
                "best_MAPE_pct": best_mae_row["MAPE_pct"],
                "SES06_vs_SES03_MAE_gain_pct": round(alpha_gain_mae_pct, 2),
                "SES06_vs_SES03_MAPE_gain_pct": round(alpha_gain_mape_pct, 2),
                "models_beating_Naive_MAE": ", ".join(c_bench.loc[c_bench["beat_naive_MAE"], "model"].tolist()) or "None",
            }
        )

    cat_bench_df = pd.concat(cat_bench_frames, ignore_index=True)
    cat_summary_df = pd.DataFrame(cat_summary_rows).sort_values("CV_pct", ascending=False)

    print("\n  [4.1] Bảng hiệu năng chi tiết 4 mô hình theo từng ngành hàng:")
    display_cols = [
        "category_name",
        "model",
        "MAE",
        "RMSE",
        "MAPE_pct",
        "MAE_improv_vs_Naive_pct",
        "RMSE_improv_vs_Naive_pct",
        "MAPE_improv_vs_Naive_pct",
        "beat_naive_status",
    ]
    print(cat_bench_df[display_cols].to_string(index=False))

    print("\n  [4.2] Tóm tắt mức độ biến động (CV%) & độ nhạy tham số alpha cao (SES 0.6 vs SES 0.3):")
    print(cat_summary_df.to_string(index=False))

    # ------------------------------------------------------------------
    # 5. Export Outputs (3 CSVs + 1 High-Contrast PNG)
    # ------------------------------------------------------------------
    bench_df.to_csv(BENCHMARK_OUT, index=False, encoding="utf-8")
    weekly_df.to_csv(WEEKLY_FORECAST_OUT, index=False, encoding="utf-8")
    cat_bench_df.to_csv(CATEGORY_BENCHMARK_OUT, index=False, encoding="utf-8")
    plot_comparison(weekly_df, bench_df, CHART_OUT)

    print("\n" + "=" * 95)
    print("[5] XUẤT SẢN PHẨM KỸ THUẬT THÀNH CÔNG:")
    print(f"  1. {BENCHMARK_OUT}")
    print(f"  2. {WEEKLY_FORECAST_OUT}")
    print(f"  3. {CATEGORY_BENCHMARK_OUT}")
    print(f"  4. {CHART_OUT}")
    print("=" * 95)


if __name__ == "__main__":
    main()
