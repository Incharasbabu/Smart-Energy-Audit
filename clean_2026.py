
import pandas as pd
import numpy as np

# Load original dataset
input_file = "dataset/Energy_stats_buildingA&C_2026.csv"

df = pd.read_csv(
    input_file,
    sep=";",
    thousands=","
)

# Columns that require suspicious-value screening
measurement_columns = [
    "ActivePower A", "ActivePower B", "ActivePower C",
    "ApparentPower A", "ApparentPower B", "ApparentPower C",
    "PowerFactor A", "PowerFactor B", "PowerFactor C"
]

# Preserve original values in a separate working copy
clean_df = df.copy()

# Identify suspicious records before replacing values
clean_df["QualityFlag"] = (
    clean_df[measurement_columns] >= 65000
).any(axis=1)

# Count suspicious values in each column
print("\n========== SUSPICIOUS VALUES ==========")

for column in measurement_columns:
    count = (clean_df[column] >= 65000).sum()
    print(column, ":", count)

# Replace suspicious measurements with NaN
for column in measurement_columns:
    clean_df.loc[clean_df[column] >= 65000, column] = np.nan

# Save cleaned copy
output_file = "dataset/energy_2026_cleaned.csv"

clean_df.to_csv(output_file, index=False)

print("\n========== CLEANING SUMMARY ==========")
print("Original records:", len(df))
print("Cleaned records:", len(clean_df))
print("Flagged records:", clean_df["QualityFlag"].sum())
print("Missing values after cleaning:")
print(clean_df[measurement_columns].isnull().sum())

print("\nCleaned dataset saved to:", output_file)
