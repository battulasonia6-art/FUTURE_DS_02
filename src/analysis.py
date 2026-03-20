import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

os.makedirs("outputs/charts", exist_ok=True)

df = pd.read_csv("outputs/cleaned_data.csv")

print("Dataset Shape:", df.shape)
print("\nColumn Info:\n", df.info())
print("\nStatistics:\n", df.describe())

# Churn Count
plt.figure()
sns.countplot(x='Churn', data=df)
plt.title("Customer Churn Distribution")
plt.savefig("outputs/charts/churn_distribution.png")
plt.close()

# Monthly Charges vs Churn
plt.figure()
sns.boxplot(x='Churn', y='MonthlyCharges', data=df)
plt.title("Monthly Charges vs Churn")
plt.savefig("outputs/charts/monthly_charges_vs_churn.png")
plt.close()

# Contract Type vs Churn
plt.figure()
sns.countplot(x='Contract', hue='Churn', data=df)
plt.title("Contract Type vs Churn")
plt.savefig("outputs/charts/contract_vs_churn.png")
plt.close()

print("\nCharts saved in outputs/charts/")