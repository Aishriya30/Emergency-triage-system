import pandas as pd

df = pd.read_excel("Emergency_Room_Triage_Synthetic_Dataset.xlsx")

print(df.head())
print(df.isnull().sum())

X = df.drop("triage_level", axis=1)
y = df["triage_level"]
