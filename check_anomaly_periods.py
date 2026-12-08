
import pandas as pd

FILE = "dataset/Energy_stats_buildingA&C_2026.csv"

df = pd.read_csv(FILE, sep=";", thousands=",")

columns = [
    "ActivePower A",
    "ActivePower B",
    "ActivePower C",
    "PowerFactor A",
    "PowerFactor B",
    "PowerFactor C"
]

print("\n========== CONSECUTIVE ANOMALY PERIODS ==========\n")

for (building, sensor), group in df.groupby(
    ["Building", "SensorNumber"]
):

    group = group.sort_values("Timestamp").copy()

    for col in columns:

        bad = group[group[col] >= 65000].copy()

        if bad.empty:
            continue

        # Start a new period if the gap between
        # suspicious readings exceeds 10 minutes.
        bad["time_gap"] = bad["Timestamp"].diff()

        bad["period"] = (
            (bad["time_gap"] > 600) |
            (bad["time_gap"].isna())
        ).cumsum()

        periods = bad.groupby("period").agg(
            readings=(col, "size"),
            start=("Timestamp", "min"),
            end=("Timestamp", "max")
        )

        periods["duration_minutes"] = (
            periods["end"] - periods["start"]
        ) / 60

        print(
            f"\n{building} | Sensor {sensor} | {col}"
        )

        print(
            periods.sort_values(
                "readings",
                ascending=False
            ).head(5).to_string()
        )

