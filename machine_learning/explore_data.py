import pandas as pd
from pathlib import Path

# Dataset path
dataset_path = Path(__file__).parent / "dataset" / "creditcard.csv"

# Load dataset
df = pd.read_csv(dataset_path)

# Display first 5 rows
print("First 5 rows:")
print(df.head())

# Dataset dimensions
print("\nDataset Shape:")
print(df.shape)

# Column names
print("\nColumns:")
print(df.columns)

# Dataset information
print("\nDataset Information:")
df.info()

# Missing values
print("\nMissing Values:")
print(df.isnull().sum())

# Duplicate records
print("\nDuplicate Records:")
print(df.duplicated().sum())

# Class distribution
print("\nClass Distribution:")
print(df["Class"].value_counts())

# Statistical information
print("\nStatistical Summary:")
print(df.describe())