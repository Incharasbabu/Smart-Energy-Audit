
import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("dataset/energy_2026_cleaned.csv")

power_columns = [
    "ActivePower A",
    "ActivePower B",
    "ActivePower C"
]

summary = (
    df.groupby(["Building", "SensorNumber"])[power_columns]
    .median()
    .reset_index()
)

for building in summary["Building"].unique():

    building_data = summary[
        summary["Building"] == building
    ]

    plt.figure(figsize=(12, 6))

    x = range(len(building_data))
    width = 0.25

    plt.bar(
        [i - width for i in x],
        building_data["ActivePower A"],
        width,
        label="Channel A"
    )

    plt.bar(
        x,
        building_data["ActivePower B"],
        width,
        label="Channel B"
    )

    plt.bar(
        [i + width for i in x],
        building_data["ActivePower C"],
        width,
        label="Channel C"
    )

    plt.xlabel("Sensor Number")
    plt.ylabel("Median Active Power (raw units)")
    plt.title(f"{building} - Sensor-wise Median Active Power")

    plt.xticks(
        list(x),
        building_data["SensorNumber"]
    )

    plt.legend()
    plt.grid(axis="y", alpha=0.3)
    plt.tight_layout()

    filename = building + "_sensor_power.png"
    plt.savefig(filename, dpi=300)
    plt.show()

    print("Saved:", filename)
