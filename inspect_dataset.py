
import pandas as pd

file_path = "dataset/Energy_stats_buildingA&C_2026.csv"

df = pd.read_csv(file_path, sep=";", thousands=",")

power_columns = [
    "ActivePower A",
    "ActivePower B",
    "ActivePower C"
]

pf_columns = [
    "PowerFactor A",
    "PowerFactor B",
    "PowerFactor C"
]

print("\n========== 1. VALID POWER READINGS BY SENSOR ==========")

clean_power = df[power_columns].where(df[power_columns] < 65000)

for building in df["Building"].unique():
    print("\nBUILDING:", building)

    for sensor in sorted(df.loc[df["Building"] == building, "SensorNumber"].unique()):
        sensor_data = df[
            (df["Building"] == building) &
            (df["SensorNumber"] == sensor)
        ]

        print("\nSensor:", sensor)

        for column in power_columns:
            values = sensor_data[column].where(
                sensor_data[column] < 65000
            )

            print(
                column,
                "| Valid:", values.count(),
                "| Median:", values.median(),
                "| Maximum:", values.max()
            )

print("\n========== 2. POWER FACTOR VALUES ==========")

for column in pf_columns:
    print("\n", column)
    print("Unique sample values:", sorted(df[column].unique())[:25])
    print("Values >= 65000:", (df[column] >= 65000).sum())

print("\n========== 3. ERROR AND ZERO VALUE CHECK ==========")

for column in power_columns:
    print("\n", column)
    print("Zero readings:", (df[column] == 0).sum())
    print("Values >= 65000:", (df[column] >= 65000).sum())

print("\n========== 4. SENSOR 5 AND SENSOR 12 SAMPLE ==========")

selected = df[
    (df["Building"] == "E_Building_C") &
    (df["SensorNumber"].isin([5, 12]))
]

print(
    selected[
        [
            "Date",
            "Time",
            "SensorNumber",
            "ActivePower A",
            "ActivePower B",
            "ActivePower C",
            "PowerFactor A",
            "PowerFactor B",
            "PowerFactor C"
        ]
    ].head(20).to_string(index=False)
)

print("\n========== INVESTIGATION COMPLETE ==========")
