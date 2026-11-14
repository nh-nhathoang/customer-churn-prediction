# Customer Churn Prediction: Online Retail II

Predicting which customers of a UK online gift-ware retailer (many of them wholesalers) will stop buying, using two years of transaction data.

**Status:** data cleaning is complete (this README). Feature engineering and modelling are in progress; see the [roadmap](#roadmap).

## Why the cleaning step matters here

Churn is defined per customer, from purchase dates and order history. Errors in the raw transactions (rows with no customer, duplicated lines, returns, accounting entries) change who counts as active and when they last bought. Each cleaning decision below was made with that in mind, and each is documented in [`data_cleaning.ipynb`](data_cleaning.ipynb).

## Data

[UCI Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii): every transaction of a UK-based, non-store online retailer from 2009-12-01 to 2011-12-09, in two Excel sheets (1,067,371 rows combined). Columns: invoice, stock code, description, quantity, invoice date, unit price, customer ID, country.

## Result

| Step | Rows removed | Rows left |
|---|---:|---:|
| Raw data (both sheets) | | 1,067,371 |
| No Customer ID | 243,007 | 824,364 |
| Non-product StockCodes (postage, fees, adjustments, tests) | 3,738 | 820,626 |
| Exact duplicate rows | 26,403 | 794,223 |

The cleaned data keeps about 74% of the raw rows: **794,223 rows, 43,879 invoices, 5,876 customers**, covering 2009-12-01 to 2011-12-09.

## Key findings and decisions

| Issue | What I found | Decision and reason |
|---|---|---|
| **Missing Customer ID** | 22.8% of rows. No invoice mixes rows with and without an ID, so IDs cannot be recovered; these are probably guest checkouts. | Dropped, not imputed. Filling with the mode would attribute 243,007 rows to a single customer. The model covers identified customers only. |
| **Overlapping sheets** | The two sheets share 2010-12-01 to 2010-12-09, so concatenating them duplicates those rows. | 15,058 of the 26,403 removed duplicates come from this overlap. A plain concatenation would have double-counted that week. |
| **Within-sheet duplicates** | 11,345 further exact duplicates, spread across 4,228 invoices. | Dropped. An online cart normally increases quantity instead of adding a second identical line, so these look like system artefacts. A few may be genuine, so quantity and spend can be slightly understated. Recency, frequency and the churn label are unaffected. |
| **Non-product rows** | StockCodes such as POST, M, D, BANK CHARGES, ADJUST and TEST entries (0.45% of rows). | Dropped. They are not purchases and would distort recency, frequency and monetary value. |
| **Returns** | 19,494 cancellation invoices (prefix `C`, negative quantity). The raw data also had 3,457 non-cancellation rows with negative quantity: stock write-offs with price 0 and no customer. | Cancellations kept, since returns are real customer behaviour. Write-offs removed with the missing-ID rows. After cleaning, negative quantity occurs only on cancellation invoices. |
| **Accounting invoices** | 6 invoices with prefix `A` ("Adjust bad debt", large positive and negative prices). | Removed with the missing-ID rows. |
| **Unit price** | Prices vary legitimately over time and with quantity (wholesale tiers). StockCode 22502 is two different products. 60 rows have price 0; these are free items, not missing prices. | No price-based outlier removal. Zero-price rows kept (they add 0 to spend). |
| **Quantity** | Heavy right tail, as expected for wholesale; the extremes mirror each other (±80,995). | Left unchanged. Skew will be handled with a log transform at the feature stage. |
| **Timestamps** | 65 invoices have rows 1 to 2 minutes apart, always on the same date. The calendar shows only weekends and Christmas and Easter closures as gaps. | No action needed. |
| **Country** | 41 labels, about 90% United Kingdom. Labels are consistent (EIRE = Ireland, RSA = South Africa); a few are not countries (Unspecified, European Community). 12 customers appear under two countries. | Left as is; Country is not used as a feature yet. |

## Limitations

- **Scope:** about 23% of the raw rows have no customer ID, so the model only covers identified customers, not anonymous or guest buyers.
- **Wholesale buying is irregular.** Customers who order every few months may look "churned" in a short outcome window. The window length will be chosen from the observed gaps between orders.
- **Seasonality:** the data covers two Christmas seasons, so any outcome window that includes the holiday peak will have an unrepresentative churn rate.

## Roadmap

Planned, not yet done:

1. Define churn with a cutoff date and an outcome window, and check the typical gap between a customer's orders.
2. Build recency, frequency, monetary and behavioural features, using only data before the cutoff to avoid leakage. A purchase is an invoice that is not a cancellation.
3. Train logistic regression and a gradient-boosted model, validated on a later time period than the one used for training.
4. Evaluate with PR-AUC and a confusion matrix, then explain the models with coefficients, permutation importance and SHAP.

## Reproduce

1. Download `online_retail_II.xlsx` from the link above into the repo root (it is not committed).
2. Install `pandas`, `numpy`, `matplotlib`, `seaborn` and `openpyxl`.
3. Run `data_cleaning.ipynb` top to bottom. It writes `cleaned_online_retail.csv` (git-ignored, about 77 MB).
