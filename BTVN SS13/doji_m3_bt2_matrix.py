import os
import pandas as pd

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TX_PATH = r"c:\Users\Admin\Documents\DA301\DA301_S13_BTVN_M2_BT3_NOP_BAI\data\doji_store_transactions.csv"
OUT_MATRIX = os.path.join(BASE_DIR, "doji_product_x_segment_matrix.csv")
OUT_PL = os.path.join(BASE_DIR, "doji_product_line_share.csv")

df = pd.read_csv(TX_PATH)
tot_rev = df["Transaction_Value"].sum()
tot_gp = df["Gross_Profit"].sum()

print("=== 1. BASELINE CONTROL TOTALS ===")
print(f"Rows={len(df)} | Nulls={df.isna().sum().sum()} | Rev={tot_rev:,.0f} | GP={tot_gp:,.0f} | Margin={tot_gp/tot_rev*100:.2f}%")
print("Customer_Segments:", df["Customer_Segment"].unique().tolist())

# 2. Product_Line Share (Rev vs GP)
pl = df.groupby("Product_Line").agg(
    Orders=("Transaction_ID", "count"),
    Transaction_Value=("Transaction_Value", "sum"),
    Gross_Profit=("Gross_Profit", "sum"),
).reset_index()
pl["Rev_Share_Pct"] = (pl["Transaction_Value"] / tot_rev * 100).round(2)
pl["GP_Share_Pct"] = (pl["Gross_Profit"] / tot_gp * 100).round(2)
pl["Actual_Margin_Pct"] = (pl["Gross_Profit"] / pl["Transaction_Value"] * 100).round(2)
pl = pl.sort_values("Gross_Profit", ascending=False)
pl.to_csv(OUT_PL, index=False, encoding="utf-8-sig")

print("\n=== 2. PRODUCT LINE SHARE (REVENUE vs GROSS PROFIT) ===")
print(pl.to_string(index=False))

# 3. Cross Matrix: Product_Line x Customer_Segment
mat = df.groupby(["Product_Line", "Customer_Segment"]).agg(
    Orders=("Transaction_ID", "count"),
    Transaction_Value=("Transaction_Value", "sum"),
    Gross_Profit=("Gross_Profit", "sum"),
    Avg_Satisfaction=("Satisfaction_Score", "mean"),
).reset_index()
mat["Actual_Margin_Pct"] = (mat["Gross_Profit"] / mat["Transaction_Value"] * 100).round(2)
mat["Rev_Share_Pct"] = (mat["Transaction_Value"] / tot_rev * 100).round(2)
mat["GP_Share_Pct"] = (mat["Gross_Profit"] / tot_gp * 100).round(2)
mat["Avg_Satisfaction"] = mat["Avg_Satisfaction"].round(2)
mat = mat.sort_values(["Product_Line", "Transaction_Value"], ascending=[True, False])
mat.to_csv(OUT_MATRIX, index=False, encoding="utf-8-sig")

print("\n=== 3. PRODUCT_LINE x CUSTOMER_SEGMENT MATRIX ===")
print(mat[["Product_Line", "Customer_Segment", "Orders", "Transaction_Value", "Gross_Profit", "Actual_Margin_Pct", "Rev_Share_Pct", "GP_Share_Pct"]].to_string(index=False))

print("\n=== 4. BY CUSTOMER SEGMENT ===")
seg = df.groupby("Customer_Segment").agg(
    Orders=("Transaction_ID", "count"),
    Transaction_Value=("Transaction_Value", "sum"),
    Gross_Profit=("Gross_Profit", "sum"),
).reset_index()
seg["Actual_Margin_Pct"] = (seg["Gross_Profit"] / seg["Transaction_Value"] * 100).round(2)
seg["Rev_Share_Pct"] = (seg["Transaction_Value"] / tot_rev * 100).round(2)
seg["GP_Share_Pct"] = (seg["Gross_Profit"] / tot_gp * 100).round(2)
print(seg.sort_values("Gross_Profit", ascending=False).to_string(index=False))

# 5. Quantify 2 upgrade/cross-sell initiatives
# Initiative 1: Shift 10% of Vang 24K revenue in Wedding_Couple & Walk_In_Retail to Trang suc Cuoi Wedding Land (23.89%)
v24_wc = mat[(mat["Product_Line"] == "Vang 24K") & (mat["Customer_Segment"] == "Wedding_Couple")]["Transaction_Value"].values[0]
v24_margin_wc = mat[(mat["Product_Line"] == "Vang 24K") & (mat["Customer_Segment"] == "Wedding_Couple")]["Actual_Margin_Pct"].values[0] / 100.0
wl_margin_wc = mat[(mat["Product_Line"] == "Trang suc Cuoi Wedding Land") & (mat["Customer_Segment"] == "Wedding_Couple")]["Actual_Margin_Pct"].values[0] / 100.0
shift_amt_1 = v24_wc * 0.15
gp_gain_1 = shift_amt_1 * (wl_margin_wc - v24_margin_wc)

# Initiative 2: Shift 10% of Vang 24K revenue in VIP_Elite (2,976,600,000, margin 5.19%) to Trang suc Kim cuong in VIP_Elite (28.56%)
v24_vip = mat[(mat["Product_Line"] == "Vang 24K") & (mat["Customer_Segment"] == "VIP_Elite")]["Transaction_Value"].values[0]
v24_m_vip = mat[(mat["Product_Line"] == "Vang 24K") & (mat["Customer_Segment"] == "VIP_Elite")]["Actual_Margin_Pct"].values[0] / 100.0
kc_m_vip = mat[(mat["Product_Line"] == "Trang suc Kim cuong") & (mat["Customer_Segment"] == "VIP_Elite")]["Actual_Margin_Pct"].values[0] / 100.0
shift_amt_2 = v24_vip * 0.10
gp_gain_2 = shift_amt_2 * (kc_m_vip - v24_m_vip)

print("\n=== 5. QUANTIFIED UPGRADE SIMULATIONS ===")
print(f"Init 1 (15% Vang 24K Wedding_Couple={v24_wc:,.0f} -> shift {shift_amt_1:,.0f} to Wedding Land {wl_margin_wc*100:.2f}%): +GP = {gp_gain_1:,.0f} VND")
print(f"Init 2 (10% Vang 24K VIP_Elite={v24_vip:,.0f} -> shift {shift_amt_2:,.0f} to Kim cuong {kc_m_vip*100:.2f}%): +GP = {gp_gain_2:,.0f} VND")
print(f"Combined +GP = {gp_gain_1 + gp_gain_2:,.0f} VND")
