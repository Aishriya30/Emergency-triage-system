import pandas as pd
import pickle

model = pickle.load(open("triage_model.pkl", "rb"))
df = pd.read_excel("Emergency_Room_Triage_Synthetic_Dataset.xlsx")

features = df.drop("triage_level", axis=1).columns
importance = model.feature_importances_

print("Feature Importance:")
for f, i in zip(features, importance):
    print(f"{f}: {round(i, 3)}")
