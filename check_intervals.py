
import pandas as pd

file_path = "dataset/Energy_stats_buildingA&C_2026.csv"

df = pd.read_csv(file_path, sep=";", thousands=",")

df["Timestamp"] = pd.to_numeric(df["Timestamp"])

df = df.sort_values(["Building", "SensorNumber", "Timestamp"])

df["Interval_seconds"] = (
    df.groupby(["Building", "SensorNumber"])["Timestamp"]
    .diff()
)

print("\n========== INTERVAL ANALYSIS ==========")

print(
    df.groupby("Building")["Interval_seconds"]
    .describe()
)

print("\n========== COMMON INTERVALS ==========")

print(
    df["Interval_seconds"]
    .value_counts()
    .head(10)
)

print("\n========== LARGE TIME GAPS ==========")

gaps = df[df["Interval_seconds"] > 600]

print("Number of gaps above 10 minutes:", len(gaps))

print(
    gaps[
        ["Building", "SensorNumber", "Date", "Time", "Interval_seconds"]
    ].head(15)
)
