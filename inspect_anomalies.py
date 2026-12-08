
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

print("\n========== ANOMALY INVESTIGATION ==========\n")

for (building, sensor), group in df.groupby(
    ["Building", "SensorNumber"]
):

    for col in columns:

        bad = group[group[col] >= 65000].copy()

        if len(bad) > 0:

            print("\n----------------------------------")
            print("Building:", building)
            print("Sensor:", sensor)
            print("Channel:", col)
            print("Suspicious records:", len(bad))

            print(
                bad[
                    ["Date", "Time", col]
                ].head(10).to_string(index=False)
            )

            print(
                "First suspicious timestamp:",
                bad["Timestamp"].min()
            )

            print(
                "Last suspicious timestamp:",
                bad["Timestamp"].max()
            )
