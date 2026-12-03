# 🛒 E-Commerce Customer Segmentation (RFM Analysis)

## 📌 Project Overview
This project focuses on segmenting e-commerce customers using **RFM Analysis (Recency, Frequency, and Monetary Value)**. It uses transactional retail data to identify customer purchasing behavior and group customers into meaningful segments.

The analysis helps businesses understand customer value, improve customer retention, create targeted marketing campaigns, and increase customer loyalty.

## 🎯 Project Objectives
- Analyze customer purchasing behavior.
- Calculate Recency, Frequency, and Monetary scores.
- Identify valuable and inactive customers.
- Segment customers into meaningful groups.
- Apply K-Means clustering to identify customer patterns.
- Develop data-driven marketing recommendations.

## 📂 Dataset
**Dataset:** UCI Online Retail Dataset

**Source:** https://archive.ics.uci.edu/dataset/352/online+retail

- 541,909 original transaction records.
- Transaction dates: December 2010 – December 2011.
- Includes invoice numbers, product details, quantities, prices, customer IDs, and countries.
- Currency: GBP.

## 🛠️ Tools & Technologies
- Python
- Pandas
- NumPy
- Scikit-learn
- Matplotlib
- Excel
- K-Means Clustering
- RFM Analysis

## 📊 Methodology

### 1. Data Cleaning
- Removed missing Customer IDs.
- Removed cancelled transactions.
- Removed invalid dates.
- Excluded zero and negative quantities and prices.
- Handled data type inconsistencies.

### 2. RFM Analysis
Three customer metrics were calculated:

| Metric | Meaning |
|---|---|
| Recency | How recently a customer purchased |
| Frequency | How often a customer purchased |
| Monetary | Total amount spent by a customer |

### 3. RFM Scoring
Customers receive scores from 1 to 5 for each metric. Recency scoring is reversed so that a higher score indicates a more recent purchase.

### 4. Customer Segmentation
Customers are grouped into the following categories:

- Champions
- Loyal Customers
- New / Promising
- At-Risk
- Lost
- Potential Loyalists

### 5. K-Means Clustering
K-Means clustering is applied to transformed and standardized RFM values to identify customer purchasing patterns.

## 📈 Project Deliverables
- Customer-level RFM score table.
- Customer segmentation.
- K-Means cluster assignments.
- Customer segment visualizations.
- Excel analysis workbook.
- One-page marketing recommendation.

## 💡 Business Recommendations
- **Champions:** Reward loyal customers with exclusive offers and VIP benefits.
- **Loyal Customers:** Encourage repeat purchases through cross-selling.
- **At-Risk Customers:** Launch personalized win-back campaigns.
- **Lost Customers:** Use targeted reactivation campaigns.
- **New / Promising Customers:** Encourage second purchases through personalized offers.
- **Potential Loyalists:** Build loyalty through relevant product recommendations.

## ⚙️ How to Run the Project

Clone the repository:

```bash
git clone https://github.com/YOUR-USERNAME/ecommerce-customer-segmentation-rfm-analysis.git
```

Navigate to the project folder:

```bash
cd ecommerce-customer-segmentation-rfm-analysis
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the analysis:

```bash
python run_rfm_analysis.py
```

The script downloads the official UCI dataset if it is not already available locally and generates the full analysis outputs.

## 📁 Project Structure

```text
ecommerce-customer-segmentation-rfm-analysis/
│
├── data/
│   └── transaction_sample_preview.csv
│
├── outputs/
│   └── rfm_preview_illustrative.csv
│
├── visuals/
│   └── segment_counts_preview.png
│
├── RFM_Customer_Segmentation_Preview.xlsx
├── run_rfm_analysis.py
├── requirements.txt
└── README.md
```

Full-dataset outputs are generated in the `outputs/` and `visuals/` folders when the Python pipeline runs.

## ⚠️ Important Note
The included preview files contain illustrative sample transactions, not the complete UCI dataset analysis. Run the Python pipeline to generate the full results before presenting numerical findings as actual project results.

## 👨‍💻 Author
**Yuvraj Kumar Singh**

Data Analytics Project

---

⭐ If you find this project useful, feel free to star the repository!
