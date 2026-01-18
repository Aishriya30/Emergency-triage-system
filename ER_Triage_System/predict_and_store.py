import pandas as pd
import pickle
import sqlite3

model = pickle.load(open("triage_model.pkl", "rb"))

patient_data = pd.DataFrame([{
    "age": 70,
    "heart_rate": 145,
    "bp": 85,
    "oxygen": 88,
    "temperature": 39.8,
    "pain_score": 9
}])

prediction = model.predict(patient_data)[0]

print("Predicted Triage Level:", prediction)
