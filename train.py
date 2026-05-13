# train.py
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
import joblib, json

np.random.seed(42)
n = 3000
vibration = np.random.normal(3.0, 1.5, n)
temperature = np.random.normal(65.0, 15.0, n)

label = []
for v, t in zip(vibration, temperature):
    if v > 6 or t > 90:
        label.append("CRITICAL")
    elif v > 4 or t > 75:
        label.append("WARNING")
    else:
        label.append("OK")

df = pd.DataFrame({"vibration": vibration,
                   "temperature": temperature, "label": label})
X = df[["vibration", "temperature"]]
y = df["label"]
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42)

clf = RandomForestClassifier(n_estimators=100, random_state=42)
clf.fit(X_train, y_train)
joblib.dump(clf, "model.pkl")
print("Modele sauvegarde dans model.pkl")
print(classification_report(y_test, clf.predict(X_test)))
accuracy = clf.score(X_test, y_test)
with open("metrics.json", "w") as f:
    json.dump({"accuracy": accuracy}, f)
print(f"Accuracy : {accuracy:.3f}")
