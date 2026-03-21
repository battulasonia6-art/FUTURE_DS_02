import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os

os.makedirs("outputs/advanced", exist_ok=True)

df = pd.read_csv("outputs/cleaned_data.csv")

# Standardize column names
df.columns = df.columns.str.strip().str.lower()

# -------------------------------
# CUSTOMER LIFETIME VALUE
# -------------------------------
df['clv'] = df['monthlycharges'] * df['tenure']
avg_clv = df['clv'].mean()

# -------------------------------
# REVENUE LOSS FROM CHURN
# -------------------------------
churned = df[df['churn'] == 1]
revenue_loss = churned['clv'].sum()

# -------------------------------
# COHORT ANALYSIS
# -------------------------------
df['tenuregroup'] = pd.cut(
    df['tenure'],
    bins=[0,12,24,36,48,60,72],
    labels=['0-1yr','1-2yr','2-3yr','3-4yr','4-5yr','5-6yr']
)

cohort = df.groupby(['tenuregroup','churn']).size().unstack().fillna(0)

plt.figure(figsize=(10,6))
sns.heatmap(cohort, annot=True, fmt='.0f', cmap='YlGnBu')
plt.title("Customer Retention Cohort")
plt.savefig("outputs/advanced/cohort_heatmap.png")
plt.close()

# -------------------------------
# RISK SEGMENTATION
# -------------------------------
conditions = [
    (df['tenure'] < 12) & (df['monthlycharges'] > 70),
    (df['tenure'] < 12),
    (df['monthlycharges'] > 70)
]
choices = ['High Risk','Medium Risk','Medium Risk']
df['risklevel'] = np.select(conditions, choices, default='Low Risk')

# -------------------------------
# SAVE SUMMARY
# -------------------------------
summary = pd.DataFrame({
    "Metric": ["Average CLV","Revenue Loss from Churn"],
    "Value": [avg_clv, revenue_loss]
})
summary.to_csv("outputs/advanced/business_summary.csv", index=False)

df.to_csv("outputs/advanced/enhanced_data.csv", index=False)

print("Advanced analytics complete.")
