"""
Retrain with modern phishing added, then compare old vs new model on
three test sets. Saves *_v2.pkl; v1 files are left untouched.
"""
import sys
import numpy as np
import pandas as pd
import joblib
from pathlib import Path
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GroupShuffleSplit

BASE = Path(__file__).resolve().parent.parent
sys.path.append(str(BASE))
from preprocessing import clean_email_text
from features import make_vectorizer

DATA, MODEL_DIR = BASE / "data", BASE / "models"
MODERN_WEIGHT = 3.0   # modern rows are few, so each counts 3x in training

def load_modern(name):
    for f in sorted((DATA / "external3").rglob(name)):
        df = pd.read_csv(f)
        if "body" in df.columns:
            df["text"] = (df["subject"].fillna("") + " " + df["body"].fillna("")).apply(clean_email_text)
            df["group"] = (df["subject"].fillna("").str.lower()
                           .str.replace(r"[^a-z]+", " ", regex=True).str.strip())
            df = df[df["text"].str.len() >= 20].drop_duplicates(subset="text")
            return df[["text", "label", "group"]]
    raise SystemExit(f"No {name} with a 'body' column found")

modern = pd.concat([load_modern("phishing.csv"), load_modern("legit.csv")], ignore_index=True)
modern["label"] = modern["label"].astype(int)
print("Modern emails after dedupe:\n", modern["label"].value_counts())

# Split by campaign (subject), never randomly
tr_idx, te_idx = next(GroupShuffleSplit(test_size=0.3, random_state=42)
                      .split(modern, groups=modern["group"]))
modern_tr, modern_te = modern.iloc[tr_idx], modern.iloc[te_idx]
print("Modern train:", len(modern_tr), "test:", len(modern_te))
print("Modern test classes:\n", modern_te["label"].value_counts())

old_tr = pd.read_csv(DATA / "train.csv")[["text", "label"]]
old_te = pd.read_csv(DATA / "test.csv")[["text", "label"]]
train = pd.concat([old_tr.assign(w=1.0),
                   modern_tr[["text", "label"]].assign(w=MODERN_WEIGHT)], ignore_index=True)

vec2 = make_vectorizer()
X_tr = vec2.fit_transform(train["text"])
model2 = LogisticRegression(max_iter=1000, class_weight="balanced")
model2.fit(X_tr, train["label"], sample_weight=train["w"])

# CEAS: independent set, minus anything we trained or tested on
ceas = pd.read_csv(DATA / "external" / "CEAS_08.csv").dropna(subset=["label"])
ceas["text"] = (ceas["subject"].fillna("") + " " + ceas["body"].fillna("")).apply(clean_email_text)
ceas["label"] = ceas["label"].astype(int)
seen = set(train["text"]) | set(old_te["text"]) | set(modern_te["text"])
ceas = ceas[~ceas["text"].isin(seen)]

model1 = joblib.load(MODEL_DIR / "email_model.pkl")
vec1 = joblib.load(MODEL_DIR / "tfidf_vectorizer.pkl")

def report(name, tag, model, vec, texts, y):
    p = model.predict_proba(vec.transform(texts))[:, 1]
    y = np.asarray(y)
    print(f"\n=== {name} | {tag} (n={len(y)}) ===")
    print(f"{'cutoff':>7} {'phishing caught':>16} {'false alarms':>13}")
    for t in (0.5, 0.7, 0.85):
        pred = p >= t
        rec = pred[y == 1].mean() if (y == 1).any() else float("nan")
        fpr = pred[y == 0].mean() if (y == 0).any() else float("nan")
        print(f"{t:7.2f} {rec:16.1%} {fpr:13.1%}")

for name, df in [("ORIGINAL TEST", old_te), ("CEAS (independent)", ceas),
                 ("MODERN TEST (held-out campaigns)", modern_te)]:
    report(name, "old model", model1, vec1, df["text"], df["label"])
    report(name, "NEW model", model2, vec2, df["text"], df["label"])

# Fingerprint check: what does the new model rely on?
terms = np.array(vec2.get_feature_names_out())
order = model2.coef_[0].argsort()
print("\nTop 25 words pushing toward PHISHING:\n", ", ".join(terms[order[::-1][:25]]))
print("\nTop 25 words pushing toward SAFE:\n", ", ".join(terms[order[:25]]))

joblib.dump(model2, MODEL_DIR / "email_model_v2.pkl")
joblib.dump(vec2, MODEL_DIR / "tfidf_vectorizer_v2.pkl")
print("\nSaved *_v2.pkl")