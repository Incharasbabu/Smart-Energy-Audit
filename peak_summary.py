
import pandas as pd

df = pd.read_csv("dataset/energy_2026_cleaned.csv")

power_columns = [
    "ActivePower A",
    "ActivePower B",
    "ActivePower C"
]

print("\n========== DATASET SUMMARY ==========")
print("Total records:", len(df))
print("Buildings:", df["Building"].nunique())
print("Sensors:", df.groupby("Building")["SensorNumber"].nunique().to_dict())
print("Observation dates:", df["Date"].nunique())

print("\n========== DATA QUALITY ==========")
print("Flagged records:", df["QualityFlag"].sum())
print("Unflagged records:", (~df["QualityFlag"]).sum())

print("\n========== BUILDING-WISE PEAK SUMMARY ==========")

for building in df["Building"].unique():

    data = df[df["Building"] == building]

    print("\nBUILDING:", building)

    for col in power_columns:
        print(
            col,
            "| Median:", data[col].median(),
            "| 95th percentile:", data[col].quantile(0.95),
            "| Maximum:", data[col].max()
        )

print("\nAnalysis completed!")
