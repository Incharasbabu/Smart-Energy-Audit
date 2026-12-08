
import pandas as pd

file_path = "dataset/Energy_stats_buildingA&C_2026.csv"

df = pd.read_csv(file_path, sep=";", thousands=",")

print("\n========== DATASET OVERVIEW ==========")
print("Rows and columns:", df.shape)

print("\n========== COLUMN NAMES ==========")
print(df.columns.tolist())

print("\n========== DATE RANGE ==========")
print("First date:", df["Date"].iloc[0])
print("Last date:", df["Date"].iloc[-1])

print("\n========== BUILDING DISTRIBUTION ==========")
print(df["Building"].value_counts())

print("\n========== SENSOR DISTRIBUTION ==========")
print(df.groupby("Building")["SensorNumber"].nunique())

print("\n========== MISSING VALUES ==========")
print(df.isnull().sum())

print("\n========== FIRST FIVE RECORDS ==========")
print(df.head())

print("\n========== DATA TYPES ==========")
print(df.dtypes)
