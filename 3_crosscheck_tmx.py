# Step 3: Check the Yahoo Finance prices against a second source.
#
# Yahoo Finance is free but unofficial, so we compare it with TMX Money
# (money.tmx.com), the Toronto Stock Exchange's own market data site.
# TMX only allows 90 days per download, so we downloaded three windows of
# XEQT by hand and saved them in data/external/tmx.
#
# One thing to know: our Yahoo prices are "adjusted" for dividends, while
# TMX shows the price people actually traded at. So the two prices are not
# equal, but their DAILY RETURNS should match on every normal day. They should
# only differ on the day a dividend (distribution) is paid out, called the
# ex-dividend date.
#
# Because Yahoo has already subtracted each dividend from all earlier prices,
# Yahoo price / TMX price stays constant between dividends and jumps on each
# ex-dividend date. The size of the jump should equal the dividend that
# BlackRock (XEQT's issuer) announced.

import pandas as pd
from pathlib import Path

yahoo = pd.read_csv("data/raw/XEQT.TO.csv")
yahoo["Date"] = pd.to_datetime(yahoo["Date"])

# Dividends BlackRock announced for XEQT in these windows (from its press releases)
announced = pd.read_csv("data/external/xeqt_distributions.csv")

results = []

for file in sorted(Path("data/external/tmx").glob("*.csv")):
    tmx = pd.read_csv(file)
    tmx["Date"] = pd.to_datetime(tmx["Date"], format="%b %d, %Y %I:%M %p")
    tmx = tmx.rename(columns={"Close ($)": "TMX_Close"}).sort_values("Date")

    start, end = tmx["Date"].min(), tmx["Date"].max()
    window = yahoo[(yahoo["Date"] >= start) & (yahoo["Date"] <= end)]

    # Check 1: do both sources have the same trading days?
    missing_in_yahoo = set(tmx["Date"]) - set(window["Date"])
    missing_in_tmx = set(window["Date"]) - set(tmx["Date"])

    # Put the two sources side by side
    both = window[["Date", "Close", "Volume"]].merge(
        tmx[["Date", "TMX_Close", "Volume"]], on="Date", suffixes=("_Yahoo", "_TMX")
    )

    # Check 2: compare daily returns (in percent)
    both["Yahoo_Return"] = both["Close"].pct_change() * 100
    both["TMX_Return"] = both["TMX_Close"].pct_change() * 100
    both["Difference"] = (both["Yahoo_Return"] - both["TMX_Return"]).abs()

    # Days where the returns differ by more than 0.05 percentage points
    different_days = both[both["Difference"] > 0.05]

    # Check 3: Yahoo rounds volume to the nearest 100 shares
    volume_gap = (both["Volume_Yahoo"] - both["Volume_TMX"]).abs()

    print(f"\nWINDOW: {start.date()} to {end.date()}")
    print("Trading days in TMX:", len(tmx), "| in Yahoo:", len(window))
    print("Dates missing from either source:", len(missing_in_yahoo) + len(missing_in_tmx))
    print("Largest return difference on a normal day:",
          round(both.drop(different_days.index)["Difference"].max(), 4), "percentage points")
    print("Volume within Yahoo's rounding:", (volume_gap <= 50).sum(), "of", len(both), "days")

    # Yahoo price / TMX price is a constant before the dividend and a slightly
    # higher constant after it. The size of that jump tells us the dividend.
    both["Ratio"] = both["Close"] / both["TMX_Close"]

    for _, day in different_days.iterrows():
        ratio_before = both.loc[: day.name - 1, "Ratio"].median()
        ratio_after = both.loc[day.name :, "Ratio"].median()
        previous_close = both.loc[day.name - 1, "TMX_Close"]
        implied_dividend = previous_close * (1 - ratio_before / ratio_after)
        match = announced[announced["Ex_Date"] == str(day["Date"].date())]
        official = match["Cash_Per_Unit"].iloc[0] if len(match) else None

        print(f"  Returns differ on {day['Date'].date()}: implied dividend "
              f"${implied_dividend:.3f}, BlackRock announced ${official}")

        results.append({
            "Window": f"{start.date()} to {end.date()}",
            "Ex_Date": str(day["Date"].date()),
            "Implied_Dividend": round(implied_dividend, 3),
            "Announced_Dividend": official,
        })

Path("results").mkdir(exist_ok=True)
pd.DataFrame(results).to_csv("results/tmx_crosscheck.csv", index=False)

print("\nCross-check saved to results/tmx_crosscheck.csv")
