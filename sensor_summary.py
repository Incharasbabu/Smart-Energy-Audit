
import pandas as pd

df = pd.read_csv("dataset/energy_2026_cleaned.csv")

power_columns = [
    "ActivePower A",
    "ActivePower B",
    "ActivePower C"
]

summary = (
    df.groupby(["Building", "SensorNumber"])[power_columns]
    .median()
    .round(2)
)

print("\n========== SENSOR-WISE MEDIAN ACTIVE POWER ==========")
print(summary.to_string())

print("\n========== NUMBER OF READINGS PER SENSOR ==========")

print(
    df.groupby(["Building", "SensorNumber"])
    .size()
    .to_string()
)
