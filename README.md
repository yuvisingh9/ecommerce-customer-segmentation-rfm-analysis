# E-Commerce Customer Segmentation (RFM Analysis)

## Project status
This repository includes a runnable end-to-end pipeline for the **official UCI Online Retail dataset**. The small CSV/Excel preview files are clearly marked as illustrative only; they are not presented as the full UCI dataset or as final business findings. Run the pipeline to generate the complete customer-level RFM score table, K-Means clusters, visualizations, Excel workbook, and evidence-based recommendation from all available source transactions.

## Dataset
- **Source:** UCI Machine Learning Repository — Online Retail (Dataset 352)
- **Publisher/creator:** UCI Machine Learning Repository / Daqing Chen
- **Period:** 1 December 2010 to 9 December 2011
- **Source size:** 541,909 transaction rows
- **License:** CC BY 4.0
- **Citation:** Chen, D. (2015). *Online Retail* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5BW33
- **Dataset page:** https://archive.ics.uci.edu/dataset/352/online+retail

## Deliverables
1. Full customer-level RFM scores: `outputs/customer_rfm_scores_and_segments.csv`
2. Business-readable segments: Champions, Loyal Customers, New / Promising, At-Risk, Lost, Potential Loyalists
3. K-Means cluster assignments and visualizations: `visuals/`
4. Segment summary: `outputs/segment_summary.csv`
5. Excel analysis workbook: `outputs/RFM_Full_Analysis.xlsx`
6. One-page campaign recommendation: `outputs/one_page_marketing_recommendation.md`

## Run locally
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate
python -m pip install -r requirements.txt
python run_rfm_analysis.py
```
The script downloads the official workbook automatically. If the download is blocked, manually download `Online Retail.xlsx` from the UCI dataset page and place it at `data/Online_Retail.xlsx`, then rerun.

## Method
- Exclude missing customer IDs, cancellation invoices (InvoiceNo begins with C), invalid dates, non-positive quantities, and non-positive unit prices.
- Monetary = Quantity × UnitPrice, summed by customer (GBP).
- Recency = days since the last purchase, measured against the day after the latest transaction date.
- Frequency = distinct invoice count.
- R, F, and M are scored into quintiles from 1 to 5. Recency is reversed so 5 means most recent.
- Segment names are assigned using explicit RFM score rules.
- K-Means is an independent pattern check using log1p-transformed and standardized RFM variables; the script searches k=2..6 using a sampled silhouette score.

## Quality checks and known limitations
- The pipeline checks required columns and fails with an actionable message if the source is missing.
- Ranking before `qcut` prevents duplicate quantile-edge errors from tied RFM values.
- Currency is GBP because that is the source dataset's unit price currency.
- Cluster numbers are arbitrary identifiers, not business segment names.
- RFM segment labels and K-Means clusters are not the same thing.
- Historical revenue is not a forecast; campaign impact must be tested with a randomized holdout.
- The included `transaction_sample_preview.csv` and preview workbook are for reviewing layout only, not for final project conclusions.

## Files
- `data/transaction_sample_preview.csv` — small illustrative preview
- `RFM_Customer_Segmentation_Preview.xlsx` — preview workbook with instructions
- `outputs/rfm_preview_illustrative.csv` — illustrative preview RFM table
- `visuals/segment_counts_preview.png` — illustrative preview chart
- `run_rfm_analysis.py` — full production pipeline
