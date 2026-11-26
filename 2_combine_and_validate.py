# Step 2: Combine the ETF files into one dataset and check its quality.

import pandas as pd
from pathlib import Path

# Find all downloaded ETF files
files = sorted(Path("data/raw").glob("*.csv"))
print("Number of ETF files:", len(files))

# Combine the individual ETF datasets
all_data = []

for file in files:
    df = pd.read_csv(file)
    all_data.append(df)

data = pd.concat(all_data, ignore_index=True)
data["Date"] = pd.to_datetime(data["Date"])
data = data.sort_values(["Ticker", "Date"])

print("\nDataset shape:", data.shape)
print("Date range:", data["Date"].min().date(), "to", data["Date"].max().date())

# ---------------------------------------
# Quality checks
# ---------------------------------------

checks = []

# 1. Prices must be positive
invalid_prices = (data["Close"] <= 0).sum()
checks.append(("No zero or negative prices", invalid_prices == 0))

# 2. Each ETF should have only one row per date
duplicates = data.duplicated(subset=["Ticker", "Date"]).sum()
checks.append(("No duplicate ETF-date rows", duplicates == 0))

# 3. No missing prices or volumes
missing = data[["Close", "Volume"]].isnull().sum().sum()
checks.append(("No missing prices or volumes", missing == 0))

# 4. All ETFs trade on the TSX, so they should share the same trading days
days_per_etf = data.groupby("Ticker")["Date"].nunique()
checks.append(("Every ETF has the same trading days", days_per_etf.nunique() == 1))

# 5. A daily move of more than 25% would suggest a data error
daily_returns = data.groupby("Ticker")["Close"].pct_change()
extreme_moves = (daily_returns.abs() > 0.25).sum()
checks.append(("No daily moves larger than 25%", extreme_moves == 0))

print("\nQUALITY CHECKS")
for name, passed in checks:
    print("PASS" if passed else "FAIL", "-", name)

print("\nRows per ETF:")
print(days_per_etf.to_string())

print("\nLargest one-day move:", round(daily_returns.abs().max() * 100, 2), "%")

if not all(passed for _, passed in checks):
    raise SystemExit("\nA quality check failed. Fix the data before continuing.")

# Save combined dataset
Path("data/processed").mkdir(parents=True, exist_ok=True)
data.to_csv("data/processed/all_etfs.csv", index=False)

print("\nCombined dataset saved!")
