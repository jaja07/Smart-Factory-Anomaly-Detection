import json, joblib, os
import numpy as np

def init():
    global model
    model_path = os.path.join(os.getenv("AZUREML_MODEL_DIR"), "model.pkl")  # type: ignore
    model = joblib.load(model_path)

def run(raw_data):
    try:
        data = json.loads(raw_data)
        X = np.array([[data["vibration"], data["temperature"]]])
        
        prediction = model.predict(X)[0]
        
        # On force simplement le format texte (string) au lieu d'utiliser .item()
        return {"label": str(prediction)}
        
    except Exception as e:
        return {"error": str(e)}