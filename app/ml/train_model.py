# app/ml/train_model.py
import os, json, re
import pandas as pd
from collections import Counter
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.metrics import classification_report, accuracy_score
import joblib

# ---- Paths ----
DATA_CSV   = os.getenv("TRAIN_DATA", "app/ml/data/disease_prescriptions.csv")
ART_DIR    = "app/ml/models"
TFIDF_PKL  = os.path.join(ART_DIR, "tfidf.pkl")
CLF_PKL    = os.path.join(ART_DIR, "clf.pkl")
LABEL_JSON = os.path.join(ART_DIR, "label_index.json")

def normalize_symptoms(text: str) -> str:
    """Basic cleanup + synonym mapping"""
    if not isinstance(text, str):
        return ""
    t = text.lower()
    t = re.sub(r"[;,\|/]+", " ", t)
    t = re.sub(r"\s+", " ", t).strip()
    synonyms = {
        "pyrexia": "fever",
        "dyspnea": "shortness of breath",
        "cold": "common cold",
        "cough with phlegm": "productive cough",
    }
    for k, v in synonyms.items():
        t = t.replace(k, v)
    return t

def load_data(path: str):
    if not os.path.exists(path):
        raise FileNotFoundError(f"CSV not found at: {path}")
    df = pd.read_csv(path, encoding="utf-8")
    needed = {"Disease", "Symptoms"}
    if not needed.issubset(df.columns):
        raise ValueError(f"CSV must include columns {needed}. Found: {list(df.columns)}")
    df = df.dropna(subset=["Disease", "Symptoms"]).copy()

    # expand multiple symptom variants → multiple rows
    rows = []
    for _, row in df.iterrows():
        disease = str(row["Disease"])
        presc = str(row.get("Prescription", ""))
        remedies = str(row.get("HomeRemedies", ""))
        for part in str(row["Symptoms"]).split("|"):
            rows.append({
                "Disease": disease,
                "Symptoms": normalize_symptoms(part),
                "Prescription": presc,
                "HomeRemedies": remedies
            })
    return pd.DataFrame(rows)

def main():
    os.makedirs(ART_DIR, exist_ok=True)
    print(f"📄 Loading: {DATA_CSV}")
    df = load_data(DATA_CSV)
    X, y = df["Symptoms"].values, df["Disease"].values

    counts = Counter(y)
    print("📊 Class counts:", dict(counts))

    use_split = min(counts.values()) >= 2 and len(df) >= 20
    if use_split:
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.25, random_state=42, stratify=y
        )
    else:
        X_train, y_train, X_test, y_test = X, y, None, None

    pipe = Pipeline([
        ("tfidf", TfidfVectorizer(ngram_range=(1, 2), min_df=1)),
        ("clf", LogisticRegression(max_iter=1000, class_weight="balanced"))
    ])

    print("🧠 Training...")
    pipe.fit(X_train, y_train)

    if X_test is not None:
        print("✅ Evaluating...")
        y_pred = pipe.predict(X_test)
        print("Accuracy:", accuracy_score(y_test, y_pred))
        print(classification_report(y_test, y_pred, zero_division=0))
    else:
        print("⚠️ Small dataset: trained on all samples only.")

    # Save
    joblib.dump(pipe.named_steps["tfidf"], TFIDF_PKL)
    joblib.dump(pipe.named_steps["clf"],   CLF_PKL)
    labels = sorted(df["Disease"].unique().tolist())
    with open(LABEL_JSON, "w", encoding="utf-8") as f:
        json.dump({i: lbl for i, lbl in enumerate(labels)}, f, ensure_ascii=False, indent=2)

    print("💾 Saved model + vectorizer + label index.")

if __name__ == "__main__":
    main()
