# Step 4: Describe each ETF's performance and risk, and save charts for the report.

import pandas as pd
import numpy as np
import matplotlib

matplotlib.use("Agg")  # save charts to files without opening windows
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

data = pd.read_csv("data/processed/all_etfs.csv")
data["Date"] = pd.to_datetime(data["Date"])
data = data.sort_values(["Ticker", "Date"])

# Daily percentage returns, calculated separately for each ETF
data["Daily_Return"] = data.groupby("Ticker")["Close"].pct_change()

# ---------------------------------------
# Statistics for each ETF
# ---------------------------------------

results = []

for ticker, group in data.groupby("Ticker"):
    returns = group["Daily_Return"].dropna()

    total_return = (group["Close"].iloc[-1] / group["Close"].iloc[0] - 1) * 100

    # Daily volatility scaled to a year (about 252 trading days)
    volatility = returns.std() * np.sqrt(252) * 100

    # Drawdown: how far the price is below its highest point so far
    running_peak = group["Close"].cummax()
    drawdown = (group["Close"] / running_peak - 1) * 100

    results.append({
        "ETF": ticker,
        "Total_Return_%": round(total_return, 2),
        "Annual_Volatility_%": round(volatility, 2),
        "Maximum_Drawdown_%": round(drawdown.min(), 2),
        "Average_Daily_Return_%": round(returns.mean() * 100, 4),
    })

summary = pd.DataFrame(results).sort_values("Annual_Volatility_%", ascending=False)

print("\nETF PERFORMANCE SUMMARY")
print(summary.to_string(index=False))

Path("results/figures").mkdir(parents=True, exist_ok=True)
summary.to_csv("results/etf_statistics.csv", index=False)

# ---------------------------------------
# Chart 1: Annualized volatility
# ---------------------------------------

plt.figure(figsize=(12, 6))
sns.barplot(data=summary, x="ETF", y="Annual_Volatility_%", color="#7B6CD9")
plt.title("Annualized Volatility of ETFs")
plt.ylabel("Annualized Volatility (%)")
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig("results/figures/volatility_comparison.png", dpi=150)
plt.close()

# ---------------------------------------
# Chart 2: Growth of $100
# ---------------------------------------

plt.figure(figsize=(12, 6))

for ticker, group in data.groupby("Ticker"):
    growth = 100 * group["Close"] / group["Close"].iloc[0]
    plt.plot(group["Date"], growth, label=ticker, linewidth=1.2)

plt.title("Historical Growth of $100 by ETF")
plt.ylabel("Investment Value ($)")
plt.legend(ncol=2, fontsize=8)
plt.tight_layout()
plt.savefig("results/figures/growth_comparison.png", dpi=150)
plt.close()

# ---------------------------------------
# Chart 3: Correlation between ETF daily returns
# ---------------------------------------

returns = data.pivot(index="Date", columns="Ticker", values="Daily_Return")

plt.figure(figsize=(12, 9))
sns.heatmap(returns.corr(), annot=True, cmap="coolwarm", fmt=".2f", vmin=-1, vmax=1)
plt.title("Correlation Between ETF Daily Returns")
plt.tight_layout()
plt.savefig("results/figures/correlation_heatmap.png", dpi=150)
plt.close()

print("\nCharts saved in results/figures")
