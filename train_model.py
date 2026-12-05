
from pathlib import Path
import joblib
import numpy as np
import pandas as pd

from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, r2_score

BASE_DIR = Path(__file__).resolve().parent

DATA_PATH = (
    BASE_DIR / "data" / "processed" / "solar_training.csv"
)

MODEL_PATH = (
    BASE_DIR / "models" / "solar_predictor_v2.pkl"
)

MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(DATA_PATH)

# Chronological split: first 80% train, last 20% test.
split = int(len(df) * 0.8)

train = df.iloc[:split].copy()
test = df.iloc[split:].copy()

# Normalize against the training set only.
# This maps solar production to a 0-1 simulation scale.
capacity_kw = float(train["solar_kw"].quantile(0.99))

if capacity_kw <= 0:
    raise ValueError("Invalid solar capacity scale.")

for part in [train, test]:
    part["solar_normalized"] = np.clip(
        part["solar_kw"] / capacity_kw, 0, 1
    )

    part["target_normalized"] = np.clip(
        part["next_hour_solar_kw"] / capacity_kw,
        0,
        1
    )

features = [
    "hour_sin",
    "hour_cos",
    "cloudCover",
    "solar_normalized"
]

X_train = train[features]
y_train = train["target_normalized"]

X_test = test[features]
y_test = test["target_normalized"]

model = HistGradientBoostingRegressor(
    max_iter=180,
    max_leaf_nodes=15,
    learning_rate=0.05,
    l2_regularization=1.0,
    random_state=42
)

model.fit(X_train, y_train)

# Predictions on unseen test data.
predictions = np.clip(
    model.predict(X_test), 0, 1
)

# Persistence baseline:
# next-hour solar = current solar.
baseline = X_test["solar_normalized"].to_numpy()

# Express errors on a 0-1000 W simulation scale.
mae_model = mean_absolute_error(
    y_test, predictions
) * 1000

mae_baseline = mean_absolute_error(
    y_test, baseline
) * 1000

r2 = r2_score(y_test, predictions)

print("\nMODEL EVALUATION")
print("----------------------------")
print(f"Training samples: {len(train)}")
print(f"Testing samples: {len(test)}")
print(f"Model MAE: {mae_model:.2f} W")
print(f"Baseline MAE: {mae_baseline:.2f} W")
print(f"Model R2: {r2:.4f}")

# Evaluate separately when solar is meaningfully present.
daylight_mask = (
    (y_test.to_numpy() > 0.05) |
    (baseline > 0.05)
)

if daylight_mask.any():
    daylight_mae = mean_absolute_error(
        y_test.to_numpy()[daylight_mask],
        predictions[daylight_mask]
    ) * 1000

    print(f"Daylight MAE: {daylight_mae:.2f} W")

if mae_model < mae_baseline:
    joblib.dump(
        {
            "model": model,
            "features": features,
            "capacity_kw": capacity_kw,
            "simulation_max_w": 1000
        },
        MODEL_PATH
    )

    print("\nModel passed baseline comparison.")
    print("Saved to:", MODEL_PATH)
else:
    print("\nModel did not beat the baseline.")
    print("Model not saved. Review features/training.")