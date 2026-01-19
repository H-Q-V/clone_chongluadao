import sqlite3
import json
import os
import joblib
from flask import Flask, request, jsonify
from extract_features import extract_features_from_url
from urllib.parse import urlparse
from dotenv import load_dotenv
import google.generativeai as genai

# ---------- CONFIG ----------
MODEL_PATH = "rf_phishing.joblib"
DB_PATH = "checks.db"

# Load API key từ file .env
load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

app = Flask(__name__)

# ---------- MODEL ----------
_model_store = None
def load_model():
    global _model_store
    if _model_store is None:
        _model_store = joblib.load(MODEL_PATH)
    return _model_store

# ---------- DB INIT ----------
def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
    CREATE TABLE IF NOT EXISTS history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        url TEXT,
        features TEXT,
        prediction INTEGER,
        probability REAL,
        gemini_explanation TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    """)
    conn.commit()
    conn.close()

init_db()

# ---------- GEMINI HELPER ----------
def explain_with_gemini(url, features, prediction, probability):
    try:
        model = genai.GenerativeModel("gemini-2.5-flash")
        prompt = f"""
        Hãy phân tích website sau để đánh giá nguy cơ lừa đảo (phishing).

        URL: {url}
        Đặc trưng kỹ thuật: {json.dumps(features, ensure_ascii=False, indent=2)}
        Kết quả mô hình: {prediction} (xác suất: {probability:.2f})

        Hãy trả lời ngắn gọn:
        - Giải thích tại sao mô hình đưa ra kết quả này
        - Lời khuyên an toàn cho người dùng
        """

        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception as e:
        return f"[Gemini error] {str(e)}"

# ---------- ROUTES ----------
@app.route("/predict", methods=["POST"])
def predict():
    data = request.get_json()
    url = data.get("url")
    if not url:
        return jsonify({"error": "url missing"}), 400

    # Extract features
    try:
        features = extract_features_from_url(url)
    except Exception as e:
        return jsonify({"error": "feature extraction failed", "detail": str(e)}), 500

    # Load model and predict
    model_data = load_model()
    model = model_data['model']
    feats = model_data['features']
    X = [features.get(f, 0) for f in feats]
    proba = model.predict_proba([X])[0]
    pred = int(model.predict([X])[0])
    prob_phish = float(proba[1]) if len(proba) > 1 else 0.0

    # Gọi Gemini để giải thích
    gemini_text = explain_with_gemini(url, features, pred, prob_phish)

    # Lưu DB
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        INSERT INTO history (url, features, prediction, probability, gemini_explanation)
        VALUES (?, ?, ?, ?, ?)
    """, (url, json.dumps(features, ensure_ascii=False), pred, prob_phish, gemini_text))
    conn.commit()
    conn.close()

    # Trả kết quả JSON
    return jsonify({
        "url": url,
        "prediction": int(pred),
        "probability": prob_phish,
        "features": features,
        "gemini_explanation": gemini_text
    })

@app.route("/history", methods=["GET"])
def history():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        SELECT id, url, prediction, probability, gemini_explanation, created_at
        FROM history ORDER BY id DESC LIMIT 100
    """)
    rows = c.fetchall()
    conn.close()
    return jsonify([
        {
            "id": r[0],
            "url": r[1],
            "prediction": r[2],
            "probability": r[3],
            "gemini_explanation": r[4],
            "created_at": r[5]
        }
        for r in rows
    ])

if __name__ == "__main__":
    app.run(port=5000, debug=True)
