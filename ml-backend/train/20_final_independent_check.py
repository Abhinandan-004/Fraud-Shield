"""
Independent check on the Zenodo validation set (never used for training
or tuning). Compares v3 and v4.
"""
import sys
import numpy as np
import pandas as pd
import joblib
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
sys.path.append(str(BASE))
from preprocessing import clean_email_text
from verdict import verdicts

DATA, MODEL_DIR = BASE / "data", BASE / "models"
NAMES = {0: "safe", 1: "phishing"}
ORDER = ["safe", "promotion", "suspicious", "phishing"]

df = pd.read_csv(DATA / "external5" / "Phishing_validation_emails.csv")
print("Columns:", list(df.columns), "| rows:", len(df))
text_col = max(df.select_dtypes(exclude="number").columns,
               key=lambda c: df[c].astype(str).str.len().median())
label_col = next(c for c in df.columns if c != text_col and df[c].nunique() <= 3)
print("Text column:", text_col, "| label column:", label_col)
print(df[label_col].value_counts())

df["text"] = df[text_col].astype(str).apply(clean_email_text)
df["y"] = df[label_col].astype(str).str.lower().str.contains("phish").astype(int)
own = set(pd.read_csv(DATA / "train.csv")["text"]) | set(pd.read_csv(DATA / "test.csv")["text"])
print("Exact overlap with original train/test:", df["text"].isin(own).sum())

for tag in ("v3", "v4"):
    model = joblib.load(MODEL_DIR / f"email_model_{tag}.pkl")
    vec = joblib.load(MODEL_DIR / f"tfidf_vectorizer_{tag}.pkl")
    P = model.predict_proba(vec.transform(df["text"]))
    df[f"verdict_{tag}"] = verdicts(P)
    tab = pd.crosstab(df["y"].map(NAMES), df[f"verdict_{tag}"], normalize="index")
    print(f"\n=== {tag} on Zenodo (n={len(df)}) ===")
    print((tab.reindex(columns=ORDER, fill_value=0) * 100).round(1).to_string())

print("\nv4: phishing emails shown as SAFE (first 6):")
for t in df[(df.y == 1) & (df.verdict_v4 == "safe")]["text"].head(6):
    print("*", t[:110])
print("\nv4: safe emails given a red PHISHING verdict (first 6):")
for t in df[(df.y == 0) & (df.verdict_v4 == "phishing")]["text"].head(6):
    print("*", t[:110])