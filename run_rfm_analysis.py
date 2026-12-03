"""
E-Commerce Customer Segmentation (RFM Analysis)
Downloads the official UCI Online Retail dataset and creates the full project outputs.

Run:
  python -m pip install -r requirements.txt
  python run_rfm_analysis.py

Outputs are written to ./outputs and ./visuals.
"""
from pathlib import Path
import warnings
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
OUT_DIR = ROOT / "outputs"
VIS_DIR = ROOT / "visuals"
for folder in (DATA_DIR, OUT_DIR, VIS_DIR):
    folder.mkdir(parents=True, exist_ok=True)

UCI_URL = "https://archive.ics.uci.edu/ml/machine-learning-databases/00352/Online%20Retail.xlsx"

def load_data():
    local_candidates = [DATA_DIR / "Online_Retail.xlsx", ROOT / "Online_Retail.xlsx"]
    for path in local_candidates:
        if path.exists():
            print(f"Loading local source: {path}")
            return pd.read_excel(path)
    print("Downloading official UCI Online Retail workbook (about 22.6 MB)...")
    try:
        return pd.read_excel(UCI_URL, engine="openpyxl")
    except Exception as exc:
        raise RuntimeError(
            "Could not download the UCI workbook. Download Online Retail.xlsx from "
            "https://archive.ics.uci.edu/dataset/352/online+retail and place it in "
            "./data/Online_Retail.xlsx, then rerun. Original error: " + str(exc)
        )

def clean_transactions(raw):
    required = {"InvoiceNo","Quantity","InvoiceDate","UnitPrice","CustomerID"}
    missing = required - set(raw.columns)
    if missing:
        raise ValueError(f"Dataset is missing required columns: {sorted(missing)}")
    df = raw.copy()
    df["InvoiceNo"] = df["InvoiceNo"].astype(str).str.strip()
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"], errors="coerce")
    for col in ("Quantity","UnitPrice","CustomerID"):
        df[col] = pd.to_numeric(df[col], errors="coerce")
    before = len(df)
    df = df.dropna(subset=["CustomerID","InvoiceDate","Quantity","UnitPrice"])
    df = df[~df["InvoiceNo"].str.upper().str.startswith("C")]
    df = df[(df["Quantity"] > 0) & (df["UnitPrice"] > 0)]
    df["CustomerID"] = df["CustomerID"].astype("int64").astype(str)
    df["Revenue"] = df["Quantity"] * df["UnitPrice"]
    df = df[df["Revenue"] > 0]
    if df.empty:
        raise ValueError("No valid purchase rows remain after cleaning.")
    print(f"Rows before cleaning: {before:,}; valid purchase rows: {len(df):,}")
    return df

def build_rfm(df):
    snapshot_date = df["InvoiceDate"].max().normalize() + pd.Timedelta(days=1)
    rfm = df.groupby("CustomerID").agg(
        Recency=("InvoiceDate", lambda x: (snapshot_date - x.max().normalize()).days),
        Frequency=("InvoiceNo","nunique"),
        Monetary=("Revenue","sum"),
        LastPurchase=("InvoiceDate","max"),
        Country=("Country","first") if "Country" in df.columns else ("InvoiceNo","first")
    ).reset_index()
    # Rank before qcut prevents duplicate-edge failures on tied values.
    def quintile(values, reverse=False):
        ranks = values.rank(method="first", ascending=True)
        q = pd.qcut(ranks, q=5, labels=False) + 1
        return (6 - q if reverse else q).astype(int)
    rfm["R_Score"] = quintile(rfm["Recency"], reverse=True)
    rfm["F_Score"] = quintile(rfm["Frequency"])
    rfm["M_Score"] = quintile(rfm["Monetary"])
    rfm["RFM_Score"] = rfm[["R_Score","F_Score","M_Score"]].astype(str).agg("".join, axis=1)
    def segment(row):
        r, f, m = row["R_Score"], row["F_Score"], row["M_Score"]
        if r >= 4 and f >= 4 and m >= 4: return "Champions"
        if r >= 3 and f >= 3: return "Loyal Customers"
        if r >= 4 and f <= 2: return "New / Promising"
        if r <= 2 and f >= 3: return "At-Risk"
        if r <= 2 and f <= 2: return "Lost"
        return "Potential Loyalists"
    rfm["Segment"] = rfm.apply(segment, axis=1)
    rfm["Monetary"] = rfm["Monetary"].round(2)
    return rfm, snapshot_date

def add_kmeans(rfm):
    features = ["Recency","Frequency","Monetary"]
    X = np.log1p(rfm[features].clip(lower=0))
    X_scaled = StandardScaler().fit_transform(X)
    # Silhouette search across sensible k; deterministic and bounded for speed.
    sample_size = min(5000, len(rfm))
    rng = np.random.RandomState(42)
    sample_idx = rng.choice(len(rfm), sample_size, replace=False) if sample_size < len(rfm) else np.arange(len(rfm))
    best_k, best_score = 3, -1
    for k in range(2, min(7, len(rfm))):
        model = KMeans(n_clusters=k, random_state=42, n_init=10)
        labels = model.fit_predict(X_scaled)
        if len(set(labels[sample_idx])) > 1:
            score = silhouette_score(X_scaled[sample_idx], labels[sample_idx])
            if score > best_score:
                best_k, best_score = k, score
    final_model = KMeans(n_clusters=best_k, random_state=42, n_init=10)
    rfm["Cluster"] = final_model.fit_predict(X_scaled)
    rfm["Cluster_Silhouette_Sample"] = round(float(best_score), 4)
    return rfm, best_k, best_score

def create_visuals(rfm):
    summary = rfm.groupby("Segment").agg(
        Customers=("CustomerID","count"),
        Avg_Recency=("Recency","mean"),
        Avg_Frequency=("Frequency","mean"),
        Avg_Monetary=("Monetary","mean"),
        Revenue=("Monetary","sum")
    ).sort_values("Customers", ascending=False)
    plt.figure(figsize=(10,6))
    summary["Customers"].plot(kind="bar")
    plt.title("Customer Count by RFM Segment")
    plt.xlabel("Customer Segment"); plt.ylabel("Number of Customers")
    plt.xticks(rotation=25, ha="right"); plt.tight_layout()
    plt.savefig(VIS_DIR / "rfm_segment_counts.png", dpi=200); plt.close()

    plt.figure(figsize=(9,6))
    scatter = plt.scatter(rfm["Frequency"], rfm["Monetary"], c=rfm["Cluster"], alpha=.55, s=18)
    plt.xscale("log"); plt.yscale("log")
    plt.title("K-Means Customer Clusters (Frequency vs Monetary)")
    plt.xlabel("Purchase Frequency (log scale)")
    plt.ylabel("Monetary Value GBP (log scale)")
    plt.colorbar(scatter, label="K-Means Cluster")
    plt.tight_layout()
    plt.savefig(VIS_DIR / "kmeans_cluster_visualization.png", dpi=200); plt.close()
    return summary

def write_recommendation(rfm, summary, k, silhouette):
    seg = rfm.groupby("Segment").agg(
        Customers=("CustomerID","count"),
        Revenue=("Monetary","sum"),
        Avg_Recency=("Recency","mean"),
        Avg_Frequency=("Frequency","mean"),
        Avg_Monetary=("Monetary","mean")
    )
    at_risk = seg.loc["At-Risk"] if "At-Risk" in seg.index else None
    champions = seg.loc["Champions"] if "Champions" in seg.index else None
    loyal = seg.loc["Loyal Customers"] if "Loyal Customers" in seg.index else None
    lost = seg.loc["Lost"] if "Lost" in seg.index else None
    # Revenue share + average recency form transparent campaign priority.
    priority = "At-Risk" if at_risk is not None and at_risk["Revenue"] > 0 else "Lost"
    p = seg.loc[priority] if priority in seg.index else seg.sort_values("Revenue", ascending=False).iloc[0]
    lines = [
        "# One-page Marketing Recommendation",
        "",
        "## Executive recommendation",
        f"Prioritize the **{priority}** segment for a measured win-back campaign. It contains {int(p['Customers']):,} customers and represents £{p['Revenue']:,.2f} in historical customer spend. These are historical sales, not forecast incremental revenue.",
        "",
        "## Segment actions",
        f"- **Champions ({int(champions['Customers']):,} customers):** protect loyalty with early access, referral rewards, and VIP service; avoid unnecessary blanket discounts." if champions is not None else "- **Champions:** identify the top recent, frequent, high-value customers and protect their experience.",
        f"- **At-Risk ({int(at_risk['Customers']):,} customers):** send personalized reminders and a time-limited return offer; test incentive vs. no-incentive holdout." if at_risk is not None else "- **At-Risk:** monitor customers with high past engagement but declining recency.",
        f"- **Lost ({int(lost['Customers']):,} customers):** use a low-cost reactivation email first; suppress repeated paid spend if there is no response." if lost is not None else "- **Lost:** use a low-cost reactivation email and suppress non-responders from repeated paid spend.",
        f"- **Loyal Customers ({int(loyal['Customers']):,} customers):** use cross-sell bundles and subscription / replenishment prompts." if loyal is not None else "- **Loyal Customers:** test cross-sell bundles and replenishment prompts.",
        "",
        "## Measurement plan",
        "Run a 10–15% randomized holdout within each target segment. Compare 30-day repeat-purchase rate, incremental revenue per customer, gross margin after discount, and unsubscribe rate. Keep the campaign only if the treatment group beats holdout on incremental margin.",
        "",
        "## Method and limitations",
        f"RFM is calculated at customer level using recency in days, distinct invoice frequency, and gross line revenue in GBP. K-Means used log-transformed and standardized RFM features; selected k={k} (sample silhouette={silhouette:.3f}). Segment labels are rule-based interpretations of RFM quintiles; clusters are an independent pattern check. Results are historical and do not establish causality.",
        "",
        "## Data handling",
        "Cancelled invoices, non-positive quantities/prices, invalid dates, and rows without CustomerID were excluded. Customers are scored relative to the dataset's observation window; rerun the model as new data arrives."
    ]
    (OUT_DIR / "one_page_marketing_recommendation.md").write_text("\n".join(lines), encoding="utf-8")

def main():
    raw = load_data()
    df = clean_transactions(raw)
    rfm, snapshot = build_rfm(df)
    rfm, k, sil = add_kmeans(rfm)
    summary = create_visuals(rfm)
    rfm.to_csv(OUT_DIR / "customer_rfm_scores_and_segments.csv", index=False)
    summary.to_csv(OUT_DIR / "segment_summary.csv")
    write_recommendation(rfm, summary, k, sil)
    with pd.ExcelWriter(OUT_DIR / "RFM_Full_Analysis.xlsx", engine="openpyxl") as writer:
        rfm.to_excel(writer, sheet_name="Customer RFM", index=False)
        summary.to_excel(writer, sheet_name="Segment Summary")
        df.head(1000).to_excel(writer, sheet_name="Cleaned Data Sample", index=False)
    print("\nSUCCESS")
    print(f"Customers scored: {len(rfm):,}; clusters: {k}; silhouette sample: {sil:.3f}")
    print(f"Outputs: {OUT_DIR} and {VIS_DIR}")

if __name__ == "__main__":
    main()
