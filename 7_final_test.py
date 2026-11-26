# Step 7: The final test on 2026, data the models have never seen.
#
# The rules were decided before looking at 2026:
#   1. Pick the model with the best average precision on 2025 (from step 6).
#   2. Pick that model's threshold with the best F1 score on 2025.
#   3. Train it on 2021-2024 exactly as before and score it ONCE on 2026.
#
# We also compare against a simple rule with no machine learning:
# "the more volatile an ETF was over the last 20 days, the riskier the day".
# If the models only learned that, they will not beat this rule.

import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path

from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.neural_network import MLPClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import (
    precision_score,
    recall_score,
    f1_score,
    average_precision_score,
    precision_recall_curve,
)

data = pd.read_csv("data/processed/final_ml_dataset.csv")
data["Date"] = pd.to_datetime(data["Date"])
data = data.sort_values(["Date", "Ticker"])

features = ["Return_1D", "Return_5D", "Volatility_20D", "Price_vs_MA10", "Volume_Change"]

# Same split as step 6, plus the 2026 test period
training_dates = sorted(data.loc[data["Date"] <= "2024-12-31", "Date"].unique())
train = data[data["Date"].isin(training_dates[:-5])]
validation = data[(data["Date"] >= "2025-01-01") & (data["Date"] <= "2025-12-31")]
test = data[data["Date"] >= "2026-01-01"]

print("Test period:", test["Date"].min().date(), "to", test["Date"].max().date())
print("Test observations:", len(test))

scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(train[features])
X_val_scaled = scaler.transform(validation[features])
X_test_scaled = scaler.transform(test[features])

models = {
    "Logistic Regression": LogisticRegression(
        max_iter=1000, class_weight="balanced", random_state=42
    ),
    "Random Forest": RandomForestClassifier(
        n_estimators=100, max_depth=8, min_samples_leaf=10, random_state=42, n_jobs=-1
    ),
    "Neural Network": MLPClassifier(
        hidden_layer_sizes=(16, 8), activation="relu", solver="adam",
        max_iter=500, random_state=42
    ),
}

validation_results = pd.read_csv("results/final_model_comparison.csv")
thresholds = pd.read_csv("results/threshold_comparison.csv")

Path("results/figures").mkdir(parents=True, exist_ok=True)
final_results = []

for target in ["Fixed_Risk", "Adjusted_Risk"]:

    # Rule 1: best average precision on 2025 (the baseline is not a real model)
    candidates = validation_results[
        (validation_results["Risk_Definition"] == target)
        & (validation_results["Model"] != "Baseline")
    ]
    chosen = candidates.sort_values("Average_Precision", ascending=False).iloc[0]["Model"]

    # Rule 2: that model's best F1 threshold on 2025 (ties go to the higher threshold)
    options = thresholds[(thresholds["Risk_Definition"] == target)
                         & (thresholds["Model"] == chosen)]
    threshold = options.sort_values(["F1", "Threshold"], ascending=False).iloc[0]["Threshold"]

    # Rule 3: train exactly as in step 6 and score 2026 once
    model = models[chosen]
    if chosen == "Random Forest":
        model.fit(train[features], train[target])
        probabilities = model.predict_proba(test[features])[:, 1]
    else:
        model.fit(X_train_scaled, train[target])
        probabilities = model.predict_proba(X_test_scaled)[:, 1]

    y_test = test[target]
    flagged = (probabilities >= threshold).astype(int)
    model_ap = average_precision_score(y_test, probabilities)

    # The simple rule: rank days by their 20-day volatility, no model at all
    rule_ap = average_precision_score(y_test, test["Volatility_20D"])
    rule_ap_2025 = average_precision_score(validation[target], validation["Volatility_20D"])
    random_ap = y_test.mean()

    final_results.append({
        "Risk_Definition": target,
        "Chosen_Model": chosen,
        "Threshold": threshold,
        "Test_Average_Precision": round(model_ap, 4),
        "Random_Guessing_AP": round(random_ap, 4),
        "Times_Better_Than_Random": round(model_ap / random_ap, 2),
        "Volatility_Rule_AP_2026": round(rule_ap, 4),
        "Volatility_Rule_AP_2025": round(rule_ap_2025, 4),
        "Recall": round(recall_score(y_test, flagged, zero_division=0), 4),
        "Precision": round(precision_score(y_test, flagged, zero_division=0), 4),
        "F1": round(f1_score(y_test, flagged, zero_division=0), 4),
        "Risk_Days": int(y_test.sum()),
        "Total_Days": len(y_test),
    })

    print(f"\n{target}: chosen model = {chosen}, threshold = {threshold}")
    print(f"  2026 average precision:  {model_ap:.3f}")
    print(f"  Random guessing:         {random_ap:.3f}  ({model_ap / random_ap:.2f}x better)")
    print(f"  Volatility rule (no ML): {rule_ap:.3f}")
    print(f"  At threshold {threshold}: flags {recall_score(y_test, flagged):.1%} of risk days, "
          f"and {precision_score(y_test, flagged, zero_division=0):.1%} of flags are correct")

    # Chart: precision-recall on 2026 for the model, the rule and random guessing
    precision, recall, _ = precision_recall_curve(y_test, probabilities)
    rule_precision, rule_recall, _ = precision_recall_curve(y_test, test["Volatility_20D"])

    # scikit-learn always adds a final point at recall 0, precision 1; drop it for the chart
    plt.figure(figsize=(8, 5))
    plt.plot(recall[:-1], precision[:-1], label=f"{chosen} (AP {model_ap:.3f})", color="#7B6CD9")
    plt.plot(rule_recall[:-1], rule_precision[:-1], label=f"Volatility rule (AP {rule_ap:.3f})",
             color="#D9A441", linestyle=":")
    plt.axhline(random_ap, color="grey", linestyle="--", label=f"Random guessing ({random_ap:.3f})")
    plt.title(f"Precision-recall on 2026: {target.replace('_', ' ')}")
    plt.xlabel("Recall")
    plt.ylabel("Precision")
    plt.ylim(0, 1)
    plt.legend()
    plt.tight_layout()
    plt.savefig(f"results/figures/{target}_2026_precision_recall.png", dpi=150)
    plt.close()

    # Chart: which features the Random Forest relied on most
    if chosen == "Random Forest":
        importance = pd.Series(model.feature_importances_, index=features).sort_values()
        importance.to_csv(f"results/{target}_feature_importance.csv", header=["Importance"])

        plt.figure(figsize=(8, 4))
        importance.plot.barh(color="#3FB8A6")
        plt.title("Random Forest feature importance")
        plt.tight_layout()
        plt.savefig(f"results/figures/{target}_feature_importance.png", dpi=150)
        plt.close()

summary = pd.DataFrame(final_results)
summary.to_csv("results/final_test_results.csv", index=False)

print("\nFinal test results saved to results/final_test_results.csv")
