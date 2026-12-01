import pandas as pd
import numpy as np
import re
import sys

# Ensure UTF-8 output on Windows consoles
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ORDERS_PATH = "highlands_store_orders.csv"
WEATHER_PATH = "highlands_daily_weather.csv"

print("=" * 80)
print("BƯỚC 1: TIỀN KIỂM TRA & ĐỐI SOÁT DỮ LIỆU (DATA AUDIT & CONTROL TOTALS)")
print("=" * 80)

# 1. Load datasets
orders = pd.read_csv(ORDERS_PATH)
weather = pd.read_csv(WEATHER_PATH)

print("\n[1] KÍCH THƯỚC DỮ LIỆU (SHAPE) & KIỂU DỮ LIỆU (DTYPES)")
print("-" * 80)
print(f"1. highlands_store_orders.csv: shape = {orders.shape} ({orders.shape[0]} dòng, {orders.shape[1]} cột)")
print(orders.dtypes.to_string())
print("\n5 dòng đầu orders:")
print(orders.head(5).to_string())

print(f"\n2. highlands_daily_weather.csv: shape = {weather.shape} ({weather.shape[0]} dòng, {weather.shape[1]} cột)")
print(weather.dtypes.to_string())
print("\n5 dòng đầu weather:")
print(weather.head(5).to_string())

# 2. Date/time format check
print("\n[2] KIỂM TRA ĐỊNH DẠNG NGÀY GIỜ (DATETIME VALIDATION)")
print("-" * 80)
ts_pattern = re.compile(r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}$")
ts_matches = orders["order_timestamp"].astype(str).apply(lambda x: bool(ts_pattern.match(x)))
orders["order_dt"] = pd.to_datetime(orders["order_timestamp"], format="%Y-%m-%d %H:%M:%S", errors="coerce")
print(f"- orders['order_timestamp'] khớp chuẩn 'YYYY-MM-DD HH:MM:SS': {ts_matches.sum()}/{len(orders)}")
print(f"- Số bản ghi parse lỗi (NaT): {orders['order_dt'].isna().sum()}")
print(f"- Khoảng thời gian orders: {orders['order_dt'].min()} -> {orders['order_dt'].max()}")
print(f"- Số ngày duy nhất trong orders: {orders['order_dt'].dt.date.nunique()}")

if "record_date" in weather.columns:
    date_pattern = re.compile(r"^\d{4}-\d{2}-\d{2}$")
    date_matches = weather["record_date"].astype(str).apply(lambda x: bool(date_pattern.match(x)))
    weather["record_dt"] = pd.to_datetime(weather["record_date"], format="%Y-%m-%d", errors="coerce")
    print(f"- weather['record_date'] khớp chuẩn 'YYYY-MM-DD': {date_matches.sum()}/{len(weather)}")
    print(f"- Số bản ghi parse lỗi (NaT): {weather['record_dt'].isna().sum()}")
    print(f"- Khoảng thời gian weather: {weather['record_dt'].min().date()} -> {weather['record_dt'].max().date()}")
    print(f"- Số ngày duy nhất trong weather: {weather['record_dt'].dt.date.nunique()}")
else:
    print(f"- CẢNH BÁO: Không tìm thấy cột 'record_date'. Các cột hiện có: {list(weather.columns)}")

# 3. Missing values & Duplicates
print("\n[3] KIỂM TRA GIÁ TRỊ THIẾU (NULL/NaN) & TRÙNG LẶP (DUPLICATES)")
print("-" * 80)
print("- Missing values trong orders:")
print(orders.drop(columns=["order_dt"]).isna().sum().to_string())
print(f"  => Tổng số ô thiếu (orders): {orders.drop(columns=['order_dt']).isna().sum().sum()}")

print("\n- Missing values trong weather:")
weather_raw_cols = [c for c in weather.columns if c != "record_dt"]
print(weather[weather_raw_cols].isna().sum().to_string())
print(f"  => Tổng số ô thiếu (weather): {weather[weather_raw_cols].isna().sum().sum()}")

print("\n- Kiểm tra trùng lặp (Duplicates):")
print(f"  + orders - trùng toàn bộ dòng: {orders.drop(columns=['order_dt']).duplicated().sum()}")
print(f"  + orders - trùng khóa chính 'order_id': {orders['order_id'].duplicated().sum()} (unique order_id = {orders['order_id'].nunique()})")
print(f"  + weather - trùng toàn bộ dòng: {weather[weather_raw_cols].duplicated().sum()}")
if "record_date" in weather.columns and "region" in weather.columns:
    print(f"  + weather - trùng tổ hợp ('record_date', 'region'): {weather.duplicated(subset=['record_date', 'region']).sum()}")

# 4. Schema, Domain & Logic Validation
print("\n[4] KIỂM TRA ĐỐI CHIẾU DANH MỤC & LOGIC NGHIỆP VỤ")
print("-" * 80)
# Store IDs
store_ids = sorted(orders["store_id"].unique())
store_pattern = re.compile(r"^HL_\d{3}$")
valid_stores = orders["store_id"].astype(str).apply(lambda x: bool(store_pattern.match(x))).sum()
print(f"- store_id hợp lệ theo pattern HL_XXX: {valid_stores}/{len(orders)} | Số cửa hàng duy nhất: {len(store_ids)}")
print(f"  Danh sách store_id: {store_ids}")

# Categorical values
for col in ["drink_category", "size", "payment_method", "customer_tier"]:
    if col in orders.columns:
        vc = orders[col].value_counts(dropna=False).to_dict()
        print(f"- {col} ({orders[col].nunique()} giá trị): {vc}")

if "region" in weather.columns:
    print(f"- weather['region'] ({weather['region'].nunique()} giá trị): {weather['region'].value_counts(dropna=False).to_dict()}")

# Check drink_name per category
print("\n- Danh sách đồ uống theo nhóm (drink_category -> drink_name):")
for cat, grp in orders.groupby("drink_category"):
    print(f"  + {cat}: {sorted(grp['drink_name'].unique())}")

# Arithmetic check: total_amount_vnd == quantity * unit_price_vnd
calc_total = orders["quantity"] * orders["unit_price_vnd"]
mismatch = orders[orders["total_amount_vnd"] != calc_total]
print(f"\n- Kiểm tra công thức total_amount_vnd == quantity * unit_price_vnd:")
print(f"  + Số dòng sai lệch: {len(mismatch)}")
if len(mismatch) > 0:
    print(mismatch[["order_id", "quantity", "unit_price_vnd", "total_amount_vnd"]].head(10).to_string())

# 5. Outlier Detection (IQR + Domain rules)
print("\n[5] THỐNG KÊ MÔ TẢ & KIỂM TRA NGOẠI LAI (OUTLIERS)")
print("-" * 80)

def check_outliers(df, col, low_domain=None, high_domain=None, df_name=""):
    s = df[col].dropna()
    q1 = s.quantile(0.25)
    q3 = s.quantile(0.75)
    iqr = q3 - q1
    lb = q1 - 1.5 * iqr
    ub = q3 + 1.5 * iqr
    iqr_out = df[(df[col] < lb) | (df[col] > ub)]
    dom_out_count = 0
    if low_domain is not None and high_domain is not None:
        dom_out = df[(df[col] < low_domain) | (df[col] > high_domain)]
        dom_out_count = len(dom_out)
    print(f"\n  * {df_name}.{col}:")
    print(f"    min={s.min()}, Q1={q1:.2f}, median={s.median():.2f}, mean={s.mean():.2f}, Q3={q3:.2f}, max={s.max()}, std={s.std():.2f}")
    print(f"    IQR={iqr:.2f} | Ngưỡng IQR: [{lb:.2f}, {ub:.2f}] | Số điểm ngoài IQR: {len(iqr_out)}")
    if len(iqr_out) > 0:
        print(f"    Giá trị ngoài IQR (tối đa 10 giá trị duy nhất): {sorted(iqr_out[col].unique())[:10]}")
    if low_domain is not None and high_domain is not None:
        print(f"    Ngưỡng hợp lý nghiệp vụ [{low_domain}, {high_domain}]: Số điểm vi phạm = {dom_out_count}")

check_outliers(orders, "quantity", low_domain=1, high_domain=20, df_name="orders")
check_outliers(orders, "unit_price_vnd", low_domain=10000, high_domain=150000, df_name="orders")
check_outliers(orders, "total_amount_vnd", low_domain=10000, high_domain=1000000, df_name="orders")

for col in weather.select_dtypes(include=[np.number]).columns:
    if col == "avg_temperature_c":
        check_outliers(weather, col, low_domain=5, high_domain=45, df_name="weather")
    elif "rain" in col:
        check_outliers(weather, col, low_domain=0, high_domain=300, df_name="weather")
    else:
        check_outliers(weather, col, df_name="weather")

# Check per-region temperature outliers
if "region" in weather.columns and "avg_temperature_c" in weather.columns:
    print("\n  * Kiểm tra nhiệt độ (avg_temperature_c) theo từng miền:")
    for reg, grp in weather.groupby("region"):
        s = grp["avg_temperature_c"]
        q1, q3 = s.quantile(0.25), s.quantile(0.75)
        iqr = q3 - q1
        lb, ub = q1 - 1.5 * iqr, q3 + 1.5 * iqr
        n_out = ((s < lb) | (s > ub)).sum()
        print(f"    - {reg}: n={len(s)}, min={s.min():.2f}, mean={s.mean():.2f}, max={s.max():.2f}, IQR_bounds=[{lb:.2f}, {ub:.2f}], outliers={n_out}")

# 6. Control Totals
print("\n[6] BẢNG ĐỐI SOÁT CHỈ SỐ (CONTROL TOTALS)")
print("-" * 80)
total_revenue = int(orders["total_amount_vnd"].sum())
total_quantity = int(orders["quantity"].sum())
num_orders = int(orders["order_id"].nunique())
aov = total_revenue / num_orders

print(f"1. Tổng số đơn hàng (order_id duy nhất) : {num_orders:,} đơn (Data Dict: 480)")
print(f"2. Tổng doanh thu (total_amount_vnd)    : {total_revenue:,} VNĐ (Data Dict: 29,883,000 VNĐ)")
print(f"3. Tổng số ly bán ra (quantity)         : {total_quantity:,} ly (Data Dict: 681 ly)")
print(f"4. Giá trị đơn hàng trung bình (AOV)    : {aov:,.2f} VNĐ (làm tròn: {round(aov):,} VNĐ | Data Dict: 62,256 VNĐ)")

print("\n5. Nhiệt độ trung bình (avg_temperature_c) theo 3 miền:")
if "region" in weather.columns and "avg_temperature_c" in weather.columns:
    temp_by_region = weather.groupby("region")["avg_temperature_c"].agg(["count", "mean", "min", "max", "std"])
    print(temp_by_region.to_string())

# Additional verification against Data Dictionary Section 3
print("\n[7] KIỂM TRA BỔ SUNG CÁC CHỈ SỐ THAM CHIẾU TRONG DATA_DICTIONARY.md")
print("-" * 80)
cat_summary = orders.groupby("drink_category").agg(
    orders_count=("order_id", "count"),
    total_qty=("quantity", "sum"),
    total_rev=("total_amount_vnd", "sum")
)
cat_summary["qty_share_%"] = cat_summary["total_qty"] / total_quantity * 100
cat_summary["rev_share_%"] = cat_summary["total_rev"] / total_revenue * 100
print("- Cơ cấu theo nhóm sản phẩm:")
print(cat_summary.to_string())

orders["hour"] = orders["order_dt"].dt.hour
peak_morning = orders["hour"].between(7, 8).sum() # check 7:00-8:59 vs 7:00-9:00
peak_morning_incl9 = ((orders["order_dt"].dt.hour >= 7) & (orders["order_dt"].dt.hour < 9)).sum()
peak_morning_9 = orders["hour"].between(7, 9).sum()
peak_afternoon_excl16 = ((orders["order_dt"].dt.hour >= 14) & (orders["order_dt"].dt.hour < 16)).sum()
peak_afternoon_16 = orders["hour"].between(14, 16).sum()
print(f"\n- Khung giờ cao điểm:")
print(f"  + Sáng [07:00-09:00) & Chiều [14:00-16:00): {peak_morning_incl9 + peak_afternoon_excl16}/{len(orders)} ({(peak_morning_incl9 + peak_afternoon_excl16)/len(orders)*100:.2f}%)")
print(f"  + Giờ 7-9 (inclusive) & Giờ 14-16 (inclusive): {peak_morning_9 + peak_afternoon_16}/{len(orders)} ({(peak_morning_9 + peak_afternoon_16)/len(orders)*100:.2f}%)")

if "rainfall_mm" in weather.columns and "peak_footfall_index" in weather.columns:
    r = weather["rainfall_mm"].corr(weather["peak_footfall_index"])
    print(f"\n- Hệ số tương quan Pearson (rainfall_mm vs peak_footfall_index): r = {r:.4f} (Data Dict: ~ -0.72)")

# 8. Deep-dive sanity checks (Price table, Extreme weather rows, Calendar weekend check)
print("\n[8] KIỂM TRA CHUYÊN SÂU: BẢNG GIÁ NIÊM YẾT, DÒNG NGOẠI LAI THỜI TIẾT & LỊCH CUỐI TUẦN")
print("-" * 80)
price_check = orders.groupby(["drink_category", "drink_name", "size"])["unit_price_vnd"].agg(["count", "nunique", "min", "max"])
inconsistent_prices = price_check[price_check["nunique"] > 1]
print(f"- Kiểm tra tính nhất quán đơn giá theo (drink_name, size): số tổ hợp có >1 mức giá = {len(inconsistent_prices)}")
print(price_check.to_string())

# Check Bakery sizes
bakery_sizes = orders[orders["drink_category"] == "Bakery"]["size"].value_counts().to_dict()
print(f"\n- Phân bổ size trong nhóm Bakery (lưu ý nghiệp vụ): {bakery_sizes}")

# Check extreme weather records
print("\n- Các ngày có điểm ngoài ngưỡng IQR trong highlands_daily_weather.csv:")
extreme_w = weather[
    (weather["avg_temperature_c"] < 21.2) |
    (weather["avg_temperature_c"] > 33.2) |
    (weather["rainfall_mm"] > 24.0) |
    (weather["peak_footfall_index"] < 69.5)
][["record_date", "region", "avg_temperature_c", "rainfall_mm", "weather_condition", "is_weekend", "peak_footfall_index"]]
print(extreme_w.to_string())

# Check weather_condition values
print(f"\n- Phân bổ weather_condition: {weather['weather_condition'].value_counts().to_dict()}")

# Check is_weekend vs actual calendar weekday (Mon=0..Sun=6)
actual_weekend = (weather["record_dt"].dt.dayofweek >= 5).astype(int)
weekend_mismatch = (weather["is_weekend"] != actual_weekend).sum()
print(f"- Kiểm tra is_weekend khớp lịch thực tế tháng 10/2024: số dòng lệch = {weekend_mismatch}")

# Check overlap of join keys between orders and weather
orders_dates = set(orders["order_dt"].dt.date)
weather_dates = set(weather["record_dt"].dt.date)
print(f"- Đối chiếu ngày giữa orders và weather: chỉ có ở orders = {len(orders_dates - weather_dates)}, chỉ có ở weather = {len(weather_dates - orders_dates)}")
print(f"- Cột chung giữa 2 bảng (trước khi trích ngày): {sorted(set(orders.columns) & set(weather.columns))}")

