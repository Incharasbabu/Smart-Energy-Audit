
import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("dataset/energy_2026_cleaned.csv")

# Extract hour from the Time column
df["Hour"] = pd.to_datetime(
    df["Time"],
    errors="coerce"
).dt.hour

power_columns = [
    "ActivePower A",
    "ActivePower B",
    "ActivePower C"
]

# Calculate median readings for each hour
hourly = (
    df.groupby(["Building", "Hour"])[power_columns]
    .median()
    .reset_index()
)

# Plot each building separately
for building in hourly["Building"].unique():

    data = hourly[hourly["Building"] == building]

    plt.figure(figsize=(12, 6))

    for column in power_columns:
        plt.plot(
            data["Hour"],
            data[column],
            marker="o",
            label=column
        )

    plt.title(f"{building} - Hourly Median Active Power")
    plt.xlabel("Hour of Day")
    plt.ylabel("Median Active Power (raw units)")
    plt.xticks(range(24))
    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()

    filename = building + "_hourly_trend.png"
    plt.savefig(filename, dpi=300)
    plt.show()

    print("Saved:", filename)

print("Hourly analysis completed!")
