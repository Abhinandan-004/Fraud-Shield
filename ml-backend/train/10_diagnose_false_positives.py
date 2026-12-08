"""
Show WHY the model flagged each email: its probability and the words
pushing it toward 'phishing'.
"""
import sys
import joblib
import numpy as np
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
sys.path.append(str(BASE))
from preprocessing import clean_email_text

model = joblib.load(BASE / "models" / "email_model_v2.pkl")
vec = joblib.load(BASE / "models" / "tfidf_vectorizer_v2.pkl")
terms = np.array(vec.get_feature_names_out())

raw = (BASE / "data" / "false_positives.txt").read_text(encoding="utf-8")
emails = [e.strip() for e in raw.split("-----") if e.strip()]

for i, email in enumerate(emails, 1):
    X = vec.transform([clean_email_text(email)])
    proba = model.predict_proba(X)[0, 1]
    contrib = X.toarray().ravel() * model.coef_[0]   # tf-idf value x weight
    top = [j for j in contrib.argsort()[::-1][:8] if contrib[j] > 0]
    print(f"\nEmail {i}: phishing probability = {proba:.2f}")
    print("Pushed toward phishing by:",
          ", ".join(f"{terms[j]} ({contrib[j]:.2f})" for j in top))