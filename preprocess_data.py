
from pathlib import Path
import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent

RAW_PATH = BASE_DIR / "data" / "raw" / "HomeC.csv"
OUTPUT_PATH = (
    BASE_DIR / "data" / "processed" / "solar_training.csv"
)

OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

# Read only the columns needed for solar forecasting.
df = pd.read_csv(
    RAW_PATH,
    usecols=["time", "Solar [kW]", "cloudCover"],
    low_memory=False
)

# Convert invalid text values to NaN.
for column in ["time", "Solar [kW]", "cloudCover"]:
    df[column] = pd.to_numeric(
        df[column],
        errors="coerce"
    )

# Remove the malformed trailing row.
df = df.dropna(subset=["time", "Solar [kW]"]).copy()

# The source time field increments by 1 per record.
# We assume the dataset was sampled once per minute.
# This assumption must be documented and verified.
start_time = pd.to_datetime(
    df["time"].iloc[0],
    unit="s",
    utc=True
)

df["datetime"] = pd.date_range(
    start=start_time,
    periods=len(df),
    freq="min"
)

df = df.set_index("datetime")

# Keep valid physical ranges.
df.loc[df["Solar [kW]"] < 0, "Solar [kW]"] = np.nan

df.loc[
    ~df["cloudCover"].between(0, 1),
    "cloudCover"
] = np.nan

# Hourly averages.
hourly = df[
    ["Solar [kW]", "cloudCover"]
].resample("1h").mean()

# Keep the solar and cloud observations in original units.
hourly = hourly.rename(
    columns={"Solar [kW]": "solar_kw"}
)

# Predict the following hour's average solar power.
hourly["next_hour_solar_kw"] = (
    hourly["solar_kw"].shift(-1)
)

hourly["hour"] = hourly.index.hour

# Remove incomplete rows.
hourly = hourly.dropna().copy()

# Cyclical hour representation.
hourly["hour_sin"] = np.sin(
    2 * np.pi * hourly["hour"] / 24
)

hourly["hour_cos"] = np.cos(
    2 * np.pi * hourly["hour"] / 24
)

hourly.to_csv(OUTPUT_PATH, index=False)

print("Preprocessing completed!")
print("Number of hourly samples:", len(hourly))
print("Output:", OUTPUT_PATH)
print(hourly.head())