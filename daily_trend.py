
import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("dataset/energy_2026_cleaned.csv")

# Convert dates
df["Date"] = pd.to_datetime(
    df["Date"],
    dayfirst=True
)

power_columns = [
    "ActivePower A",
    "ActivePower B",
    "ActivePower C"
]

# Calculate daily median readings
daily = (
    df.groupby(["Building", "Date"])[power_columns]
    .median()
    .reset_index()
)

# Generate one graph for each building
for building in daily["Building"].unique():

    data = daily[daily["Building"] == building]

    plt.figure(figsize=(12, 6))

    for column in power_columns:
        plt.plot(
            data["Date"],
            data[column],
            marker="o",
            label=column
        )

    plt.title(f"{building} - Daily Median Active Power")
    plt.xlabel("Date")
    plt.ylabel("Median Active Power (raw units)")
    plt.xticks(rotation=45)
    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()

    filename = building + "_daily_trend.png"

    plt.savefig(filename, dpi=300)
    plt.show()

    print("Saved:", filename)

print("\nDaily trend analysis completed!")
