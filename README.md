# Customer Churn: Who Should a Shop Win Back?

Which customers of a UK online gift shop will stop buying, and whom should the shop contact? This project uses two years of transactions from [UCI Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii).

A customer counts as **churned** if they bought before 10 September 2011 but not in the following three months, which is the shop's busiest season.

## Key points

- **Number of orders and time since the last purchase matter most.** 79% of customers with one order churned, against 30% of those with five or more.
- **Logistic regression reaches a test ROC-AUC of 0.80,** against 0.77 for the best simple rule. For active customers, simply counting orders works as well as the model.
- **Silent does not always mean lost.** 31% of customers silent for 6–12 months bought again in the busy season, against 11% after more than a year. Win-back campaigns should focus on the first group.

![Churn rate by number of orders, days since last purchase, cancellations and region](images/churn_patterns.png)

The model has only been tested on one autumn. All limitations are listed at the end of `main.ipynb`.

## Where to look

| File | Content |
|---|---|
| [`main.ipynb`](main.ipynb) | **Start here:** the full analysis, results and recommendations |
| [`data_cleaning.ipynb`](data_cleaning.ipynb) | how 1,067,371 raw rows became 794,223 clean ones, and why |
| [`EDA.ipynb`](EDA.ipynb) | working notebook with the longer exploration; some choices changed later |
| [`plots.py`](plots.py) | chart functions used in `main.ipynb` |

## How to run

1. Install the packages: `pip install pandas numpy matplotlib seaborn scikit-learn openpyxl jupyter`
2. Run `data_cleaning.ipynb`. It reads `online_retail_II.xlsx` and creates `cleaned_online_retail.csv`.
3. Run `main.ipynb`.

## Data source

Chen, D. (2012). *Online Retail II* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5CG6D. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
