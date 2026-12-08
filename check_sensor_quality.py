
import pandas as pd

FILE = "dataset/Energy_stats_buildingA&C_2026.csv"

df = pd.read_csv(FILE, sep=";", thousands=",")

power_cols = [
    "ActivePower A",
    "ActivePower B",
    "ActivePower C"
]

pf_cols = [
    "PowerFactor A",
    "PowerFactor B",
    "PowerFactor C"
]

print("\n========== SENSOR QUALITY SUMMARY ==========\n")

for building in sorted(df["Building"].unique()):

    print(f"\nBUILDING: {building}")

    building_df = df[df["Building"] == building]

    for sensor in sorted(building_df["SensorNumber"].unique()):

        sensor_df = building_df[
            building_df["SensorNumber"] == sensor
        ]

        print(f"\nSensor {sensor} | Records: {len(sensor_df)}")

        for col in power_cols + pf_cols:

            values = pd.to_numeric(
                sensor_df[col],
                errors="coerce"
            )

            print(
                f"{col:18} "
                f"Min: {values.min():8.1f} | "
                f"Median: {values.median():8.1f} | "
                f"Max: {values.max():8.1f} | "
                f">=65000: {(values >= 65000).sum():5}"
            )
