"""
WinCommerce Digital Supply Chain Analytics - Milestone 1, Step 2:
Tiền xử lý chuỗi thời gian, Phân rã Xu hướng – Mùa vụ (Time-Series Decomposition),
Tính Chỉ số Mùa vụ định lượng và Trực quan hóa 3 biểu đồ chuyên sâu.

Script: outputs/m1_step2_preprocess_decompose.py
"""

from pathlib import Path
import sys
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import matplotlib.ticker as mticker

# Đảm bảo xuất UTF-8 trên Windows console
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

pd.set_option("display.max_columns", None)
pd.set_option("display.max_rows", 120)
pd.set_option("display.width", 180)
pd.set_option("display.float_format", lambda x: f"{x:,.4f}")

# Cấu hình thẩm mỹ biểu đồ nền trắng, tương phản cao, hỗ trợ tiếng Việt
plt.rcParams.update(
    {
        "font.family": "sans-serif",
        "font.sans-serif": ["Segoe UI", "DejaVu Sans", "Arial"],
        "axes.unicode_minus": False,
        "figure.facecolor": "#FFFFFF",
        "axes.facecolor": "#FFFFFF",
        "axes.edgecolor": "#CCCCCC",
        "axes.linewidth": 0.9,
        "grid.color": "#E6E9EE",
        "grid.linestyle": "--",
        "grid.linewidth": 0.7,
        "text.color": "#1E293B",
        "axes.labelcolor": "#1E293B",
        "xtick.color": "#334155",
        "ytick.color": "#334155",
    }
)

# Bảng màu WinCommerce Executive
COLOR_RED = "#C8102E"      # WinCommerce Red (điểm nhấn cao điểm / khuyến mãi / cảnh báo)
COLOR_NAVY = "#1B365D"     # Deep Navy (dữ liệu nền / ngày thường)
COLOR_TEAL = "#0F766E"     # Teal (xu hướng / tồn kho / cụm ổn định)
COLOR_AMBER = "#D97706"    # Amber (chỉ báo phụ / đứt hàng / ngưỡng)
COLOR_SLATE = "#64748B"    # Slate Gray (đường tham chiếu / nhiễu)
COLOR_LIGHT_RED = "#FEE2E2"
COLOR_LIGHT_BLUE = "#E0F2FE"


def resolve_base_dir() -> Path:
    script_dir = Path(__file__).resolve().parent
    for candidate in [script_dir.parent, Path.cwd(), script_dir]:
        if (candidate / "wincommerce_pos_daily_demand.csv").exists():
            return candidate
    raise FileNotFoundError("Không tìm thấy tệp wincommerce_pos_daily_demand.csv.")


def evaluate_imputation_methods(df_raw: pd.DataFrame) -> pd.DataFrame:
    """
    Kiểm định thực nghiệm (Backtest) các phương pháp nội suy trên tập ngày thường hợp lệ
    (is_weekend == 0, promotion_active == 0, is_tet_peak == 0) để chứng minh bằng số liệu
    tại sao cần nội suy theo cụm cửa hàng x thứ trong tuần thay vì nội suy tuyến tính toàn cục.
    """
    df = df_raw.copy()
    df["dow"] = df["date"].dt.day_of_week
    normal_idx = df[
        (df["is_weekend"] == 0)
        & (df["promotion_active"] == 0)
        & (df["is_tet_peak"] == 0)
        & df["daily_units_sold"].notna()
    ].index.tolist()

    # Loại trừ dòng đầu/cuối để nội suy 2 đầu công bằng
    eval_idx = [i for i in normal_idx if 3 <= i <= len(df) - 4]
    y_true = []
    preds = {
        "1_Global_Linear_Interp": [],
        "2_Within_Cluster_Linear_Interp": [],
        "3_Cluster_x_DOW_Normal_Mean": [],
        "4_Within_Cluster_Normal_Linear_Interp": [],
    }

    for idx in eval_idx:
        actual = float(df.loc[idx, "daily_units_sold"])
        cluster = df.loc[idx, "store_cluster"]
        dow = df.loc[idx, "dow"]
        y_true.append(actual)

        # Method 1: Naive Global Time-based Linear Interpolation (bỏ qua khác biệt cụm cửa hàng)
        s_global = df["daily_units_sold"].copy()
        s_global.loc[idx] = np.nan
        s_global.index = df["date"]
        p1 = float(s_global.interpolate(method="time").iloc[idx])
        preds["1_Global_Linear_Interp"].append(p1)

        # Method 2: Within-Cluster Time-based Linear Interpolation (dễ bị nhiễm cuối tuần/KM ở t±3)
        sub_c = df[df["store_cluster"] == cluster].copy()
        sub_c.loc[idx, "daily_units_sold"] = np.nan
        sub_c = sub_c.set_index("date")
        p2 = float(sub_c["daily_units_sold"].interpolate(method="time").loc[df.loc[idx, "date"]])
        preds["2_Within_Cluster_Linear_Interp"].append(p2)

        # Method 3: Trung bình cùng store_cluster x cùng thứ trong tuần (trên ngày thường không KM/Tết)
        pool = df[
            (df.index != idx)
            & (df["store_cluster"] == cluster)
            & (df["dow"] == dow)
            & (df["is_weekend"] == 0)
            & (df["promotion_active"] == 0)
            & (df["is_tet_peak"] == 0)
            & df["daily_units_sold"].notna()
        ]["daily_units_sold"]
        p3 = float(np.round(pool.mean()))
        preds["3_Cluster_x_DOW_Normal_Mean"].append(p3)

        # Method 4: Within-Cluster Time-based Linear Interpolation chỉ trên nền ngày thường
        sub_cn = df[
            (df["store_cluster"] == cluster)
            & (df["is_weekend"] == 0)
            & (df["promotion_active"] == 0)
            & (df["is_tet_peak"] == 0)
        ].copy()
        sub_cn.loc[idx, "daily_units_sold"] = np.nan
        sub_cn = sub_cn.set_index("date")
        p4 = float(np.round(sub_cn["daily_units_sold"].interpolate(method="time").loc[df.loc[idx, "date"]]))
        preds["4_Within_Cluster_Normal_Linear_Interp"].append(p4)

    y_true_arr = np.array(y_true)
    rows = []
    for method_name, p_list in preds.items():
        p_arr = np.array(p_list)
        err = p_arr - y_true_arr
        mae = float(np.mean(np.abs(err)))
        rmse = float(np.sqrt(np.mean(err ** 2)))
        mape = float(np.mean(np.abs(err) / y_true_arr) * 100.0)
        bias = float(np.mean(err))
        rows.append(
            {
                "Phuong_phap_noi_suy": method_name,
                "N_kiem_thu": len(y_true_arr),
                "MAE_don_vi": round(mae, 2),
                "RMSE_don_vi": round(rmse, 2),
                "MAPE_pct": round(mape, 2),
                "Bias_don_vi": round(bias, 2),
            }
        )
    return pd.DataFrame(rows).sort_values("MAE_don_vi").reset_index(drop=True)


def preprocess_pos_daily(pos_raw: pd.DataFrame, out_clean_path: Path) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Nhiệm vụ 1: Chuẩn hóa chuỗi ngày 365 ngày liên tục, nội suy 5 ngày khuyết bằng
    trung bình cùng cụm cửa hàng x cùng thứ trong tuần trên nền ngày thường,
    đồng bộ daily_revenue_vnd và lưu tệp sạch.
    """
    print("=" * 105)
    print("PHẦN 1: TIỀN XỬ LÝ CHUỖI THỜI GIAN POS (wincommerce_pos_daily_demand.csv)")
    print("=" * 105)

    df = pos_raw.copy()
    df["date"] = pd.to_datetime(df["date"], format="%Y-%m-%d")
    df = df.sort_values("date").reset_index(drop=True)

    # Kiểm định tính liên tục 365 ngày
    expected_dates = pd.date_range(df["date"].min(), df["date"].max(), freq="D")
    assert len(df) == 365, f"Kỳ vọng 365 ngày, thực tế {len(df)}"
    assert (df["date"].values == expected_dates.values).all(), "Chuỗi ngày không liên tục!"
    print(f"- Chuẩn hóa datetime liên tục: {df['date'].min().strftime('%Y-%m-%d')} -> {df['date'].max().strftime('%Y-%m-%d')} ({len(df)} ngày, 0 gián đoạn).")

    # Chạy Backtest so sánh 4 phương pháp nội suy
    bt_df = evaluate_imputation_methods(df)
    print("\n[Kiểm định thực nghiệm (Backtest) so sánh 4 phương pháp nội suy trên ngày thường hợp lệ]")
    print(bt_df.to_string(index=False))

    # Thực hiện nội suy bằng phương pháp tốt nhất: Trung bình cùng store_cluster x cùng day_of_week (trên nền ngày thường)
    df["dow"] = df["date"].dt.day_of_week
    dow_labels = {0: "Thứ 2", 1: "Thứ 3", 2: "Thứ 4", 3: "Thứ 5", 4: "Thứ 6", 5: "Thứ 7", 6: "Chủ nhật"}
    missing_mask = df["daily_units_sold"].isna()
    assert int(missing_mask.sum()) == 5, "Phải có đúng 5 ngày khuyết daily_units_sold."

    normal_baseline = df[
        (df["is_weekend"] == 0)
        & (df["promotion_active"] == 0)
        & (df["is_tet_peak"] == 0)
        & df["daily_units_sold"].notna()
    ]
    cluster_dow_means = normal_baseline.groupby(["store_cluster", "dow"])["daily_units_sold"].mean()

    imputed_details = []
    df_clean = df.copy()
    for idx in df_clean[missing_mask].index:
        cl = df_clean.loc[idx, "store_cluster"]
        dw = df_clean.loc[idx, "dow"]
        exact_mean = float(cluster_dow_means.loc[(cl, dw)])
        imputed_units = float(np.round(exact_mean))  # Làm tròn về số nguyên đơn vị vật lý
        unit_price = float(df_clean.loc[idx, "unit_price_vnd"])
        imputed_rev = imputed_units * unit_price

        df_clean.loc[idx, "daily_units_sold"] = imputed_units
        df_clean.loc[idx, "daily_revenue_vnd"] = imputed_rev

        imputed_details.append(
            {
                "date": df_clean.loc[idx, "date"].strftime("%Y-%m-%d"),
                "thu_trong_tuan": dow_labels[dw],
                "store_id": df_clean.loc[idx, "store_id"],
                "store_cluster": cl,
                "exact_cluster_dow_mean": round(exact_mean, 2),
                "imputed_daily_units_sold": int(imputed_units),
                "unit_price_vnd": int(unit_price),
                "imputed_daily_revenue_vnd": int(imputed_rev),
                "inventory_units": int(df_clean.loc[idx, "inventory_units"]),
                "imputed_inv_to_sales": round(df_clean.loc[idx, "inventory_units"] / imputed_units, 3),
            }
        )

    imputed_df = pd.DataFrame(imputed_details)
    print("\n[Chi tiết 5 ngày đã nội suy và đồng bộ doanh thu]")
    print(imputed_df.to_string(index=False))

    # Xác minh 0 Null và nhất quán tài chính tuyệt đối
    assert int(df_clean.isna().sum().sum()) == 0, "Còn giá trị NaN/Null sau khi làm sạch!"
    rev_check_max_err = float((df_clean["daily_units_sold"] * df_clean["unit_price_vnd"] - df_clean["daily_revenue_vnd"]).abs().max())
    assert rev_check_max_err == 0.0, f"Sai lệch doanh thu khác 0: {rev_check_max_err}"

    # Bảng đối soát trước - sau làm sạch
    reconcile_df = pd.DataFrame(
        [
            {
                "Chi_tieu": "Tổng số dòng (ngày)",
                "Truoc_lam_sach": len(df),
                "Sau_lam_sach": len(df_clean),
                "Chenh_lech": len(df_clean) - len(df),
            },
            {
                "Chi_tieu": "Số dòng hợp lệ (daily_units_sold non-null)",
                "Truoc_lam_sach": int(df["daily_units_sold"].notna().sum()),
                "Sau_lam_sach": int(df_clean["daily_units_sold"].notna().sum()),
                "Chenh_lech": int(df_clean["daily_units_sold"].notna().sum() - df["daily_units_sold"].notna().sum()),
            },
            {
                "Chi_tieu": "Tổng số ô Null/NaN toàn bảng",
                "Truoc_lam_sach": int(df.isna().sum().sum()),
                "Sau_lam_sach": int(df_clean.isna().sum().sum()),
                "Chenh_lech": int(df_clean.isna().sum().sum() - df.isna().sum().sum()),
            },
            {
                "Chi_tieu": "Tổng sản lượng (daily_units_sold)",
                "Truoc_lam_sach": float(df["daily_units_sold"].sum()),
                "Sau_lam_sach": float(df_clean["daily_units_sold"].sum()),
                "Chenh_lech": float(df_clean["daily_units_sold"].sum() - df["daily_units_sold"].sum()),
            },
            {
                "Chi_tieu": "Sản lượng TB/ngày (mean)",
                "Truoc_lam_sach": round(float(df["daily_units_sold"].mean()), 2),
                "Sau_lam_sach": round(float(df_clean["daily_units_sold"].mean()), 2),
                "Chenh_lech": round(float(df_clean["daily_units_sold"].mean() - df["daily_units_sold"].mean()), 2),
            },
            {
                "Chi_tieu": "Độ lệch chuẩn sản lượng (std)",
                "Truoc_lam_sach": round(float(df["daily_units_sold"].std()), 2),
                "Sau_lam_sach": round(float(df_clean["daily_units_sold"].std()), 2),
                "Chenh_lech": round(float(df_clean["daily_units_sold"].std() - df["daily_units_sold"].std()), 2),
            },
            {
                "Chi_tieu": "Tổng doanh thu (daily_revenue_vnd)",
                "Truoc_lam_sach": float(df["daily_revenue_vnd"].sum()),
                "Sau_lam_sach": float(df_clean["daily_revenue_vnd"].sum()),
                "Chenh_lech": float(df_clean["daily_revenue_vnd"].sum() - df["daily_revenue_vnd"].sum()),
            },
            {
                "Chi_tieu": "Sai lệch max |units*price - revenue|",
                "Truoc_lam_sach": 0.0,
                "Sau_lam_sach": rev_check_max_err,
                "Chenh_lech": 0.0,
            },
        ]
    )
    print("\n[Bảng đối soát TRƯỚC - SAU làm sạch dữ liệu POS]")
    print(reconcile_df.to_string(index=False))

    # Lưu tệp sạch theo đúng schema gốc (giữ 11 cột chuẩn, không thêm cột nháp)
    save_cols = [c for c in pos_raw.columns]
    df_to_save = df_clean[save_cols].copy()
    df_to_save["date"] = df_to_save["date"].dt.strftime("%Y-%m-%d")
    df_to_save["daily_units_sold"] = df_to_save["daily_units_sold"].astype(int)
    df_to_save["daily_revenue_vnd"] = df_to_save["daily_revenue_vnd"].astype(int)
    out_clean_path.parent.mkdir(parents=True, exist_ok=True)
    df_to_save.to_csv(out_clean_path, index=False, encoding="utf-8")
    print(f"\n-> Đã lưu tệp dữ liệu sạch tại: {out_clean_path}")

    return df_clean, imputed_df, reconcile_df


def classical_multiplicative_decompose(df_clean: pd.DataFrame) -> pd.DataFrame:
    """
    Thực hiện phân rã chuỗi thời gian theo mô hình NHÂN (Multiplicative):
        Observed = Trend * Seasonal * Residual
    - Trend: Trung bình trượt có tâm cửa sổ 21 ngày (CMA-21 = BCNN(3 cụm luân phiên, 7 thứ trong tuần))
      để loại bỏ hoàn toàn cả nhịp xoay vòng 3 cửa hàng lẫn nhịp 7 ngày trong tuần.
    - Seasonal: Chỉ số mùa vụ theo 7 thứ trong tuần (Day-of-Week) trích xuất từ tỷ số Observed/Trend,
      chuẩn hóa sao cho trung bình 7 thứ = 1.0000.
    - Residual: Observed / (Trend * Seasonal).
    """
    decomp = df_clean[["date", "store_id", "store_cluster", "daily_units_sold", "is_weekend", "promotion_active", "is_tet_peak"]].copy()
    decomp["dow"] = decomp["date"].dt.day_of_week
    decomp["observed"] = decomp["daily_units_sold"].astype(float)

    # Trend dài hạn: Centered Moving Average 21 ngày (lẻ -> căn tâm chính xác)
    decomp["trend"] = decomp["observed"].rolling(window=21, center=True, min_periods=21).mean()

    # Tỷ số detrended = Observed / Trend
    decomp["detrended_ratio"] = decomp["observed"] / decomp["trend"]

    # Seasonal Index theo thứ trong tuần (chuẩn hóa mean = 1.0)
    raw_dow_si = decomp.groupby("dow")["detrended_ratio"].mean()
    norm_dow_si = raw_dow_si / raw_dow_si.mean()
    decomp["seasonal"] = decomp["dow"].map(norm_dow_si)

    # Residual = Observed / (Trend * Seasonal)
    decomp["residual"] = decomp["observed"] / (decomp["trend"] * decomp["seasonal"])

    # Kiểm chứng đồng nhất thức Multiplicative trên vùng có Trend hợp lệ
    valid = decomp.dropna(subset=["trend", "residual"])
    recon_err = float((valid["observed"] - valid["trend"] * valid["seasonal"] * valid["residual"]).abs().max())
    assert recon_err < 1e-9, f"Lỗi đồng nhất thức Multiplicative: {recon_err}"

    # So sánh thêm mức độ ổn định của Residual (Multiplicative vs Additive) để chứng minh lựa chọn
    add_trend = decomp["trend"]
    add_detrended = decomp["observed"] - add_trend
    add_dow = add_detrended.groupby(decomp["dow"]).transform("mean")
    add_dow = add_dow - add_dow.mean()
    add_resid = decomp["observed"] - (add_trend + add_dow)

    tet_valid = valid["is_tet_peak"] == 1
    norm_valid = valid["is_tet_peak"] == 0
    mult_std_ratio = float(valid.loc[tet_valid, "residual"].std() / valid.loc[norm_valid, "residual"].std())
    add_std_ratio = float(add_resid.loc[valid.index[tet_valid]].std() / add_resid.loc[valid.index[norm_valid]].std())

    print("\n" + "=" * 105)
    print("PHẦN 2: PHÂN RÃ CHUỖI THỜI GIAN (MULTIPLICATIVE DECOMPOSITION) & CHỈ SỐ MÙA VỤ")
    print("=" * 105)
    print(f"- Mô hình lựa chọn: MULTIPLICATIVE (Observed = Trend x Seasonal x Residual), Trend = CMA-21 ngày")
    print(f"- Sai số đồng nhất thức tái cấu trúc max|Y - T*S*R| = {recon_err:.2e} (KHỚP TUYỆT ĐỐI)")
    print(f"- Kiểm chứng phương sai phần dư (Tết / Ngày thường): Multiplicative = {mult_std_ratio:.2f}x vs Additive = {add_std_ratio:.2f}x")
    print(f"  -> Mô hình Multiplicative thu hẹp rõ rệt độ lệch phương sai giữa mùa cao điểm và nền thường,")
    print(f"     đồng thời cho ra Chỉ số mùa vụ (Seasonal Index) trực quan quanh mốc 1.00.")

    print("\n[Thống kê 3 thành phần phân rã (trên vùng có Trend đầy đủ: 345 ngày)]")
    comp_stats = pd.DataFrame(
        [
            {"Thanh_phan": "Observed (đv/ngày)", "Min": valid["observed"].min(), "Mean": valid["observed"].mean(), "Std": valid["observed"].std(), "Max": valid["observed"].max()},
            {"Thanh_phan": "Trend CMA-21 (đv/ngày)", "Min": valid["trend"].min(), "Mean": valid["trend"].mean(), "Std": valid["trend"].std(), "Max": valid["trend"].max()},
            {"Thanh_phan": "Seasonal (Chỉ số T2-CN)", "Min": valid["seasonal"].min(), "Mean": valid["seasonal"].mean(), "Std": valid["seasonal"].std(), "Max": valid["seasonal"].max()},
            {"Thanh_phan": "Residual (Tỷ số nhiễu)", "Min": valid["residual"].min(), "Mean": valid["residual"].mean(), "Std": valid["residual"].std(), "Max": valid["residual"].max()},
        ]
    )
    print(comp_stats.to_string(index=False))

    # Top 5 ngày có Residual cao nhất (biến động bất thường dương)
    top_res = valid.nlargest(5, "residual")[["date", "store_id", "store_cluster", "observed", "trend", "seasonal", "residual", "promotion_active", "is_tet_peak"]]
    print("\n[Top 5 ngày có Residual cao nhất (đột biến dương so với Trend x Seasonal)]")
    print(top_res.to_string(index=False))

    return decomp


def compute_all_summary_metrics(
    df_clean: pd.DataFrame,
    decomp: pd.DataFrame,
    seasonal_df: pd.DataFrame,
    out_summary_path: Path,
) -> dict[str, pd.DataFrame]:
    """Tính toàn bộ Chỉ số mùa vụ định lượng và Hiệu suất cụm/khuyến mãi, xuất ra CSV tổng hợp."""
    df = df_clean.copy()
    df["dow"] = df["date"].dt.day_of_week
    df["month"] = df["date"].dt.month
    df["inv_to_sales"] = df["inventory_units"] / df["daily_units_sold"]
    df["has_stockout"] = (df["stockout_sku_count"] > 0).astype(int)

    dow_names = {0: "Thứ 2", 1: "Thứ 3", 2: "Thứ 4", 3: "Thứ 5", 4: "Thứ 6", 5: "Thứ 7", 6: "Chủ nhật"}
    overall_daily_mean = float(df["daily_units_sold"].mean())
    summary_rows = []

    # 2.1. Chỉ số mùa vụ theo Thứ trong tuần (T2 - CN) trên chuỗi ngày 365 ngày
    dow_si_decomp = decomp.groupby("dow")["seasonal"].first()
    dow_stats = (
        df.groupby("dow", as_index=False)
        .agg(
            record_count=("date", "count"),
            avg_volume=("daily_units_sold", "mean"),
            total_volume=("daily_units_sold", "sum"),
            avg_revenue_vnd=("daily_revenue_vnd", "mean"),
            total_revenue_vnd=("daily_revenue_vnd", "sum"),
            avg_inventory_units=("inventory_units", "mean"),
            inventory_to_sales_ratio=("inv_to_sales", "mean"),
            avg_stockout_sku=("stockout_sku_count", "mean"),
            stockout_day_rate_pct=("has_stockout", lambda x: x.mean() * 100.0),
        )
    )
    dow_stats["day_name"] = dow_stats["dow"].map(dow_names)
    dow_stats["seasonal_index_ratio"] = dow_stats["avg_volume"] / overall_daily_mean
    dow_stats["seasonal_index_decomp"] = dow_stats["dow"].map(dow_si_decomp)
    dow_stats["uplift_vs_overall_pct"] = (dow_stats["seasonal_index_decomp"] - 1.0) * 100.0

    print("\n[2.1. Chỉ số Mùa vụ theo Thứ trong tuần (365 ngày POS sạch)]")
    print(
        dow_stats[
            ["day_name", "record_count", "avg_volume", "avg_revenue_vnd", "seasonal_index_ratio", "seasonal_index_decomp", "uplift_vs_overall_pct"]
        ].to_string(index=False)
    )

    for _, r in dow_stats.iterrows():
        summary_rows.append(
            {
                "dataset": "pos_daily_clean_365d",
                "section": "day_of_week_seasonality",
                "segment": r["day_name"],
                "record_count": int(r["record_count"]),
                "avg_volume": round(float(r["avg_volume"]), 2),
                "total_volume": int(r["total_volume"]),
                "avg_revenue_vnd": round(float(r["avg_revenue_vnd"]), 0),
                "total_revenue_vnd": int(r["total_revenue_vnd"]),
                "seasonal_index": round(float(r["seasonal_index_decomp"]), 4),
                "uplift_vs_baseline_pct": round(float(r["uplift_vs_overall_pct"]), 2),
                "avg_inventory_units": round(float(r["avg_inventory_units"]), 2),
                "inventory_to_sales_ratio": round(float(r["inventory_to_sales_ratio"]), 3),
                "avg_stockout_sku": round(float(r["avg_stockout_sku"]), 2),
                "stockout_day_rate_pct": round(float(r["stockout_day_rate_pct"]), 2),
                "notes": f"Ratio_to_mean={r['seasonal_index_ratio']:.4f}; Multiplicative_SI={r['seasonal_index_decomp']:.4f}",
            }
        )

    # 2.2. Cuối tuần (T7-CN) vs Ngày thường (T2-T6)
    wknd_stats = (
        df.groupby("is_weekend", as_index=False)
        .agg(
            record_count=("date", "count"),
            avg_volume=("daily_units_sold", "mean"),
            total_volume=("daily_units_sold", "sum"),
            avg_revenue_vnd=("daily_revenue_vnd", "mean"),
            total_revenue_vnd=("daily_revenue_vnd", "sum"),
            avg_inventory_units=("inventory_units", "mean"),
            inventory_to_sales_ratio=("inv_to_sales", "mean"),
            avg_stockout_sku=("stockout_sku_count", "mean"),
            stockout_day_rate_pct=("has_stockout", lambda x: x.mean() * 100.0),
        )
    )
    wknd_stats["segment"] = wknd_stats["is_weekend"].map({0: "Ngày thường (T2-T6)", 1: "Cuối tuần (T7-CN)"})
    wk_base_vol = float(wknd_stats.loc[wknd_stats["is_weekend"] == 0, "avg_volume"].iloc[0])
    wk_base_rev = float(wknd_stats.loc[wknd_stats["is_weekend"] == 0, "avg_revenue_vnd"].iloc[0])
    wknd_stats["seasonal_index"] = wknd_stats["avg_volume"] / overall_daily_mean
    wknd_stats["vol_uplift_vs_weekday_pct"] = (wknd_stats["avg_volume"] / wk_base_vol - 1.0) * 100.0
    wknd_stats["rev_uplift_vs_weekday_pct"] = (wknd_stats["avg_revenue_vnd"] / wk_base_rev - 1.0) * 100.0

    print("\n[2.2. So sánh Cuối tuần (T7-CN) vs Ngày thường (T2-T6) trên 365 ngày]")
    print(
        wknd_stats[
            ["segment", "record_count", "avg_volume", "avg_revenue_vnd", "seasonal_index", "vol_uplift_vs_weekday_pct", "rev_uplift_vs_weekday_pct", "avg_stockout_sku"]
        ].to_string(index=False)
    )

    for _, r in wknd_stats.iterrows():
        summary_rows.append(
            {
                "dataset": "pos_daily_clean_365d",
                "section": "weekend_vs_weekday",
                "segment": r["segment"],
                "record_count": int(r["record_count"]),
                "avg_volume": round(float(r["avg_volume"]), 2),
                "total_volume": int(r["total_volume"]),
                "avg_revenue_vnd": round(float(r["avg_revenue_vnd"]), 0),
                "total_revenue_vnd": int(r["total_revenue_vnd"]),
                "seasonal_index": round(float(r["seasonal_index"]), 4),
                "uplift_vs_baseline_pct": round(float(r["vol_uplift_vs_weekday_pct"]), 2),
                "avg_inventory_units": round(float(r["avg_inventory_units"]), 2),
                "inventory_to_sales_ratio": round(float(r["inventory_to_sales_ratio"]), 3),
                "avg_stockout_sku": round(float(r["avg_stockout_sku"]), 2),
                "stockout_day_rate_pct": round(float(r["stockout_day_rate_pct"]), 2),
                "notes": f"Rev_uplift_vs_weekday={r['rev_uplift_vs_weekday_pct']:+.2f}%",
            }
        )

    # 2.3. Khuyến mãi (promotion_active) tổng thể & bóc tách 4 kịch bản vận hành (tách hiệu ứng Tết/Cuối tuần)
    promo_stats = (
        df.groupby("promotion_active", as_index=False)
        .agg(
            record_count=("date", "count"),
            avg_volume=("daily_units_sold", "mean"),
            total_volume=("daily_units_sold", "sum"),
            avg_unit_price=("unit_price_vnd", "mean"),
            avg_revenue_vnd=("daily_revenue_vnd", "mean"),
            total_revenue_vnd=("daily_revenue_vnd", "sum"),
            avg_inventory_units=("inventory_units", "mean"),
            inventory_to_sales_ratio=("inv_to_sales", "mean"),
            avg_stockout_sku=("stockout_sku_count", "mean"),
            stockout_day_rate_pct=("has_stockout", lambda x: x.mean() * 100.0),
        )
    )
    promo_stats["segment"] = promo_stats["promotion_active"].map({0: "Không khuyến mãi (promo=0)", 1: "Có khuyến mãi (promo=1)"})
    p0_vol = float(promo_stats.loc[promo_stats["promotion_active"] == 0, "avg_volume"].iloc[0])
    p0_rev = float(promo_stats.loc[promo_stats["promotion_active"] == 0, "avg_revenue_vnd"].iloc[0])
    promo_stats["vol_uplift_pct"] = (promo_stats["avg_volume"] / p0_vol - 1.0) * 100.0
    promo_stats["rev_uplift_pct"] = (promo_stats["avg_revenue_vnd"] / p0_rev - 1.0) * 100.0

    print("\n[2.3a. So sánh tổng thể Ngày có Khuyến mãi vs Không Khuyến mãi (365 ngày)]")
    print(
        promo_stats[
            ["segment", "record_count", "avg_unit_price", "avg_volume", "vol_uplift_pct", "avg_revenue_vnd", "rev_uplift_pct", "inventory_to_sales_ratio", "avg_stockout_sku", "stockout_day_rate_pct"]
        ].to_string(index=False)
    )

    for _, r in promo_stats.iterrows():
        summary_rows.append(
            {
                "dataset": "pos_daily_clean_365d",
                "section": "promotion_overall",
                "segment": r["segment"],
                "record_count": int(r["record_count"]),
                "avg_volume": round(float(r["avg_volume"]), 2),
                "total_volume": int(r["total_volume"]),
                "avg_revenue_vnd": round(float(r["avg_revenue_vnd"]), 0),
                "total_revenue_vnd": int(r["total_revenue_vnd"]),
                "seasonal_index": round(float(r["avg_volume"] / overall_daily_mean), 4),
                "uplift_vs_baseline_pct": round(float(r["vol_uplift_pct"]), 2),
                "avg_inventory_units": round(float(r["avg_inventory_units"]), 2),
                "inventory_to_sales_ratio": round(float(r["inventory_to_sales_ratio"]), 3),
                "avg_stockout_sku": round(float(r["avg_stockout_sku"]), 2),
                "stockout_day_rate_pct": round(float(r["stockout_day_rate_pct"]), 2),
                "notes": f"Avg_price={r['avg_unit_price']:,.0f} VND; Rev_uplift={r['rev_uplift_pct']:+.2f}%",
            }
        )

    # Bóc tách 4 chế độ vận hành (Regime) để đo hiệu ứng khuyến mãi thuần (controlled)
    def classify_regime(row: pd.Series) -> str:
        if row["is_tet_peak"] == 1:
            return "4. Cao điểm Tết (Có KM)"
        if row["is_weekend"] == 1 and row["promotion_active"] == 1:
            return "3. Cuối tuần ngoài Tết (Có KM)"
        if row["is_weekend"] == 1 and row["promotion_active"] == 0:
            return "2. Cuối tuần ngoài Tết (Không KM)"
        return "1. Ngày thường (Không KM)"

    df["regime"] = df.apply(classify_regime, axis=1)
    regime_stats = (
        df.groupby("regime", as_index=False)
        .agg(
            record_count=("date", "count"),
            avg_volume=("daily_units_sold", "mean"),
            total_volume=("daily_units_sold", "sum"),
            avg_unit_price=("unit_price_vnd", "mean"),
            avg_revenue_vnd=("daily_revenue_vnd", "mean"),
            total_revenue_vnd=("daily_revenue_vnd", "sum"),
            avg_inventory_units=("inventory_units", "mean"),
            inventory_to_sales_ratio=("inv_to_sales", "mean"),
            avg_stockout_sku=("stockout_sku_count", "mean"),
            stockout_day_rate_pct=("has_stockout", lambda x: x.mean() * 100.0),
        )
        .sort_values("regime")
    )
    base_reg_vol = float(regime_stats.iloc[0]["avg_volume"])
    wknd_nopromo_vol = float(regime_stats.iloc[1]["avg_volume"])
    wknd_promo_vol = float(regime_stats.iloc[2]["avg_volume"])
    wknd_nopromo_rev = float(regime_stats.iloc[1]["avg_revenue_vnd"])
    wknd_promo_rev = float(regime_stats.iloc[2]["avg_revenue_vnd"])

    net_promo_vol_uplift = (wknd_promo_vol / wknd_nopromo_vol - 1.0) * 100.0
    net_promo_rev_uplift = (wknd_promo_rev / wknd_nopromo_rev - 1.0) * 100.0
    price_cut_pct = (38000.0 / 42000.0 - 1.0) * 100.0
    price_elasticity = net_promo_vol_uplift / price_cut_pct

    regime_stats["uplift_vs_normal_weekday_pct"] = (regime_stats["avg_volume"] / base_reg_vol - 1.0) * 100.0
    print("\n[2.3b. Bóc tách 4 chế độ vận hành (tách biệt hiệu ứng Cuối tuần, Khuyến mãi thuần và Cao điểm Tết)]")
    print(
        regime_stats[
            ["regime", "record_count", "avg_volume", "uplift_vs_normal_weekday_pct", "avg_revenue_vnd", "inventory_to_sales_ratio", "avg_stockout_sku", "stockout_day_rate_pct"]
        ].to_string(index=False)
    )
    print(
        f"-> Hiệu ứng KHUYẾN MÃI THUẦN (Cuối tuần Có KM vs Cuối tuần Không KM, ngoài Tết): "
        f"Giảm giá {price_cut_pct:.2f}% (42k -> 38k VND) => Sản lượng {net_promo_vol_uplift:+.2f}%, "
        f"Doanh thu {net_promo_rev_uplift:+.2f}%, Độ co giãn giá = {price_elasticity:.2f}"
    )

    for _, r in regime_stats.iterrows():
        summary_rows.append(
            {
                "dataset": "pos_daily_clean_365d",
                "section": "operational_regime_promo_controlled",
                "segment": r["regime"],
                "record_count": int(r["record_count"]),
                "avg_volume": round(float(r["avg_volume"]), 2),
                "total_volume": int(r["total_volume"]),
                "avg_revenue_vnd": round(float(r["avg_revenue_vnd"]), 0),
                "total_revenue_vnd": int(r["total_revenue_vnd"]),
                "seasonal_index": round(float(r["avg_volume"] / overall_daily_mean), 4),
                "uplift_vs_baseline_pct": round(float(r["uplift_vs_normal_weekday_pct"]), 2),
                "avg_inventory_units": round(float(r["avg_inventory_units"]), 2),
                "inventory_to_sales_ratio": round(float(r["inventory_to_sales_ratio"]), 3),
                "avg_stockout_sku": round(float(r["avg_stockout_sku"]), 2),
                "stockout_day_rate_pct": round(float(r["stockout_day_rate_pct"]), 2),
                "notes": f"Controlled_net_promo_vol={net_promo_vol_uplift:+.2f}%, rev={net_promo_rev_uplift:+.2f}%, elasticity={price_elasticity:.2f}",
            }
        )

    # 2.4. Hiệu suất bán hàng & tồn kho theo Cụm cửa hàng (store_cluster)
    cluster_stats = (
        df.groupby(["store_cluster", "store_id"], as_index=False)
        .agg(
            record_count=("date", "count"),
            avg_volume=("daily_units_sold", "mean"),
            total_volume=("daily_units_sold", "sum"),
            avg_revenue_vnd=("daily_revenue_vnd", "mean"),
            total_revenue_vnd=("daily_revenue_vnd", "sum"),
            avg_inventory_units=("inventory_units", "mean"),
            inventory_to_sales_ratio=("inv_to_sales", "mean"),
            total_stockout_sku=("stockout_sku_count", "sum"),
            avg_stockout_sku=("stockout_sku_count", "mean"),
            stockout_day_rate_pct=("has_stockout", lambda x: x.mean() * 100.0),
        )
        .sort_values("avg_volume", ascending=False)
        .reset_index(drop=True)
    )
    cluster_stats["volume_share_pct"] = cluster_stats["total_volume"] / cluster_stats["total_volume"].sum() * 100.0
    cluster_stats["seasonal_index_vs_chain"] = cluster_stats["avg_volume"] / overall_daily_mean

    print("\n[2.4. Hiệu suất Bán hàng & Tồn kho theo Cụm cửa hàng (365 ngày POS sạch)]")
    print(
        cluster_stats[
            ["store_cluster", "store_id", "record_count", "avg_volume", "volume_share_pct", "avg_inventory_units", "inventory_to_sales_ratio", "avg_stockout_sku", "total_stockout_sku", "stockout_day_rate_pct"]
        ].to_string(index=False)
    )

    # Kiểm tra thêm tác động khuyến mãi theo từng cụm cửa hàng (cả tổng thể và controlled cuối tuần ngoài Tết)
    cl_promo = (
        df.groupby(["store_cluster", "promotion_active"], as_index=False)
        .agg(
            record_count=("date", "count"),
            avg_volume=("daily_units_sold", "mean"),
            avg_revenue_vnd=("daily_revenue_vnd", "mean"),
            inventory_to_sales_ratio=("inv_to_sales", "mean"),
            avg_stockout_sku=("stockout_sku_count", "mean"),
        )
    )
    print("\n[2.4b. Tác động Khuyến mãi phân rã theo từng Cụm cửa hàng]")
    print(cl_promo.to_string(index=False))

    for _, r in cluster_stats.iterrows():
        summary_rows.append(
            {
                "dataset": "pos_daily_clean_365d",
                "section": "pos_store_cluster_performance",
                "segment": f"{r['store_cluster']} ({r['store_id']})",
                "record_count": int(r["record_count"]),
                "avg_volume": round(float(r["avg_volume"]), 2),
                "total_volume": int(r["total_volume"]),
                "avg_revenue_vnd": round(float(r["avg_revenue_vnd"]), 0),
                "total_revenue_vnd": int(r["total_revenue_vnd"]),
                "seasonal_index": round(float(r["seasonal_index_vs_chain"]), 4),
                "uplift_vs_baseline_pct": round(float((r["seasonal_index_vs_chain"] - 1.0) * 100.0), 2),
                "avg_inventory_units": round(float(r["avg_inventory_units"]), 2),
                "inventory_to_sales_ratio": round(float(r["inventory_to_sales_ratio"]), 3),
                "avg_stockout_sku": round(float(r["avg_stockout_sku"]), 2),
                "stockout_day_rate_pct": round(float(r["stockout_day_rate_pct"]), 2),
                "notes": f"Volume_share={r['volume_share_pct']:.2f}%; Total_stockout_sku_days={int(r['total_stockout_sku'])}",
            }
        )

    # 2.5. Chỉ số mùa vụ theo Tháng trên chuỗi ngày POS (2024)
    pos_month_stats = (
        df.groupby("month", as_index=False)
        .agg(
            record_count=("date", "count"),
            avg_volume=("daily_units_sold", "mean"),
            total_volume=("daily_units_sold", "sum"),
            avg_revenue_vnd=("daily_revenue_vnd", "mean"),
            total_revenue_vnd=("daily_revenue_vnd", "sum"),
            avg_inventory_units=("inventory_units", "mean"),
            inventory_to_sales_ratio=("inv_to_sales", "mean"),
            avg_stockout_sku=("stockout_sku_count", "mean"),
            stockout_day_rate_pct=("has_stockout", lambda x: x.mean() * 100.0),
        )
    )
    pos_month_stats["seasonal_index"] = pos_month_stats["avg_volume"] / overall_daily_mean
    pos_month_stats["uplift_vs_year_pct"] = (pos_month_stats["seasonal_index"] - 1.0) * 100.0
    print("\n[2.5. Chỉ số Mùa vụ theo Tháng trên chuỗi POS ngày (Năm 2024)]")
    print(
        pos_month_stats[
            ["month", "record_count", "avg_volume", "total_volume", "seasonal_index", "uplift_vs_year_pct", "inventory_to_sales_ratio", "avg_stockout_sku"]
        ].to_string(index=False)
    )
    for _, r in pos_month_stats.iterrows():
        summary_rows.append(
            {
                "dataset": "pos_daily_clean_365d",
                "section": "pos_monthly_seasonality",
                "segment": f"Tháng {int(r['month']):02d}/2024",
                "record_count": int(r["record_count"]),
                "avg_volume": round(float(r["avg_volume"]), 2),
                "total_volume": int(r["total_volume"]),
                "avg_revenue_vnd": round(float(r["avg_revenue_vnd"]), 0),
                "total_revenue_vnd": int(r["total_revenue_vnd"]),
                "seasonal_index": round(float(r["seasonal_index"]), 4),
                "uplift_vs_baseline_pct": round(float(r["uplift_vs_year_pct"]), 2),
                "avg_inventory_units": round(float(r["avg_inventory_units"]), 2),
                "inventory_to_sales_ratio": round(float(r["inventory_to_sales_ratio"]), 3),
                "avg_stockout_sku": round(float(r["avg_stockout_sku"]), 2),
                "stockout_day_rate_pct": round(float(r["stockout_day_rate_pct"]), 2),
                "notes": "POS daily series monthly index",
            }
        )

    # 2.6. Phân tích Chuỗi Tuần (wincommerce_seasonal_sales_series.csv — 416 dòng / 52 tuần)
    seas = seasonal_df.copy()
    seas["start_date"] = pd.to_datetime(seas["start_date"])
    seas["month"] = seas["start_date"].dt.month
    seas_overall_mean = float(seas["actual_sales_volume"].mean())

    hol_stats = (
        seas.groupby("is_holiday_week", as_index=False)
        .agg(
            record_count=("actual_sales_volume", "count"),
            week_count=("week_id", "nunique"),
            avg_volume=("actual_sales_volume", "mean"),
            total_volume=("actual_sales_volume", "sum"),
            avg_discount_pct=("promotional_discount_pct", "mean"),
            avg_seasonal_index_col=("seasonal_index", "mean"),
        )
    )
    hol_stats["segment"] = hol_stats["is_holiday_week"].map({0: "Tuần thường (is_holiday_week=0)", 1: "Tuần Lễ/Tết (is_holiday_week=1)"})
    norm_wk_mean = float(hol_stats.loc[hol_stats["is_holiday_week"] == 0, "avg_volume"].iloc[0])
    hol_stats["uplift_vs_normal_pct"] = (hol_stats["avg_volume"] / norm_wk_mean - 1.0) * 100.0
    hol_stats["empirical_si"] = hol_stats["avg_volume"] / seas_overall_mean

    print("\n[2.6a. Chuỗi Tuần (52 tuần): So sánh Tuần Lễ/Tết vs Tuần thường]")
    print(
        hol_stats[
            ["segment", "week_count", "record_count", "avg_volume", "total_volume", "empirical_si", "uplift_vs_normal_pct", "avg_discount_pct"]
        ].to_string(index=False)
    )
    for _, r in hol_stats.iterrows():
        summary_rows.append(
            {
                "dataset": "seasonal_weekly_52w",
                "section": "holiday_vs_normal_week",
                "segment": r["segment"],
                "record_count": int(r["record_count"]),
                "avg_volume": round(float(r["avg_volume"]), 2),
                "total_volume": int(r["total_volume"]),
                "avg_revenue_vnd": np.nan,
                "total_revenue_vnd": np.nan,
                "seasonal_index": round(float(r["empirical_si"]), 4),
                "uplift_vs_baseline_pct": round(float(r["uplift_vs_normal_pct"]), 2),
                "avg_inventory_units": np.nan,
                "inventory_to_sales_ratio": np.nan,
                "avg_stockout_sku": np.nan,
                "stockout_day_rate_pct": np.nan,
                "notes": f"Weeks={int(r['week_count'])}; Avg_discount={r['avg_discount_pct']:.2f}%",
            }
        )

    # Phân rã theo 2 cụm cửa hàng và 4 ngành hàng trên chuỗi tuần
    seas_cluster = (
        seas.groupby("store_cluster", as_index=False)
        .agg(
            record_count=("actual_sales_volume", "count"),
            avg_volume=("actual_sales_volume", "mean"),
            total_volume=("actual_sales_volume", "sum"),
        )
    )
    seas_cluster["share_pct"] = seas_cluster["total_volume"] / seas_cluster["total_volume"].sum() * 100.0
    print("\n[2.6b. Chuỗi Tuần: Hiệu suất theo Cụm cửa hàng]")
    print(seas_cluster.to_string(index=False))
    for _, r in seas_cluster.iterrows():
        summary_rows.append(
            {
                "dataset": "seasonal_weekly_52w",
                "section": "seasonal_store_cluster",
                "segment": r["store_cluster"],
                "record_count": int(r["record_count"]),
                "avg_volume": round(float(r["avg_volume"]), 2),
                "total_volume": int(r["total_volume"]),
                "avg_revenue_vnd": np.nan,
                "total_revenue_vnd": np.nan,
                "seasonal_index": round(float(r["avg_volume"] / seas_overall_mean), 4),
                "uplift_vs_baseline_pct": round(float((r["avg_volume"] / seas_overall_mean - 1.0) * 100.0), 2),
                "avg_inventory_units": np.nan,
                "inventory_to_sales_ratio": np.nan,
                "avg_stockout_sku": np.nan,
                "stockout_day_rate_pct": np.nan,
                "notes": f"Volume_share={r['share_pct']:.2f}%",
            }
        )

    # Chỉ số mùa vụ theo Tháng trên chuỗi 52 tuần
    seas_month = (
        seas.groupby("month", as_index=False)
        .agg(
            record_count=("actual_sales_volume", "count"),
            week_count=("week_id", "nunique"),
            avg_volume=("actual_sales_volume", "mean"),
            total_volume=("actual_sales_volume", "sum"),
            avg_seasonal_index_col=("seasonal_index", "mean"),
        )
    )
    seas_month["empirical_si"] = seas_month["avg_volume"] / seas_overall_mean
    seas_month["uplift_vs_year_pct"] = (seas_month["empirical_si"] - 1.0) * 100.0
    print("\n[2.6c. Chuỗi Tuần: Chỉ số Mùa vụ theo 12 Tháng (xác định tháng cao điểm & thấp điểm)]")
    print(seas_month.to_string(index=False))
    for _, r in seas_month.iterrows():
        summary_rows.append(
            {
                "dataset": "seasonal_weekly_52w",
                "section": "seasonal_monthly_index",
                "segment": f"Tháng {int(r['month']):02d}",
                "record_count": int(r["record_count"]),
                "avg_volume": round(float(r["avg_volume"]), 2),
                "total_volume": int(r["total_volume"]),
                "avg_revenue_vnd": np.nan,
                "total_revenue_vnd": np.nan,
                "seasonal_index": round(float(r["empirical_si"]), 4),
                "uplift_vs_baseline_pct": round(float(r["uplift_vs_year_pct"]), 2),
                "avg_inventory_units": np.nan,
                "inventory_to_sales_ratio": np.nan,
                "avg_stockout_sku": np.nan,
                "stockout_day_rate_pct": np.nan,
                "notes": f"Weeks={int(r['week_count'])}; Designed_SI_mean={r['avg_seasonal_index_col']:.3f}",
            }
        )

    # Top 10 tuần cao điểm nhất năm
    seas_week = (
        seas.groupby(["week_id", "week_seq", "start_date", "is_holiday_week", "seasonal_index"], as_index=False)
        .agg(
            record_count=("actual_sales_volume", "count"),
            avg_volume=("actual_sales_volume", "mean"),
            total_volume=("actual_sales_volume", "sum"),
            avg_discount_pct=("promotional_discount_pct", "mean"),
        )
    )
    seas_week["empirical_si"] = seas_week["avg_volume"] / seas_overall_mean
    top10_weeks = seas_week.sort_values("total_volume", ascending=False).head(10)
    print("\n[2.6d. Top 10 Tuần cao điểm nhất năm trên chuỗi 52 tuần]")
    print(top10_weeks[["week_id", "start_date", "is_holiday_week", "seasonal_index", "total_volume", "avg_volume", "empirical_si", "avg_discount_pct"]].to_string(index=False))

    # Tác động khuyến mãi trên chuỗi tuần (416 dòng)
    seas_promo = (
        seas.groupby("promotion_active", as_index=False)
        .agg(
            record_count=("actual_sales_volume", "count"),
            avg_volume=("actual_sales_volume", "mean"),
            total_volume=("actual_sales_volume", "sum"),
            avg_discount_pct=("promotional_discount_pct", "mean"),
        )
    )
    sp0 = float(seas_promo.loc[seas_promo["promotion_active"] == 0, "avg_volume"].iloc[0])
    seas_promo["uplift_pct"] = (seas_promo["avg_volume"] / sp0 - 1.0) * 100.0
    print("\n[2.6e. Tác động Khuyến mãi trên chuỗi 52 tuần (416 dòng)]")
    print(seas_promo.to_string(index=False))

    # Phân rã theo ngành hàng trên chuỗi tuần
    seas_cat = (
        seas.groupby(["category_name", "is_holiday_week"], as_index=False)
        .agg(avg_volume=("actual_sales_volume", "mean"), total_volume=("actual_sales_volume", "sum"))
        .pivot(index="category_name", columns="is_holiday_week", values="avg_volume")
        .rename(columns={0: "normal_week_mean", 1: "holiday_week_mean"})
        .reset_index()
    )
    seas_cat["holiday_uplift_pct"] = (seas_cat["holiday_week_mean"] / seas_cat["normal_week_mean"] - 1.0) * 100.0
    print("\n[2.6f. Tăng trưởng Tuần Lễ/Tết theo 4 Ngành hàng]")
    print(seas_cat.to_string(index=False))

    # Xuất tệp tổng hợp outputs/wincommerce_m1_summary_metrics.csv
    summary_df = pd.DataFrame(summary_rows)
    out_summary_path.parent.mkdir(parents=True, exist_ok=True)
    summary_df.to_csv(out_summary_path, index=False, encoding="utf-8")
    print(f"\n-> Đã xuất bảng tổng hợp chỉ số mùa vụ & hiệu suất cụm tại: {out_summary_path} ({len(summary_df)} dòng)")

    return {
        "dow_stats": dow_stats,
        "wknd_stats": wknd_stats,
        "promo_stats": promo_stats,
        "regime_stats": regime_stats,
        "cluster_stats": cluster_stats,
        "cl_promo": cl_promo,
        "pos_month_stats": pos_month_stats,
        "hol_stats": hol_stats,
        "seas_month": seas_month,
        "seas_week": seas_week,
        "summary_df": summary_df,
    }


def plot_chart1_decomposition(decomp: pd.DataFrame, imputed_df: pd.DataFrame, out_path: Path) -> None:
    """Biểu đồ 1: Phân rã chuỗi thời gian 4 tầng (Observed, Trend, Seasonal, Residual)."""
    fig, axes = plt.subplots(4, 1, figsize=(14, 11.5), sharex=True, dpi=220)
    fig.patch.set_facecolor("#FFFFFF")

    dates = decomp["date"]
    tet_dates = decomp.loc[decomp["is_tet_peak"] == 1, "date"]
    tet_start, tet_end = tet_dates.min(), tet_dates.max()

    # Tầng 1: Observed
    ax = axes[0]
    ax.axvspan(tet_start, tet_end, color=COLOR_LIGHT_RED, alpha=0.8, label="Cao điểm Tết (is_tet_peak = 1)")
    ax.plot(dates, decomp["observed"], color=COLOR_NAVY, linewidth=1.25, label="Sản lượng thực tế (đã làm sạch)")
    imp_dates = pd.to_datetime(imputed_df["date"])
    imp_vals = imputed_df["imputed_daily_units_sold"].values
    ax.scatter(imp_dates, imp_vals, color=COLOR_AMBER, edgecolor="#FFFFFF", s=55, zorder=5, linewidth=0.9, label="5 ngày đã nội suy")

    peak_idx = decomp["observed"].idxmax()
    peak_d, peak_v = decomp.loc[peak_idx, "date"], decomp.loc[peak_idx, "observed"]
    ax.annotate(
        f"Đỉnh năm: {int(peak_v)} đv\n({peak_d.strftime('%d/%m/%Y')} - WMT_HN_01)",
        xy=(peak_d, peak_v),
        xytext=(peak_d + pd.Timedelta(days=26), peak_v - 75),
        fontsize=8.8,
        fontweight="bold",
        color=COLOR_RED,
        arrowprops=dict(arrowstyle="->", color=COLOR_RED, lw=1.2),
        bbox=dict(boxstyle="round,pad=0.3", fc="#FFF5F5", ec=COLOR_RED, lw=0.8),
    )
    ax.set_ylabel("Sản lượng\n(đơn vị/ngày)", fontsize=9.5, fontweight="bold")
    ax.set_title("1. Chuỗi thực tế (Observed) — 365 ngày năm 2024", loc="left", fontsize=10.5, fontweight="bold", pad=6)
    ax.legend(loc="upper right", frameon=True, facecolor="#FFFFFF", edgecolor="#CBD5E1", fontsize=8.5, ncol=3)
    ax.grid(True, axis="y")
    ax.spines[["top", "right"]].set_visible(False)

    # Tầng 2: Trend (CMA-21)
    ax = axes[1]
    ax.axvspan(tet_start, tet_end, color=COLOR_LIGHT_RED, alpha=0.8)
    ax.plot(dates, decomp["trend"], color=COLOR_TEAL, linewidth=2.2, label="Xu hướng dài hạn (CMA-21 ngày)")
    valid_t = decomp.dropna(subset=["trend"])
    t_max_idx = valid_t["trend"].idxmax()
    t_mean = valid_t["trend"].mean()
    ax.axhline(t_mean, color=COLOR_SLATE, linestyle=":", linewidth=1.1, label=f"TB Trend cả năm: {t_mean:.1f} đv/ngày")
    ax.annotate(
        f"Đỉnh Trend Tết: {valid_t.loc[t_max_idx, 'trend']:.1f} đv/ngày",
        xy=(valid_t.loc[t_max_idx, "date"], valid_t.loc[t_max_idx, "trend"]),
        xytext=(valid_t.loc[t_max_idx, "date"] + pd.Timedelta(days=30), valid_t.loc[t_max_idx, "trend"] - 15),
        fontsize=8.8,
        fontweight="bold",
        color=COLOR_TEAL,
        arrowprops=dict(arrowstyle="->", color=COLOR_TEAL, lw=1.2),
        bbox=dict(boxstyle="round,pad=0.25", fc="#F0FDFA", ec=COLOR_TEAL, lw=0.8),
    )
    ax.set_ylabel("Xu hướng\n(đơn vị/ngày)", fontsize=9.5, fontweight="bold")
    ax.set_title("2. Thành phần Xu hướng dài hạn (Trend — Trung bình trượt có tâm 21 ngày)", loc="left", fontsize=10.5, fontweight="bold", pad=6)
    ax.legend(loc="upper right", frameon=True, facecolor="#FFFFFF", edgecolor="#CBD5E1", fontsize=8.5)
    ax.grid(True, axis="y")
    ax.spines[["top", "right"]].set_visible(False)

    # Tầng 3: Seasonal (Weekly Multiplicative Index)
    ax = axes[2]
    ax.axvspan(tet_start, tet_end, color=COLOR_LIGHT_RED, alpha=0.5)
    ax.axhline(1.0, color=COLOR_SLATE, linestyle="--", linewidth=1.0, label="Đường nền (Index = 1.00)")
    ax.plot(dates, decomp["seasonal"], color=COLOR_AMBER, linewidth=1.25, label="Chỉ số mùa vụ chu kỳ 7 ngày (T2–CN)")
    s_max, s_min = decomp["seasonal"].max(), decomp["seasonal"].min()
    ax.text(
        0.015,
        0.86,
        f"Biên độ mùa vụ tuần: {s_min:.3f} (ngày thường thấp nhất)  →  {s_max:.3f} (cuối tuần cao nhất)",
        transform=ax.transAxes,
        fontsize=8.6,
        fontweight="bold",
        color="#92400E",
        bbox=dict(boxstyle="round,pad=0.3", fc="#FFFBEB", ec=COLOR_AMBER, lw=0.8),
    )
    ax.set_ylim(s_min - 0.08, s_max + 0.12)
    ax.set_ylabel("Chỉ số mùa vụ\n(Hệ số nhân)", fontsize=9.5, fontweight="bold")
    ax.set_title("3. Thành phần Mùa vụ chu kỳ tuần (Seasonal — Multiplicative Index)", loc="left", fontsize=10.5, fontweight="bold", pad=6)
    ax.legend(loc="upper right", frameon=True, facecolor="#FFFFFF", edgecolor="#CBD5E1", fontsize=8.5)
    ax.grid(True, axis="y")
    ax.spines[["top", "right"]].set_visible(False)

    # Tầng 4: Residual
    ax = axes[3]
    ax.axvspan(tet_start, tet_end, color=COLOR_LIGHT_RED, alpha=0.5)
    ax.axhline(1.0, color=COLOR_SLATE, linestyle="--", linewidth=1.0, label="Mức cân bằng (Residual = 1.00)")
    valid_r = decomp.dropna(subset=["residual"])
    ax.vlines(valid_r["date"], 1.0, valid_r["residual"], color=COLOR_SLATE, alpha=0.45, linewidth=0.9)
    # Tô màu theo cụm cửa hàng để giải thích cấu trúc nhiễu định kỳ do luân phiên 3 cửa hàng
    cluster_colors = {
        "Urban_Supermarket": COLOR_RED,
        "Residential_MiniMart": COLOR_NAVY,
        "Suburban_Store": COLOR_TEAL,
    }
    for cl, col_hex in cluster_colors.items():
        sub = valid_r[valid_r["store_cluster"] == cl]
        ax.scatter(sub["date"], sub["residual"], color=col_hex, s=14, alpha=0.85, label=f"Residual: {cl}", zorder=4)

    ax.set_ylabel("Phần dư\n(Tỷ số Y / (T×S))", fontsize=9.5, fontweight="bold")
    ax.set_title("4. Thành phần Nhiễu & Biến động bất thường (Residual — Phân tầng theo Cụm cửa hàng)", loc="left", fontsize=10.5, fontweight="bold", pad=6)
    ax.legend(loc="upper right", frameon=True, facecolor="#FFFFFF", edgecolor="#CBD5E1", fontsize=8.0, ncol=4)
    ax.grid(True, axis="y")
    ax.spines[["top", "right"]].set_visible(False)

    ax.xaxis.set_major_locator(mdates.MonthLocator(interval=1))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("T%m/%Y"))
    plt.setp(ax.get_xticklabels(), rotation=25, ha="right", fontsize=8.8)

    fig.suptitle(
        "WINCOMMERCE — PHÂN RÃ CHUỖI THỜI GIAN NHU CẦU POS HÀNG NGÀY (MÔ HÌNH MULTIPLICATIVE, NĂM 2024)",
        fontsize=13,
        fontweight="bold",
        color=COLOR_NAVY,
        y=0.985,
    )
    fig.tight_layout(rect=[0, 0.01, 1, 0.965])
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=220, facecolor="#FFFFFF")
    plt.close(fig)
    print(f"-> Đã lưu biểu đồ 1: {out_path}")


def plot_chart2_seasonal_index(
    dow_stats: pd.DataFrame,
    wknd_stats: pd.DataFrame,
    hol_stats: pd.DataFrame,
    seas_month: pd.DataFrame,
    out_path: Path,
) -> None:
    """Biểu đồ 2: Chỉ số mùa vụ theo Thứ trong tuần (POS 365 ngày) & Tuần Lễ/Tết vs Tháng (Seasonal 52 tuần)."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.2, 6.4), dpi=220, gridspec_kw={"width_ratios": [1.05, 1.25]})
    fig.patch.set_facecolor("#FFFFFF")

    # --- Panel Trái: Chỉ số mùa vụ theo Thứ trong tuần ---
    days = dow_stats["day_name"].tolist()
    si_vals = dow_stats["seasonal_index_decomp"].values
    bar_colors = [COLOR_RED if i >= 5 else COLOR_NAVY for i in range(7)]

    bars = ax1.bar(days, si_vals, color=bar_colors, width=0.62, edgecolor="#FFFFFF", linewidth=0.8, zorder=3)
    ax1.axhline(1.0, color=COLOR_SLATE, linestyle="--", linewidth=1.2, zorder=2, label="Mức nền trung bình tuần (1.00)")

    for bar, val in zip(bars, si_vals):
        pct = (val - 1.0) * 100.0
        sign_txt = f"{val:.3f}\n({pct:+.1f}%)"
        ax1.text(
            bar.get_x() + bar.get_width() / 2.0,
            val + 0.018,
            sign_txt,
            ha="center",
            va="bottom",
            fontsize=8.3,
            fontweight="bold",
            color=COLOR_RED if val > 1.05 else COLOR_NAVY,
        )

    wk_vol_uplift = float(wknd_stats.loc[wknd_stats["is_weekend"] == 1, "vol_uplift_vs_weekday_pct"].iloc[0])
    wk_rev_uplift = float(wknd_stats.loc[wknd_stats["is_weekend"] == 1, "rev_uplift_vs_weekday_pct"].iloc[0])
    wknd_mean = float(wknd_stats.loc[wknd_stats["is_weekend"] == 1, "avg_volume"].iloc[0])
    wkdy_mean = float(wknd_stats.loc[wknd_stats["is_weekend"] == 0, "avg_volume"].iloc[0])

    ax1.text(
        0.03,
        0.95,
        f"Cuối tuần (T7–CN): {wknd_mean:.1f} đv/ngày\n"
        f"Ngày thường (T2–T6): {wkdy_mean:.1f} đv/ngày\n"
        f"Tăng trưởng cuối tuần: +{wk_vol_uplift:.1f}% sản lượng | +{wk_rev_uplift:.1f}% doanh thu",
        transform=ax1.transAxes,
        va="top",
        ha="left",
        fontsize=8.6,
        color="#1E293B",
        bbox=dict(boxstyle="round,pad=0.4", fc="#F8FAFC", ec=COLOR_NAVY, lw=0.9),
    )

    ax1.set_ylim(0, max(si_vals) + 0.30)
    ax1.set_ylabel("Chỉ số Mùa vụ (Seasonal Index)", fontsize=10, fontweight="bold")
    ax1.set_title("A. Chỉ số Mùa vụ theo Thứ trong tuần\n(Chuỗi POS 365 ngày đã làm sạch)", fontsize=11, fontweight="bold", color=COLOR_NAVY, pad=10)
    ax1.grid(True, axis="y", zorder=0)
    ax1.spines[["top", "right"]].set_visible(False)

    # --- Panel Phải: Chỉ số mùa vụ theo Tháng (52 tuần) + Inset so sánh Tuần Lễ/Tết vs Tuần thường ---
    months = [f"T{int(m):02d}" for m in seas_month["month"]]
    m_si = seas_month["empirical_si"].values
    m_colors = [
        COLOR_RED if v >= 1.20 else (COLOR_AMBER if v >= 1.03 else (COLOR_SLATE if v <= 0.92 else COLOR_TEAL))
        for v in m_si
    ]

    bars2 = ax2.bar(months, m_si, color=m_colors, width=0.64, edgecolor="#FFFFFF", linewidth=0.8, zorder=3)
    ax2.axhline(1.0, color=COLOR_SLATE, linestyle="--", linewidth=1.2, zorder=2)

    for bar, val in zip(bars2, m_si):
        ax2.text(
            bar.get_x() + bar.get_width() / 2.0,
            val + 0.018,
            f"{val:.2f}",
            ha="center",
            va="bottom",
            fontsize=8.2,
            fontweight="bold",
            color=COLOR_RED if val >= 1.20 else "#1E293B",
        )

    # Chú thích đỉnh Tết T01
    ax2.annotate(
        "Cao điểm Tết (T01)\nIndex = 1.31 (+31.3%)\nĐỉnh tuần W2024_15",
        xy=(0, m_si[0]),
        xytext=(1.15, 1.48),
        fontsize=8.3,
        fontweight="bold",
        color=COLOR_RED,
        arrowprops=dict(arrowstyle="->", color=COLOR_RED, lw=1.1),
        bbox=dict(boxstyle="round,pad=0.3", fc="#FFF5F5", ec=COLOR_RED, lw=0.8),
    )

    # Biểu đồ nhỏ (Inset) so sánh trực tiếp Tuần Lễ/Tết vs Tuần thường (Control Totals)
    hol_mean = float(hol_stats.loc[hol_stats["is_holiday_week"] == 1, "avg_volume"].iloc[0])
    norm_mean = float(hol_stats.loc[hol_stats["is_holiday_week"] == 0, "avg_volume"].iloc[0])
    hol_uplift = float(hol_stats.loc[hol_stats["is_holiday_week"] == 1, "uplift_vs_normal_pct"].iloc[0])

    inset = ax2.inset_axes([0.54, 0.66, 0.43, 0.29])
    inset.set_facecolor("#F8FAFC")
    inset.set_zorder(10)
    in_labels = ["Tuần thường\n(45 tuần)", "Tuần Lễ/Tết\n(7 tuần)"]
    in_vals = [norm_mean, hol_mean]
    in_bars = inset.bar([0, 1], in_vals, color=[COLOR_NAVY, COLOR_RED], width=0.56, zorder=3)
    for ib, iv, lbl in zip(in_bars, in_vals, in_labels):
        inset.text(ib.get_x() + ib.get_width() / 2.0, iv + 110, f"{iv:,.1f}", ha="center", va="bottom", fontsize=8.4, fontweight="bold", color="#1E293B")
        inset.text(ib.get_x() + ib.get_width() / 2.0, iv * 0.48, lbl, ha="center", va="center", fontsize=8.0, fontweight="bold", color="#FFFFFF")
    inset.set_xticks([])
    inset.set_ylim(0, max(in_vals) * 1.32)
    inset.set_title(f"So sánh Lễ/Tết vs Thường: +{hol_uplift:.2f}%", fontsize=8.6, fontweight="bold", color=COLOR_RED, pad=5)
    inset.tick_params(axis="y", labelsize=7.8)
    inset.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x/1000:.1f}k"))
    inset.grid(True, axis="y", zorder=0)
    inset.spines[["top", "right"]].set_visible(False)

    ax2.set_ylim(0, 1.98)
    ax2.set_ylabel("Chỉ số Mùa vụ theo Tháng (Empirical SI)", fontsize=10, fontweight="bold")
    ax2.set_title("B. Chỉ số Mùa vụ theo Tháng & Tuần Lễ/Tết vs Tuần thường\n(Chuỗi doanh số 52 tuần — 416 dòng)", fontsize=11, fontweight="bold", color=COLOR_NAVY, pad=10)
    ax2.grid(True, axis="y", zorder=0)
    ax2.spines[["top", "right"]].set_visible(False)

    fig.suptitle(
        "WINCOMMERCE — CHỈ SỐ MÙA VỤ ĐỊNH LƯỢNG (THEO THỨ TRONG TUẦN, THÁNG & TUẦN LỄ/TẾT)",
        fontsize=13,
        fontweight="bold",
        color=COLOR_NAVY,
        y=0.985,
    )
    fig.tight_layout(rect=[0, 0.01, 1, 0.945])
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=220, facecolor="#FFFFFF")
    plt.close(fig)
    print(f"-> Đã lưu biểu đồ 2: {out_path}")


def plot_chart3_cluster_promo_impact(
    cluster_stats: pd.DataFrame,
    regime_stats: pd.DataFrame,
    promo_stats: pd.DataFrame,
    out_path: Path,
) -> None:
    """Biểu đồ 3: Hiệu suất bán hàng & Tồn kho/Bán hàng theo Cụm cửa hàng + Tác động Khuyến mãi."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.4, 6.5), dpi=220, gridspec_kw={"width_ratios": [1.08, 1.18]})
    fig.patch.set_facecolor("#FFFFFF")

    # --- Panel Trái: Cụm cửa hàng (Sản lượng TB, Tồn kho TB, Tỷ lệ Tồn kho/Bán hàng & Stockout) ---
    clusters = cluster_stats["store_cluster"].tolist()
    short_cl = [c.replace("_", "\n") for c in clusters]
    x = np.arange(len(clusters))
    w = 0.34

    sales_v = cluster_stats["avg_volume"].values
    inv_v = cluster_stats["avg_inventory_units"].values
    i2s_v = cluster_stats["inventory_to_sales_ratio"].values
    so_rate_v = cluster_stats["stockout_day_rate_pct"].values
    so_mean_v = cluster_stats["avg_stockout_sku"].values

    b1 = ax1.bar(x - w / 2, sales_v, width=w, color=COLOR_NAVY, label="Sản lượng bán TB (đv/ngày)", zorder=3)
    b2 = ax1.bar(x + w / 2, inv_v, width=w, color=COLOR_TEAL, alpha=0.88, label="Tồn kho TB (đv/ngày)", zorder=3)

    for bar, val in zip(b1, sales_v):
        ax1.text(bar.get_x() + bar.get_width() / 2, val + 14, f"{val:.1f}", ha="center", va="bottom", fontsize=8.5, fontweight="bold", color=COLOR_NAVY)
    for bar, val in zip(b2, inv_v):
        ax1.text(bar.get_x() + bar.get_width() / 2, val + 14, f"{val:.1f}", ha="center", va="bottom", fontsize=8.5, fontweight="bold", color=COLOR_TEAL)

    ax1.set_xticks(x)
    ax1.set_xticklabels(short_cl, fontsize=9.2, fontweight="bold")
    ax1.set_ylabel("Số lượng (đơn vị/ngày)", fontsize=9.8, fontweight="bold")
    ax1.set_ylim(0, 1080)
    ax1.grid(True, axis="y", zorder=0)
    ax1.spines[["top"]].set_visible(False)

    # Trục phụ: Tỷ lệ Tồn kho / Bán hàng (DOS) đặt phía trên các cột để không che số liệu
    ax1_r = ax1.twinx()
    ax1_r.plot(x, i2s_v, color=COLOR_RED, marker="o", markersize=8, linewidth=2.2, label="Tỷ lệ Tồn kho / Bán hàng (DOS)", zorder=5)
    for xi, ratio, sor, som in zip(x, i2s_v, so_rate_v, so_mean_v):
        ax1_r.annotate(
            f"DOS: {ratio:.2f}x\nĐứt hàng: {sor:.1f}% ngày\n({som:.2f} SKU/ngày)",
            xy=(xi, ratio),
            xytext=(xi, ratio + 0.09),
            ha="center",
            va="bottom",
            fontsize=7.9,
            fontweight="bold",
            color=COLOR_RED,
            bbox=dict(boxstyle="round,pad=0.25", fc="#FFF5F5", ec=COLOR_RED, lw=0.75),
        )
    ax1_r.set_ylabel("Tỷ lệ Tồn kho / Bán hàng (lần | DOS)", fontsize=9.5, fontweight="bold", color=COLOR_RED)
    ax1_r.set_ylim(0.20, 1.98)
    ax1_r.spines[["top"]].set_visible(False)

    # Gộp legend đặt gọn ở góc trên bên phải phía trên các hộp chú thích
    h1, l1 = ax1.get_legend_handles_labels()
    h2, l2 = ax1_r.get_legend_handles_labels()
    ax1.legend(h1 + h2, l1 + l2, loc="upper center", bbox_to_anchor=(0.5, 1.0), frameon=True, facecolor="#FFFFFF", edgecolor="#CBD5E1", fontsize=8.0, ncol=3)
    ax1.set_title("A. Hiệu suất Bán hàng, Tồn kho/Bán hàng (DOS) & Đứt hàng\ntheo Cụm cửa hàng (365 ngày POS)", fontsize=10.8, fontweight="bold", color=COLOR_NAVY, pad=12)

    # --- Panel Phải: Tác động Khuyến mãi theo 4 chế độ vận hành (tách hiệu ứng Cuối tuần & Tết) ---
    reg_labels = [
        "Ngày thường\nKhông KM\n(n=246)",
        "Cuối tuần\nKhông KM\n(n=66)",
        "Cuối tuần\nCó KM (ngoài Tết)\n(n=34)",
        "Cao điểm Tết\nCó KM\n(n=19)",
    ]
    reg_vol = regime_stats["avg_volume"].values
    reg_rev_m = regime_stats["avg_revenue_vnd"].values / 1e6  # triệu VND
    reg_so = regime_stats["avg_stockout_sku"].values
    reg_colors = [COLOR_SLATE, COLOR_NAVY, COLOR_AMBER, COLOR_RED]

    xr = np.arange(len(reg_labels))
    bars_r = ax2.bar(xr, reg_vol, color=reg_colors, width=0.56, edgecolor="#FFFFFF", linewidth=0.9, zorder=3)

    for bar, vol, rev, so in zip(bars_r, reg_vol, reg_rev_m, reg_so):
        ax2.text(
            bar.get_x() + bar.get_width() / 2.0,
            vol + 14,
            f"{vol:.1f} đv\n({rev:.1f} trđ)\nĐứt: {so:.2f} SKU",
            ha="center",
            va="bottom",
            fontsize=8.2,
            fontweight="bold",
            color="#1E293B",
        )

    # Mũi tên chú thích hiệu ứng Khuyến mãi thuần (Bar 1 -> Bar 2)
    net_vol_lift = (reg_vol[2] / reg_vol[1] - 1.0) * 100.0
    net_rev_lift = (reg_rev_m[2] / reg_rev_m[1] - 1.0) * 100.0
    overall_p_lift = float(promo_stats.loc[promo_stats["promotion_active"] == 1, "vol_uplift_pct"].iloc[0])
    overall_r_lift = float(promo_stats.loc[promo_stats["promotion_active"] == 1, "rev_uplift_pct"].iloc[0])

    ax2.annotate(
        f"KM thuần (giảm giá -9.5%):\nSản lượng {net_vol_lift:+.1f}% | DT {net_rev_lift:+.1f}%",
        xy=(2, reg_vol[2] + 95),
        xytext=(1.05, 650),
        fontsize=8.4,
        fontweight="bold",
        color="#92400E",
        arrowprops=dict(arrowstyle="->", color=COLOR_AMBER, lw=1.3),
        bbox=dict(boxstyle="round,pad=0.35", fc="#FFFBEB", ec=COLOR_AMBER, lw=0.9),
    )

    ax2.text(
        0.02,
        0.97,
        f"Tổng thể KM (53 ngày) vs Không KM (312 ngày):\n"
        f"• Sản lượng: {overall_p_lift:+.1f}%  |  Doanh thu: {overall_r_lift:+.1f}%\n"
        f"• Lưu ý: 100% ngày KM ngoài Tết rơi vào Cuối tuần",
        transform=ax2.transAxes,
        va="top",
        ha="left",
        fontsize=8.1,
        color="#1E293B",
        bbox=dict(boxstyle="round,pad=0.35", fc="#F8FAFC", ec="#94A3B8", lw=0.8),
    )

    ax2.set_xticks(xr)
    ax2.set_xticklabels(reg_labels, fontsize=8.8, fontweight="bold")
    ax2.set_ylabel("Sản lượng bán trung bình (đơn vị/ngày)", fontsize=9.8, fontweight="bold")
    ax2.set_ylim(0, 880)
    ax2.grid(True, axis="y", zorder=0)
    ax2.spines[["top", "right"]].set_visible(False)
    ax2.set_title("B. Tác động Khuyến mãi & Mùa vụ lên Sản lượng, Doanh thu & Đứt hàng\n(Tách hiệu ứng Cuối tuần, KM thuần và Cao điểm Tết)", fontsize=10.8, fontweight="bold", color=COLOR_NAVY, pad=10)

    fig.suptitle(
        "WINCOMMERCE — PHÂN TÍCH HIỆU SUẤT CỤM CỬA HÀNG, TỒN KHO & TÁC ĐỘNG KHUYẾN MÃI",
        fontsize=13,
        fontweight="bold",
        color=COLOR_NAVY,
        y=0.985,
    )
    fig.tight_layout(rect=[0, 0.01, 1, 0.945])
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=220, facecolor="#FFFFFF")
    plt.close(fig)
    print(f"-> Đã lưu biểu đồ 3: {out_path}")


def main() -> None:
    base_dir = resolve_base_dir()
    out_dir = base_dir / "outputs"
    charts_dir = out_dir / "charts"
    charts_dir.mkdir(parents=True, exist_ok=True)

    pos_raw = pd.read_csv(base_dir / "wincommerce_pos_daily_demand.csv")
    seasonal_df = pd.read_csv(base_dir / "wincommerce_seasonal_sales_series.csv")

    # 1. Tiền xử lý & lưu tệp sạch
    df_clean, imputed_df, _ = preprocess_pos_daily(
        pos_raw,
        out_dir / "wincommerce_pos_daily_demand_clean.csv",
    )

    # 2. Phân rã chuỗi thời gian (Multiplicative Decomposition)
    decomp = classical_multiplicative_decompose(df_clean)

    # 3. Tính toàn bộ Chỉ số mùa vụ & Hiệu suất, xuất CSV tổng hợp
    metrics = compute_all_summary_metrics(
        df_clean,
        decomp,
        seasonal_df,
        out_dir / "wincommerce_m1_summary_metrics.csv",
    )

    # 4. Vẽ và lưu 3 biểu đồ trực quan chất lượng cao
    print("\n" + "=" * 105)
    print("PHẦN 3: XUẤT 3 BIỂU ĐỒ TRỰC QUAN (outputs/charts/)")
    print("=" * 105)
    plot_chart1_decomposition(decomp, imputed_df, charts_dir / "chart1_decomposition.png")
    plot_chart2_seasonal_index(
        metrics["dow_stats"],
        metrics["wknd_stats"],
        metrics["hol_stats"],
        metrics["seas_month"],
        charts_dir / "chart2_seasonal_index.png",
    )
    plot_chart3_cluster_promo_impact(
        metrics["cluster_stats"],
        metrics["regime_stats"],
        metrics["promo_stats"],
        charts_dir / "chart3_cluster_promo_impact.png",
    )

    print("\n==> HOÀN TẤT 100% MILESTONE 1 — BƯỚC 2 (PREPROCESSING, DECOMPOSITION & CHARTS).")


if __name__ == "__main__":
    main()
