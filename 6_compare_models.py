# Step 6: Train four models and compare them on 2025 (the validation year).
#
# Time series must be split by date, not randomly. Otherwise the model would
# train on days that come AFTER the days it is tested on.
#
#   Training:   2021 to 2024
#   Validation: 2025        <- this script compares models here
#   Test:       2026        <- kept untouched until step 7

import pandas as pd
from pathlib import Path

from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.neural_network import MLPClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import (
    accuracy_score,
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

# ---------------------------------------
# Chronological split
# ---------------------------------------

# The label looks 5 trading days ahead. So the last 5 training days have
# labels that depend on prices in 2025. We remove ("purge") those days so no
# information from the validation year leaks into training.
training_dates = sorted(data.loc[data["Date"] <= "2024-12-31", "Date"].unique())
safe_training_dates = training_dates[:-5]

train = data[data["Date"].isin(safe_training_dates)]
validation = data[(data["Date"] >= "2025-01-01") & (data["Date"] <= "2025-12-31")]

print("Training observations:", len(train))
print("Validation observations:", len(validation))

X_train = train[features]
X_val = validation[features]

# Scaling puts every feature on a similar range. Logistic Regression and the
# Neural Network need this; Random Forest does not. The scaler is fit on
# training data only, so it never sees 2025.
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_val_scaled = scaler.transform(X_val)


def make_models():
    return {
        # Always predicts the most common answer ("no risk"). Any useful model must beat it.
        "Baseline": DummyClassifier(strategy="most_frequent"),
        # class_weight="balanced" makes the rare risk days count more during training
        "Logistic Regression": LogisticRegression(
            max_iter=1000, class_weight="balanced", random_state=42
        ),
        "Random Forest": RandomForestClassifier(
            n_estimators=100, max_depth=8, min_samples_leaf=10, random_state=42, n_jobs=-1
        ),
        # A small feedforward neural network: 5 inputs -> 16 neurons -> 8 neurons -> output
        "Neural Network": MLPClassifier(
            hidden_layer_sizes=(16, 8), activation="relu", solver="adam",
            max_iter=500, random_state=42
        ),
    }


Path("results/ml_research").mkdir(parents=True, exist_ok=True)
results = []
threshold_rows = []

for target in ["Fixed_Risk", "Adjusted_Risk"]:
    y_train = train[target]
    y_val = validation[target]

    for name, model in make_models().items():
        print("Training:", target, "-", name)

        if name in ["Logistic Regression", "Neural Network"]:
            model.fit(X_train_scaled, y_train)
            probabilities = model.predict_proba(X_val_scaled)[:, 1]
        else:
            model.fit(X_train, y_train)
            probabilities = model.predict_proba(X_val)[:, 1]

        # A probability of 0.5 or more counts as "risk"
        predictions = (probabilities >= 0.5).astype(int)

        results.append({
            "Risk_Definition": target,
            "Model": name,
            "Accuracy": accuracy_score(y_val, predictions),
            "Precision": precision_score(y_val, predictions, zero_division=0),
            "Recall": recall_score(y_val, predictions, zero_division=0),
            "F1": f1_score(y_val, predictions, zero_division=0),
            # Average precision: how well the model ranks risky days above
            # safe ones, across every possible threshold
            "Average_Precision": average_precision_score(y_val, probabilities),
            # Random guessing scores the share of risky days
            "Baseline_AP": y_val.mean(),
        })

        if name == "Baseline":
            continue

        # Save the 2025 predictions and precision-recall curve for the dashboard
        model_id = target + "_" + name.replace(" ", "_")
        pd.DataFrame({
            "Date": validation["Date"].values,
            "Ticker": validation["Ticker"].values,
            "Actual": y_val.values,
            "Probability": probabilities,
        }).to_csv(f"results/ml_research/{model_id}_predictions.csv", index=False)

        precision, recall, _ = precision_recall_curve(y_val, probabilities)
        pd.DataFrame({"Precision": precision, "Recall": recall}).to_csv(
            f"results/ml_research/{model_id}_curve.csv", index=False
        )

        # Try every threshold from 0.05 to 0.95 to see the trade-off
        for threshold in [round(t * 0.05, 2) for t in range(1, 20)]:
            flagged = (probabilities >= threshold).astype(int)
            threshold_rows.append({
                "Risk_Definition": target,
                "Model": name,
                "Threshold": threshold,
                "Precision": precision_score(y_val, flagged, zero_division=0),
                "Recall": recall_score(y_val, flagged, zero_division=0),
                "F1": f1_score(y_val, flagged, zero_division=0),
            })

summary = pd.DataFrame(results)
summary.to_csv("results/final_model_comparison.csv", index=False)
pd.DataFrame(threshold_rows).to_csv("results/threshold_comparison.csv", index=False)

print("\n2025 VALIDATION RESULTS")
print(summary.round(4).to_string(index=False))
print("\nNote: accuracy looks high for every model because most days are not risky.")
print("Average precision is the fairer comparison.")
