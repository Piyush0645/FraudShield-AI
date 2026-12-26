import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

BASE_DIR = Path(__file__).parent

# Load dataset
df = pd.read_csv(BASE_DIR / "dataset" / "creditcard.csv")

# Clean dataset
df = df.drop_duplicates().dropna()

# Separate genuine and fraudulent transactions
genuine = df[df["Class"] == 0]
fraud = df[df["Class"] == 1]

print("Genuine transactions:", len(genuine))
print("Fraud transactions:", len(fraud))

# 1. Class distribution
plt.figure(figsize=(7, 5))

plt.bar(
    ["Genuine", "Fraud"],
    [len(genuine), len(fraud)],
    color=["green", "red"]
)

plt.title("Transaction Class Distribution")
plt.ylabel("Number of Transactions")
plt.tight_layout()
plt.show()

# 2. Transaction amount distribution
plt.figure(figsize=(8, 5))

plt.hist(
    genuine["Amount"],
    bins=50,
    alpha=0.6,
    label="Genuine",
    density=True
)

plt.hist(
    fraud["Amount"],
    bins=50,
    alpha=0.6,
    label="Fraud",
    density=True
)

plt.title("Transaction Amount Distribution")
plt.xlabel("Amount")
plt.ylabel("Density")
plt.legend()
plt.tight_layout()
plt.show()

# 3. Transaction time distribution
plt.figure(figsize=(8, 5))

plt.hist(
    genuine["Time"] / 3600,
    bins=50,
    alpha=0.6,
    label="Genuine",
    density=True
)

plt.hist(
    fraud["Time"] / 3600,
    bins=50,
    alpha=0.6,
    label="Fraud",
    density=True
)

plt.title("Transaction Time Distribution")
plt.xlabel("Elapsed Time (Hours)")
plt.ylabel("Density")
plt.legend()
plt.tight_layout()
plt.show()

# 4. Correlation heatmap
correlation = df.corr()

plt.figure(figsize=(12, 10))

plt.imshow(
    correlation,
    cmap="coolwarm",
    vmin=-1,
    vmax=1
)

plt.colorbar(label="Correlation")

plt.xticks(
    range(len(correlation.columns)),
    correlation.columns,
    rotation=90
)

plt.yticks(
    range(len(correlation.columns)),
    correlation.columns
)

plt.title("Feature Correlation Heatmap")
plt.tight_layout()
plt.show()

# 5. Statistical comparison
print("\nGenuine transaction statistics:")
print(genuine["Amount"].describe())

print("\nFraud transaction statistics:")
print(fraud["Amount"].describe())

print("\nTop features correlated with fraud:")
print(
    correlation["Class"]
    .drop("Class")
    .abs()
    .sort_values(ascending=False)
    .head(10)
)

print("\nEDA completed successfully!")