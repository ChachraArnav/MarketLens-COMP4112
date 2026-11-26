# MarketLens (COMP 4112 project)

Can historical market indicators warn us about short-term drops in Canadian ETFs?

MarketLens collects daily prices for 13 Canadian-listed ETFs, checks the data against a second source, and trains four classifiers to predict whether an ETF will fall sharply over the next five trading days.

## The prediction problem

- **Risk event (label):** 1 if the ETF's return over the next 5 trading days is −3% or worse, otherwise 0. A second, volatility-adjusted label uses −1.5 × 20-day volatility × √5 instead of a fixed −3%.
- **Features (known at the close of day *t*):** 1-day return, 5-day return, 20-day volatility, price vs its 10-day moving average, and 1-day volume change.
- **Models:** majority-class baseline, logistic regression, random forest and a feedforward neural network (MLP, 16-8).

## How to run

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

python 2_combine_and_validate.py
python 3_crosscheck_tmx.py
python 4_analyze_etfs.py
python 5_prepare_dataset.py
python 6_compare_models.py
python 7_final_test.py
streamlit run app.py
```

`1_collect_data.py` downloads fresh prices from Yahoo Finance. The downloaded files are already in `data/raw`, so skip it unless you want new data; downloading again changes the results.

## What each step does

| Script | Purpose | Output |
| --- | --- | --- |
| `1_collect_data.py` | Download daily adjusted prices from Yahoo Finance (2021 onwards) | `data/raw/*.csv`, `data/collection_summary.csv` |
| `2_combine_and_validate.py` | Combine the files; check for bad prices, duplicates, missing values, mismatched trading days and extreme moves | `data/processed/all_etfs.csv` |
| `3_crosscheck_tmx.py` | Compare Yahoo prices with three 90-day downloads from TMX Money and with BlackRock's announced dividends | `results/tmx_crosscheck.csv` |
| `4_analyze_etfs.py` | Total return, volatility and maximum drawdown per ETF; charts | `results/etf_statistics.csv`, `results/figures/` |
| `5_prepare_dataset.py` | Build features and labels | `data/processed/final_ml_dataset.csv` |
| `6_compare_models.py` | Train on 2021–2024, compare models on 2025 | `results/final_model_comparison.csv`, `results/ml_research/` |
| `7_final_test.py` | Choose model and threshold on 2025, test once on 2026, compare with a volatility-only rule | `results/final_test_results.csv`, `results/figures/` |
| `app.py` | Interactive dashboard | |

## Key results

**Data quality.** Across 188 trading days of XEQT, Yahoo and TMX Money have exactly the same trading dates, and daily returns agree on every day except the three ex-dividend dates. On those dates, the gap between the two sources implies dividends of $0.084, $0.090 and $0.102, which are exactly the amounts BlackRock announced.

**2025 validation (average precision; random guessing = share of risky days):**

| Risk definition | Random | Logistic Regression | Random Forest | Neural Network |
| --- | --- | --- | --- | --- |
| Fixed 3% | 0.069 | 0.125 | **0.150** | 0.146 |
| Volatility-adjusted | 0.056 | **0.067** | 0.065 | 0.064 |

**2026 test (scored once):**

| Risk definition | Chosen on 2025 | Average precision | Random | Volatility rule (no ML) |
| --- | --- | --- | --- | --- |
| Fixed 3% | Random Forest, threshold 0.10 | 0.251 | 0.113 | 0.265 |
| Volatility-adjusted | Logistic Regression, threshold 0.50 | 0.067 | 0.058 | 0.053 |

The random forest ranks risky days about 2.2 times better than chance on 2026. However, ranking days by their 20-day volatility alone does about as well, so most of what the models learn is that volatile ETFs fall 3% more often. When the risk threshold is scaled to each ETF's own volatility, drops are close to unpredictable from these features.

Accuracy is not used to compare models: fewer than 1 in 10 days are risky, so a model that never predicts risk is over 90% accurate and useless.

## Limitations

One test year, one market, 13 related ETFs whose returns move together. Overlapping five-day labels make neighbouring days dependent. The volatility-rule comparison was added after the 2026 results were seen. Results are historical and are not investment advice.
