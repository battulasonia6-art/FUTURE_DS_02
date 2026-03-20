import pandas as pd
import matplotlib.pyplot as plt
from sklearn.preprocessing import LabelEncoder
from sklearn.ensemble import RandomForestClassifier

df = pd.read_csv("outputs/advanced/enhanced_data.csv")

le = LabelEncoder()
for col in df.select_dtypes(include='object').columns:
    df[col] = le.fit_transform(df[col])

X = df.drop("churn", axis=1)
y = df["churn"]

model = RandomForestClassifier()
model.fit(X,y)

importances = pd.Series(model.feature_importances_, index=X.columns)
top = importances.sort_values(ascending=False).head(10)

plt.figure(figsize=(8,6))
top.plot(kind='barh')
plt.title("Top Churn Drivers")
plt.gca().invert_yaxis()
plt.tight_layout()
plt.savefig("outputs/advanced/churn_drivers.png")
plt.close()

print("Churn driver analysis complete.")