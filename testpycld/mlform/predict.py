# predict.py
import os
import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, Optional
from fastapi.middleware.cors import CORSMiddleware
from allstart import extract_all_features  # Import hàm từ allstart.py

# Nếu bạn có hàm extract_features_from_url, import nó (nếu đặt ở extract_features.py)
try:
    from extract_features import extract_features_from_url
    HAVE_EXTRACTOR = True
except Exception:
    HAVE_EXTRACTOR = False

MODEL_PATH = os.getenv("MODEL_PATH", "rf_phishing.joblib")

app = FastAPI(title="Phishing Model Predict API")

# CORS cho dev — chỉnh lại domain khi deploy
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load model once
_model_data = None
def load_model():
    global _model_data
    if _model_data is None:
        _model_data = joblib.load(MODEL_PATH)
        if "features" not in _model_data or "model" not in _model_data:
            raise RuntimeError("rf_phishing.joblib must contain {'model':..., 'features': [...]} ")
    return _model_data

# Request body schemas
class PredictByFeatures(BaseModel):
    data: Dict[str, Any]  # dict of feature_name -> numeric

class PredictByUrl(BaseModel):
    url: str

# Utility: build dataframe with correct column order
def build_X_from_dict(features_dict: Dict[str, Any], feature_order):
    # ensure all features exist, fill missing with 0
    df = pd.DataFrame([features_dict])
    # Reindex to required order - missing columns become NaN, then fill with 0
    X = df.reindex(columns=feature_order).fillna(0)
    return X

@app.post("/predict/by-features")
def predict_by_features(payload: PredictByFeatures):
    try:
        model_data = load_model()
        clf = model_data["model"]
        feature_order = model_data["features"]
        X = build_X_from_dict(payload.data, feature_order)
        # predict_proba returns [prob_legit, prob_phish] assuming binary mapping used in training
        if hasattr(clf, "predict_proba"):
            proba = clf.predict_proba(X)[0]
            # Assume index 1 is phishing probability; if multiclass change accordingly
            prob_phish = float(proba[1]) if len(proba) > 1 else float(proba[0])
        else:
            prob_phish = float(clf.predict(X)[0])
        pred = int(clf.predict(X)[0])
        # Map probability to 0-10 score
        score_0_10 = round(prob_phish * 10, 2)
        return {
            "ok": True,
            "prediction": int(pred),
            "probability": prob_phish,
            "score_0_10": score_0_10
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/predict/by-url")
def predict_by_url(payload: PredictByUrl):
    try:
        url = payload.url
        
        # Trích xuất features từ URL
        features_dict = extract_all_features(url)
        print(f"Extracted features for {url}: {features_dict}")  # Debug
        
        # Gửi features vào model
        model_data = load_model()
        clf = model_data["model"]
        feature_order = model_data["features"]
        
        X = build_X_from_dict(features_dict, feature_order)
        prediction = clf.predict(X)[0]
        probabilities = clf.predict_proba(X)[0]
        
        # Tính score 0-10: Điểm AN TOÀN (1 - prob_phishing) * 10
        score_0_10 = round((1 - probabilities[1]) * 10, 1)  # Sửa ở đây!
        
        print(f"Prediction: {prediction}, Probabilities: {probabilities}, Score: {score_0_10}")  # Debug
        
        return {
            "url": url,
            "prediction": int(prediction),
            "probabilities": probabilities.tolist(),
            "score_0_10": score_0_10,
            "features": features_dict
        }
        
    except Exception as e:
        print(f"Error: {str(e)}")  # Debug
        raise HTTPException(status_code=500, detail=f"Lỗi xử lý: {str(e)}")

@app.get("/health")
def health():
    try:
        load_model()
        return {"ok": True}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
