# train_model.py
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score
import joblib

CSV_PATH = "C:\\Users\\DELTA2\\Downloads\\archive\\Website Phishing.csv"  # đường dẫn bạn đã upload
MODEL_PATH = "rf_phishing.joblib"

def load_and_prepare(csv_path):
    df = pd.read_csv(csv_path)
    # Danh sách đầy đủ (tùy bạn huấn luyện với feature nào)
    candidate_features = [
        'SFH',
        'popUpWindow',
        'SSLfinal_State',
        'Request_URL',
        'URL_of_Anchor',
        'web_traffic',
        'URL_Length',
        'age_of_domain',
        'having_IP_Address',
        'special_chars',
        'keywords',
        'url_len_raw',
        'special_chars_count',
    ]
    # Chỉ giữ những cột thực sự có trong CSV
    features = [f for f in candidate_features if f in df.columns]

    if 'Result' not in df.columns:
        raise ValueError("Không tìm thấy cột 'Result' trong CSV")

    df = df.dropna(subset=['Result'])
    X = df[features].fillna(0)
    y = df['Result'].replace({-1: 0, 1: 1})  # mapping: 1=phishing, -1=legit (tùy dataset của bạn)
    return X, y, features


def train_and_save(csv_path=CSV_PATH, model_path=MODEL_PATH):
    X, y, feats = load_and_prepare(csv_path)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    clf = RandomForestClassifier(n_estimators=200, random_state=42, n_jobs=-1)
    clf.fit(X_train, y_train)
    preds = clf.predict(X_test)
    print("Accuracy:", accuracy_score(y_test, preds))
    print(classification_report(y_test, preds))
    joblib.dump({"model": clf, "features": feats}, model_path)
    print("Saved model ->", model_path)

if __name__ == "__main__":
    train_and_save()
