
import pandas as pd

file_path = "dataset/Energy_stats_buildingA&C_2026.csv"

df = pd.read_csv(file_path, sep=";", thousands=",")

power_columns = [
    "ActivePower A",
    "ActivePower B",
    "ActivePower C"
]

print("\n========== ACTIVE POWER QUALITY ==========")

for building in df["Building"].unique():

    print(f"\nBUILDING: {building}")

    building_df = df[df["Building"] == building]

    for sensor in sorted(building_df["SensorNumber"].unique()):

        sensor_df = building_df[
            building_df["SensorNumber"] == sensor
        ]

        print(f"\nSensor {sensor}")

        for column in power_columns:

            values = sensor_df[column]

            print(
                column,
                "| Minimum:", values.min(),
                "| Median:", values.median(),
                "| Maximum:", values.max(),
                "| Values >= 65000:", (values >= 65000).sum()
            )
