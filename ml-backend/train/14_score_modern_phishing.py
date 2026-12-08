"""
How does the current model score MODERN phishing? Informs whether a
0.85 phishing cutoff is safe.
"""
import sys
import numpy as np
import pandas as pd
import joblib
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
sys.path.append(str(BASE))
from preprocessing import clean_email_text

model = joblib.load(BASE / "models" / "email_model.pkl")
vec = joblib.load(BASE / "models" / "tfidf_vectorizer.pkl")

def load(name):
    for f in sorted((BASE / "data" / "external3").rglob(name)):
        df = pd.read_csv(f)
        if "body" in df.columns:   # the human-written files have a body column
            df["text"] = (df["subject"].fillna("") + " " + df["body"].fillna("")).apply(clean_email_text)
            return df[df["text"].str.len() >= 20].reset_index(drop=True)
    raise SystemExit(f"No {name} with a 'body' column found")

def report(name, df):
    p = model.predict_proba(vec.transform(df["text"]))[:, 1]
    print(f"\n=== {name}: {len(df)} emails ===")
    print("mean probability: %.2f" % p.mean())
    for t in (0.40, 0.50, 0.85):
        print(f"share scoring >= {t:.2f}: {(p >= t).mean():.1%}")
    return p

phish, legit = load("phishing.csv"), load("legit.csv")
p = report("modern phishing", phish)
report("legit (human-written)", legit)

print("\nLowest-scoring phishing (these would be missed at 0.85):")
for i in np.argsort(p)[:6]:
    print(f"{p[i]:.2f} | {str(phish['subject'].iloc[i])[:70]}")