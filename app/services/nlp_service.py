import os, json, joblib
from config import AppConfig  

PRESC_JSON = os.getenv("PRESC_JSON", "app/data/prescriptions.json")

class DiseasePredictor:
    def __init__(self, cfg: AppConfig | None = None):
        cfg = cfg or AppConfig()
        self.tfidf = joblib.load(cfg.ML_TFIDF_PATH)  # app/ml/models/tfidf.pkl
        self.clf   = joblib.load(cfg.ML_CLF_PATH)    # app/ml/models/clf.pkl
        # load lookup once
        try:
            with open(PRESC_JSON, "r", encoding="utf-8") as f:
                self.lookup = json.load(f)
        except Exception:
            self.lookup = {}

    def predict(self, text: str):
        X = self.tfidf.transform([text.lower()])
        probs = self.clf.predict_proba(X)[0]
        idx = probs.argmax()
        label = self.clf.classes_[idx]
        conf = float(probs[idx])

        # enrich from lookup
        info = self.lookup.get(label, {})
        return {
            "disease": label,
            "confidence": conf,
            "prescription": info.get("prescription", []),
            "home_remedies": info.get("home_remedies", [])
        }
