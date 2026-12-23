import pandas as pd
from sklearn.ensemble import RandomForestClassifier
import pickle

# Fixed path referencing the renamed dataset file
df = pd.read_csv("dataset/symptoms.csv")

X = df.drop("disease", axis = 1)
y = df["disease"]

model = RandomForestClassifier()
model.fit(X, y)

# Fixed extension from .pk1 to .pkl
pickle.dump(model, open("model.pkl", "wb"))

print("Model trained and saved successfully!")
