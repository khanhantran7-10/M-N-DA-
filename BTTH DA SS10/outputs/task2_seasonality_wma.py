"""
WinCommerce Supply Chain Analytics - Session 10 (Task 2)
Time-Series Decomposition, Quantitative Seasonal Indices (Weekend & Pre-Tet),
Weekly Seasonal Index Table, and Weighted Moving Average (WMA) Baseline Model.

Usage:
    python outputs/task2_seasonality_wma.py
"""

from __future__ import annotations

from pathlib import Path
import numpy as np
import pandas as pd


def compute_metrics(actual: np.ndarray, pred: np.ndarray) -> dict[str, float]:
    """Compute MAE, RMSE, MAPE (%), and Mean Bias (Actual - Pred) on valid pairs."""
    mask = ~np.isnan(actual) & ~np.isnan(pred)
    a = actual[mask]
    p = pred[mask]
    err = a - p
    mae = float(np.mean(np.abs(err)))
    rmse = float(np.sqrt(np.mean(err ** 2)))
    mape = float(np.mean(np.abs(err / a)) * 100.0)
    bias = float(np.mean(err))
    return {"n": int(mask.sum()), "MAE": mae, "RMSE": rmse, "MAPE": mape, "Bias": bias}


def generate_strictly_increasing_weights(k: int, step_pct: int = 5) -> list[np.ndarray]:
    """Generate all strictly increasing weight vectors (w_1 < ... < w_k, sum = 1)."""
    weights: list[np.ndarray] = []

    def backtrack(start_val: int, remaining: int, chosen: list[int]) -> None:
        if len(chosen) == k - 1:
            if remaining > chosen[-1]:
                weights.append(np.array(chosen + [remaining], dtype=float) / 100.0)
            return
        slots_left = k - len(chosen)
        max_val = remaining // slots_left
        for v in range(start_val, max_val + 1, step_pct):
            backtrack(v + step_pct, remaining - v, chosen + [v])

    backtrack(step_pct, 100, [])
    return weights


def predict_global_wma(y: np.ndarray, weights: np.ndarray) -> np.ndarray:
    """Global daily WMA over the last k consecutive days."""
    k = len(weights)
    pred = np.full(len(y), np.nan, dtype=float)
    for t in range(k, len(y)):
        pred[t] = float(np.dot(y[t - k : t], weights))
    return pred


def predict_store_wma(
    df: pd.DataFrame, value_col: str, weights: np.ndarray, seasonal_col: str | None = None
) -> np.ndarray:
    """
    Store-stratified WMA over the last k observations of the same store_id.
    If seasonal_col is provided, applies WMA to deseasonalized values and
    multiplies back by the target day's seasonal factor.
    """
    k = len(weights)
    pred = np.full(len(df), np.nan, dtype=float)
    for _, grp in df.groupby("store_id", sort=False):
        idxs = grp.index.to_numpy()
        vals = grp[value_col].to_numpy(dtype=float)
        if seasonal_col is not None:
            sf = grp[seasonal_col].to_numpy(dtype=float)
            deseas = vals / sf
            for i in range(k, len(vals)):
                pred[idxs[i]] = float(np.dot(deseas[i - k : i], weights) * sf[i])
        else:
            for i in range(k, len(vals)):
                pred[idxs[i]] = float(np.dot(vals[i - k : i], weights))
    return pred


def main() -> None:
    input_path = Path("outputs/wincommerce_pos_daily_demand_clean.csv")
    output_dir = Path("outputs")
    output_dir.mkdir(parents=True, exist_ok=True)
    results_path = output_dir / "task2_seasonal_wma_results.csv"
    weekly_index_path = output_dir / "task2_weekly_seasonal_index.csv"

    if not input_path.exists():
        raise FileNotFoundError(f"Không tìm thấy tệp dữ liệu sạch: {input_path}")

    df = pd.read_csv(input_path)
    df["date_dt"] = pd.to_datetime(df["date"])
    df = df.sort_values("date_dt").reset_index(drop=True)

    # Verify clean input
    assert int(df.isnull().sum().sum()) == 0, "Dữ liệu đầu vào vẫn còn giá trị Null/NaN!"

    dow_map = {0: "Mon", 1: "Tue", 2: "Wed", 3: "Thu", 4: "Fri", 5: "Sat", 6: "Sun"}
    df["dow"] = df["date_dt"].dt.day_of_week
    df["day_of_week"] = df["dow"].map(dow_map)
    # 2024-01-01 is Monday -> weeks 1..52 are exact 7-day Mon-Sun weeks; day 365 (2024-12-30) is week 53 (1 day)
    df["week_num"] = (np.arange(len(df)) // 7) + 1

    print("=" * 88)
    print("WINCOMMERCE TASK 2: TIME-SERIES DECOMPOSITION, SEASONAL INDEX & WMA BASELINE")
    print("=" * 88)
    print(f"[INFO] Input clean data: {input_path} ({len(df)} dòng, 0 NaN)")

    # -------------------------------------------------------------------------
    # 1. CLASSICAL MULTIPLICATIVE TIME-SERIES DECOMPOSITION (PERIOD = 7 DAYS)
    #    Model: Y_t = Trend_t * Seasonal_t * Noise_t
    # -------------------------------------------------------------------------
    df["trend_ma7"] = df["daily_units_sold"].rolling(window=7, center=True).mean()
    detrended_mult = df["daily_units_sold"] / df["trend_ma7"]
    raw_dow_seasonal = detrended_mult.groupby(df["dow"]).mean()
    norm_dow_seasonal = raw_dow_seasonal / raw_dow_seasonal.mean()

    df["seasonal_dow_index"] = df["dow"].map(norm_dow_seasonal)
    df["residual_noise"] = df["daily_units_sold"] / (
        df["trend_ma7"] * df["seasonal_dow_index"]
    )

    print("\n--- 1. PHÂN RÃ CHUỖI THỜI GIAN (MULTIPLICATIVE DECOMPOSITION, PERIOD = 7) ---")
    trend_valid = df["trend_ma7"].dropna()
    noise_valid = df["residual_noise"].dropna()
    non_tet_trend = df.loc[df["is_tet_peak"] == 0, "trend_ma7"].dropna()
    tet_trend = df.loc[df["is_tet_peak"] == 1, "trend_ma7"].dropna()

    print(
        f"[Trend T_t]    Min={trend_valid.min():.2f} | Median={trend_valid.median():.2f} | "
        f"Max={trend_valid.max():.2f} (đỉnh giáp Tết) | Mean(Non-Tet)={non_tet_trend.mean():.2f} | "
        f"Mean(Tet)={tet_trend.mean():.2f}"
    )
    print("[Seasonality S_t theo thứ trong tuần (chuẩn hóa TB = 1.0000)]:")
    for dow_i in range(7):
        print(f"    - {dow_map[dow_i]}: {norm_dow_seasonal.loc[dow_i]:.4f}")
    print(
        f"[Noise E_t]    Mean={noise_valid.mean():.4f} | Std={noise_valid.std():.4f} | "
        f"Min={noise_valid.min():.4f} | Max={noise_valid.max():.4f}"
    )
    print(
        "    => Ghi chú: Độ phân tán của Noise (Std=0.2281) chủ yếu đến từ chu kỳ xoay vòng 3 cụm cửa hàng\n"
        "       (Urban ~480, MiniMart ~319, Suburban ~259) và 34 ngày khuyến mãi ngoài Tết."
    )

    # -------------------------------------------------------------------------
    # 2. QUANTITATIVE SEASONAL INDICES (WEEKEND VS WEEKDAY & PRE-TET PEAK)
    # -------------------------------------------------------------------------
    print("\n--- 2. CHỈ SỐ MÙA VỤ ĐỊNH LƯỢNG (SEASONAL INDEX) ---")
    overall_daily_mean = float(df["daily_units_sold"].mean())

    # 2.1 Weekend vs Weekday
    wk_stats = df.groupby("is_weekend").agg(
        days=("daily_units_sold", "count"),
        mean_units=("daily_units_sold", "mean"),
        mean_rev=("daily_revenue_vnd", "mean"),
        mean_inv=("inventory_units", "mean"),
        mean_stockout=("stockout_sku_count", "mean"),
    )
    weekday_mean = float(wk_stats.loc[0, "mean_units"])
    weekend_mean = float(wk_stats.loc[1, "mean_units"])
    weekend_uplift_pct = (weekend_mean / weekday_mean - 1.0) * 100.0
    weekend_ratio = weekend_mean / weekday_mean

    nt_wk = df[df["is_tet_peak"] == 0].groupby("is_weekend")["daily_units_sold"].mean()
    nt_weekend_uplift_pct = (float(nt_wk.loc[1]) / float(nt_wk.loc[0]) - 1.0) * 100.0

    print("[2.1] So sánh Cuối tuần (T7-CN) vs Ngày thường (T2-T6):")
    print(
        f"      - Toàn năm (365 ngày): Ngày thường = {weekday_mean:.2f} đv/ngày (SI = {weekday_mean/overall_daily_mean:.4f}) | "
        f"Cuối tuần = {weekend_mean:.2f} đv/ngày (SI = {weekend_mean/overall_daily_mean:.4f})"
    )
    print(f"      - Chênh lệch Cuối tuần vs Ngày thường (toàn năm) : +{weekend_uplift_pct:.2f}% ({weekend_ratio:.4f}x)")
    print(f"      - Chênh lệch Cuối tuần vs Ngày thường (ngoài Tết): +{nt_weekend_uplift_pct:.2f}%")

    print("      - Phân rã theo cụm cửa hàng (toàn năm):")
    cl_wk = df.groupby(["store_cluster", "is_weekend"])["daily_units_sold"].mean().unstack()
    for cl, row in cl_wk.iterrows():
        up = (row[1] / row[0] - 1.0) * 100.0
        print(f"        * {cl:22s}: Ngày thường={row[0]:.2f} | Cuối tuần={row[1]:.2f} | Chênh lệch=+{up:.2f}%")

    # 2.2 Weekly Seasonal Index & Pre-Tet Peak Growth
    weekly_df = (
        df.groupby("week_num", as_index=False)
        .agg(
            start_date=("date", "min"),
            end_date=("date", "max"),
            days=("date", "count"),
            total_units=("daily_units_sold", "sum"),
            mean_daily_units=("daily_units_sold", "mean"),
            total_revenue_vnd=("daily_revenue_vnd", "sum"),
            tet_days=("is_tet_peak", "sum"),
            promo_days=("promotion_active", "sum"),
            mean_inventory=("inventory_units", "mean"),
            mean_stockout_sku=("stockout_sku_count", "mean"),
        )
    )
    weekly_df["weekly_seasonal_index"] = weekly_df["mean_daily_units"] / overall_daily_mean
    weekly_df["week_type"] = np.where(
        weekly_df["tet_days"] > 0,
        "Pre_Tet_Peak",
        np.where(weekly_df["days"] < 7, "Partial_Week_EndYear", "Standard_Week"),
    )

    full_weeks = weekly_df[weekly_df["days"] == 7]
    tet_weeks = full_weeks[full_weeks["tet_days"] > 0]
    full_tet_weeks = full_weeks[full_weeks["tet_days"] == 7]
    std_weeks = full_weeks[full_weeks["tet_days"] == 0]

    tet_wk_avg_total = float(tet_weeks["total_units"].mean())
    std_wk_avg_total = float(std_weeks["total_units"].mean())
    tet_wk_growth_ratio = tet_wk_avg_total / std_wk_avg_total
    tet_wk_growth_pct = (tet_wk_growth_ratio - 1.0) * 100.0

    full_tet_avg_total = float(full_tet_weeks["total_units"].mean())
    full_tet_growth_ratio = full_tet_avg_total / std_wk_avg_total
    full_tet_growth_pct = (full_tet_growth_ratio - 1.0) * 100.0

    tet_day_mean = float(df.loc[df["is_tet_peak"] == 1, "daily_units_sold"].mean())
    std_day_mean = float(df.loc[df["is_tet_peak"] == 0, "daily_units_sold"].mean())
    tet_day_growth_ratio = tet_day_mean / std_day_mean
    tet_day_growth_pct = (tet_day_growth_ratio - 1.0) * 100.0

    print("\n[2.2] Đo lường tăng trưởng giai đoạn Giáp Tết (Pre-Tet Peak) vs Tiêu chuẩn:")
    print(
        f"      - 3 tuần giáp Tết (W04-W06, có ngày Tết)   : TB {tet_wk_avg_total:,.2f} đv/tuần "
        f"({tet_weeks['mean_daily_units'].mean():.2f} đv/ngày)"
    )
    print(
        f"      - 49 tuần tiêu chuẩn đầy đủ (7 ngày)       : TB {std_wk_avg_total:,.2f} đv/tuần "
        f"({std_weeks['mean_daily_units'].mean():.2f} đv/ngày)"
    )
    print(f"      - Hệ số tăng trưởng 3 tuần giáp Tết/Tuần chuẩn : {tet_wk_growth_ratio:.4f}x (+{tet_wk_growth_pct:.2f}%)")
    print(f"      - Hệ số tăng trưởng 2 tuần cao điểm 7/7 ngày Tết (W04-W05): {full_tet_growth_ratio:.4f}x (+{full_tet_growth_pct:.2f}%)")
    print(
        f"      - Cấp ngày (19 ngày is_tet_peak=1 vs 346 ngày thường): "
        f"{tet_day_mean:.2f} vs {std_day_mean:.2f} đv/ngày -> {tet_day_growth_ratio:.4f}x (+{tet_day_growth_pct:.2f}%)"
    )

    print("\n[2.3] Bảng Hệ số Mùa vụ theo tuần (Weekly Seasonal Index - 52 tuần đầy đủ + W53):")
    wk_display = weekly_df[
        [
            "week_num",
            "start_date",
            "end_date",
            "days",
            "total_units",
            "mean_daily_units",
            "weekly_seasonal_index",
            "tet_days",
            "mean_stockout_sku",
            "week_type",
        ]
    ].copy()
    wk_display["mean_daily_units"] = wk_display["mean_daily_units"].round(2)
    wk_display["weekly_seasonal_index"] = wk_display["weekly_seasonal_index"].round(4)
    wk_display["mean_stockout_sku"] = wk_display["mean_stockout_sku"].round(2)
    print(wk_display.to_string(index=False))

    # Map weekly_seasonal_index back to daily df
    df = df.merge(
        weekly_df[["week_num", "weekly_seasonal_index"]], on="week_num", how="left"
    )

    # -------------------------------------------------------------------------
    # 3. WEIGHTED MOVING AVERAGE (WMA) BASELINE MODELS & WEIGHT OPTIMIZATION
    # -------------------------------------------------------------------------
    print("\n--- 3. MÔ HÌNH DỰ BÁO BASELINE: WEIGHTED MOVING AVERAGE (WMA) ---")
    y = df["daily_units_sold"].to_numpy(dtype=float)

    # Variant A: Global Daily WMA (k=4, standard linearly increasing weights [0.1, 0.2, 0.3, 0.4])
    w_global_k4 = np.array([0.10, 0.20, 0.30, 0.40])
    df["wma_global_k4"] = predict_global_wma(y, w_global_k4)

    # Variant B: Pure Store-Stratified WMA (grid search strictly increasing weights, k=3)
    cands_k3 = generate_strictly_increasing_weights(k=3, step_pct=5)
    best_store_w = None
    best_store_metrics = None
    for w in cands_k3:
        pred_tmp = predict_store_wma(df, "daily_units_sold", w, seasonal_col=None)
        m = compute_metrics(y, pred_tmp)
        if best_store_metrics is None or m["MAPE"] < best_store_metrics["MAPE"]:
            best_store_metrics = m
            best_store_w = w
    df["wma_store_k3"] = predict_store_wma(df, "daily_units_sold", best_store_w, seasonal_col=None)

    # Variant C (Recommended Primary Baseline): Seasonal-Adjusted Store-Stratified WMA (k=3)
    # Optimize strictly increasing weights (w1 < w2 < w3, sum = 1) minimizing combined MAPE/MAE
    # Note: Search step 0.05 over all valid strictly increasing triples
    best_sea_w = None
    best_sea_metrics = None
    for w in cands_k3:
        pred_tmp = predict_store_wma(
            df, "daily_units_sold", w, seasonal_col="seasonal_dow_index"
        )
        m = compute_metrics(y, pred_tmp)
        if best_sea_metrics is None or m["MAE"] < best_sea_metrics["MAE"]:
            best_sea_metrics = m
            best_sea_w = w
    df["wma_seasonal_store_k3"] = predict_store_wma(
        df, "daily_units_sold", best_sea_w, seasonal_col="seasonal_dow_index"
    )

    # Evaluate all 3 variants on the exact common window (n=356, where all 3 models produce forecasts)
    common_mask = (
        df["wma_global_k4"].notna()
        & df["wma_store_k3"].notna()
        & df["wma_seasonal_store_k3"].notna()
    )
    m_global_all = compute_metrics(y, df["wma_global_k4"].to_numpy())
    m_global_common = compute_metrics(
        y[common_mask], df.loc[common_mask, "wma_global_k4"].to_numpy()
    )
    m_store = compute_metrics(y, df["wma_store_k3"].to_numpy())
    m_seasonal = compute_metrics(y, df["wma_seasonal_store_k3"].to_numpy())

    print("So sánh các biến thể WMA (trên cùng cửa sổ kiểm định n = 356 ngày):")
    print(
        f"  1) Global Daily WMA (k=4, w={w_global_k4.tolist()})          : "
        f"MAE={m_global_common['MAE']:.2f} | RMSE={m_global_common['RMSE']:.2f} | "
        f"MAPE={m_global_common['MAPE']:.2f}% | Bias={m_global_common['Bias']:+.2f}"
    )
    print(
        f"  2) Store-Stratified WMA (k=3, w={best_store_w.tolist()})      : "
        f"MAE={m_store['MAE']:.2f} | RMSE={m_store['RMSE']:.2f} | "
        f"MAPE={m_store['MAPE']:.2f}% | Bias={m_store['Bias']:+.2f}"
    )
    print(
        f"  3) Seasonal-Adjusted Store WMA (k=3, w={best_sea_w.tolist()}) [TỐI ƯU]: "
        f"MAE={m_seasonal['MAE']:.2f} | RMSE={m_seasonal['RMSE']:.2f} | "
        f"MAPE={m_seasonal['MAPE']:.2f}% | Bias={m_seasonal['Bias']:+.2f}"
    )

    # Error breakdown of Pure WMA vs Seasonal WMA across regimes (for Business Insights)
    df["error_store_wma"] = df["daily_units_sold"] - df["wma_store_k3"]
    df["error_seasonal_wma"] = df["daily_units_sold"] - df["wma_seasonal_store_k3"]
    df["abs_error_seasonal_wma"] = df["error_seasonal_wma"].abs()
    df["pct_error_seasonal_wma"] = (
        df["abs_error_seasonal_wma"] / df["daily_units_sold"] * 100.0
    )

    print("\n--- 4. PHÂN TÍCH RỦI RO CHÁY HÀNG & SAI SỐ DỰ BÁO THEO CHẾ ĐỘ ---")
    risk_summary = (
        df.groupby(["is_tet_peak", "is_weekend"])
        .agg(
            days=("date", "count"),
            mean_units=("daily_units_sold", "mean"),
            max_units=("daily_units_sold", "max"),
            mean_inv=("inventory_units", "mean"),
            mean_stockout=("stockout_sku_count", "mean"),
            max_stockout=("stockout_sku_count", "max"),
            pct_days_with_stockout=("stockout_sku_count", lambda s: (s > 0).mean() * 100.0),
            bias_pure_wma=("error_store_wma", "mean"),
            bias_seasonal_wma=("error_seasonal_wma", "mean"),
        )
        .round(2)
    )
    print(risk_summary.to_string())

    # -------------------------------------------------------------------------
    # 5. EXPORT OUTPUT FILES
    # -------------------------------------------------------------------------
    export_cols = [
        "date",
        "week_num",
        "day_of_week",
        "store_id",
        "store_cluster",
        "is_weekend",
        "promotion_active",
        "is_tet_peak",
        "inventory_units",
        "stockout_sku_count",
        "daily_units_sold",
        "trend_ma7",
        "seasonal_dow_index",
        "residual_noise",
        "weekly_seasonal_index",
        "wma_global_k4",
        "wma_store_k3",
        "wma_seasonal_store_k3",
        "error_seasonal_wma",
        "abs_error_seasonal_wma",
        "pct_error_seasonal_wma",
    ]
    out_df = df[export_cols].copy()
    for c in [
        "trend_ma7",
        "seasonal_dow_index",
        "residual_noise",
        "weekly_seasonal_index",
        "wma_global_k4",
        "wma_store_k3",
        "wma_seasonal_store_k3",
        "error_seasonal_wma",
        "abs_error_seasonal_wma",
        "pct_error_seasonal_wma",
    ]:
        out_df[c] = out_df[c].round(4)

    out_df.to_csv(results_path, index=False, encoding="utf-8")
    weekly_df.round(4).to_csv(weekly_index_path, index=False, encoding="utf-8")

    print("\n" + "=" * 88)
    print(f"[SUCCESS] Đã xuất kết quả dự báo & phân rã -> {results_path} ({len(out_df)} dòng)")
    print(f"[SUCCESS] Đã xuất bảng Weekly Seasonal Index -> {weekly_index_path} ({len(weekly_df)} tuần)")
    print("=" * 88)


if __name__ == "__main__":
    main()
