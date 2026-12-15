import os
import pandas as pd

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TX_PATH = os.path.join(BASE_DIR, "data", "doji_store_transactions.csv")
TGT_PATH = os.path.join(BASE_DIR, "data", "doji_regional_target.csv")
OUT_CSV = os.path.join(BASE_DIR, "doji_branch_ranking_summary.csv")

df_tx = pd.read_csv(TX_PATH)
df_tgt = pd.read_csv(TGT_PATH)

print("=== 1. PROFILING & CONTROL TOTALS ===")
print(f"Transactions: {df_tx.shape} | Nulls: {df_tx.isna().sum().sum()} | Unique Branches in TX: {df_tx['Branch_ID'].nunique()}")
print(f"Targets     : {df_tgt.shape} | Nulls: {df_tgt.isna().sum().sum()} | Unique Branches in TGT: {df_tgt['Branch_ID'].nunique()}")
tot_rev = df_tx["Transaction_Value"].sum()
tot_tgt = df_tgt["Monthly_Target_VND"].sum()
tot_gp = df_tx["Gross_Profit"].sum()
print(f"SUM(Transaction_Value)  = {tot_rev:,.0f} VND")
print(f"SUM(Monthly_Target_VND) = {tot_tgt:,.0f} VND (Overall Ach = {tot_rev/tot_tgt*100:.2f}%)")
print(f"SUM(Gross_Profit)       = {tot_gp:,.0f} VND (Weighted Margin = {tot_gp/tot_rev*100:.2f}%)")
print(f"MEAN(Satisfaction_Score)= {df_tx['Satisfaction_Score'].mean():.2f} / 5.0")

# Aggregate transactions by Branch_ID
tx_agg = df_tx.groupby("Branch_ID").agg(
    TX_Count=("Transaction_ID", "count"),
    Actual_Revenue_VND=("Transaction_Value", "sum"),
    Gross_Profit_VND=("Gross_Profit", "sum"),
    Avg_Satisfaction=("Satisfaction_Score", "mean"),
).reset_index()

# Join with regional target
merged = df_tgt[["Branch_ID", "Branch_Name", "Region", "Province", "Store_Tier", "Monthly_Target_VND"]].merge(
    tx_agg, on="Branch_ID", how="left"
)
merged["TX_Count"] = merged["TX_Count"].fillna(0).astype(int)
merged["Actual_Revenue_VND"] = merged["Actual_Revenue_VND"].fillna(0)
merged["Gross_Profit_VND"] = merged["Gross_Profit_VND"].fillna(0)
merged["Revenue_Gap_VND"] = merged["Actual_Revenue_VND"] - merged["Monthly_Target_VND"]
merged["Achievement_Pct"] = (merged["Actual_Revenue_VND"] / merged["Monthly_Target_VND"] * 100).round(2)
merged["Gross_Margin_Pct"] = (merged["Gross_Profit_VND"] / merged["Actual_Revenue_VND"].replace(0, pd.NA) * 100).round(2)

def classify(ach):
    if ach >= 100.0:
        return "Vuot chi tieu (>=100%)"
    elif ach >= 80.0:
        return "Can dat (80-99%)"
    return "Can canh bao (<80%)"

merged["Performance_Tier"] = merged["Achievement_Pct"].apply(classify)
merged = merged.sort_values("Achievement_Pct", ascending=False).reset_index(drop=True)
merged["Rank"] = merged.index + 1

# Filter active branches with transactions vs all 30
active = merged[merged["TX_Count"] > 0].copy()
merged.to_csv(OUT_CSV, index=False, encoding="utf-8-sig")

print(f"\n=== 2. ACTIVE BRANCHES WITH TRANSACTIONS (count={len(active)}) ===")
print(active[["Rank", "Branch_ID", "Branch_Name", "Region", "Actual_Revenue_VND", "Monthly_Target_VND", "Revenue_Gap_VND", "Achievement_Pct", "Gross_Profit_VND", "Gross_Margin_Pct", "Performance_Tier"]].to_string(index=False))

print("\n=== 3. PERFORMANCE TIER DISTRIBUTION (ALL 30 vs ACTIVE) ===")
print("Active branches:\n", active["Performance_Tier"].value_counts().to_string())
print("All 30 branches:\n", merged["Performance_Tier"].value_counts().to_string())
print(f"Branches with 0 transactions: {(merged['TX_Count'] == 0).sum()} -> {merged[merged['TX_Count']==0]['Branch_ID'].tolist()}")

print("\n=== 4. PRODUCT LINE MARGIN IN DOJI TRANSACTIONS ===")
print(df_tx.groupby("Product_Line").agg(Orders=("Transaction_ID", "count"), Revenue=("Transaction_Value", "sum"), Gross_Profit=("Gross_Profit", "sum")).assign(Margin_Pct=lambda d: (d["Gross_Profit"]/d["Revenue"]*100).round(2)).sort_values("Gross_Profit", ascending=False).to_string())

