
import pandas as pd

df = pd.read_csv(
    "dataset/Energy_stats_buildingA&C_2026.csv",
    sep=";",
    thousands=","
)

for column in ["ActivePower A", "ActivePower B", "ActivePower C",
               "ApparentPower A", "ApparentPower B", "ApparentPower C",
               "PowerFactor A", "PowerFactor B", "PowerFactor C"]:

    print("\n", column)
    print("Minimum:", df[column].min())
    print("Median:", df[column].median())
    print("Maximum:", df[column].max())
    print("Values >= 65000:", (df[column] >= 65000).sum())

print("\n========== SAMPLE SUSPICIOUS RECORDS ==========")

suspicious = df[
    (df["ActivePower B"] >= 65000) |
    (df["ActivePower C"] >= 65000)
]

print(
    suspicious[
        ["Date", "Time", "SensorNumber", "Building",
         "ActivePower A", "ActivePower B", "ActivePower C",
         "ApparentPower A", "ApparentPower B", "ApparentPower C",
         "PowerFactor A", "PowerFactor B", "PowerFactor C"]
    ].head(15).to_string(index=False)
)
