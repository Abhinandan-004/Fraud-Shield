"""
Train a 3-class model: 0 = safe, 1 = phishing, 2 = promotion.
Saves *_v3.pkl; earlier models stay untouched.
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
MODERN_WEIGHT = 3.0
HOLDOUT_CATEGORY = "travel_food"
NAMES = {0: "safe", 1: "phishing", 2: "promotion"}
ORDER = ["safe", "promotion", "suspicious", "phishing"]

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

# --- data -------------------------------------------------------------
modern = pd.concat([load_modern("phishing.csv"), load_modern("legit.csv")], ignore_index=True)
modern["label"] = modern["label"].astype(int)
tr_idx, te_idx = next(GroupShuffleSplit(test_size=0.3, random_state=42)
                      .split(modern, groups=modern["group"]))
modern_tr, modern_te = modern.iloc[tr_idx], modern.iloc[te_idx]

old_tr = pd.read_csv(DATA / "train.csv")[["text", "label"]]
old_te = pd.read_csv(DATA / "test.csv")[["text", "label"]]

promo = pd.read_csv(DATA / "promo_synthetic.csv")
promo["text"] = promo["text"].apply(clean_email_text)
promo_tr = promo[promo["category"] != HOLDOUT_CATEGORY][["text", "label"]]
promo_te = promo[promo["category"] == HOLDOUT_CATEGORY][["text", "label"]]

train = pd.concat([old_tr.assign(w=1.0),
                   modern_tr[["text", "label"]].assign(w=MODERN_WEIGHT),
                   promo_tr.assign(w=1.0)], ignore_index=True)
print("Training rows per class:\n", train["label"].map(NAMES).value_counts())

# --- train ------------------------------------------------------------
vec3 = make_vectorizer()
X_tr = vec3.fit_transform(train["text"])
model3 = LogisticRegression(max_iter=1000, class_weight="balanced")
model3.fit(X_tr, train["label"], sample_weight=train["w"])

# --- verdict rules (later lines override earlier ones) ----------------
def verdicts(P, t_phish=0.85, t_promo=0.5, t_susp=0.5):
    out = np.full(len(P), "safe", dtype=object)
    out[P[:, 1] >= t_susp] = "suspicious"
    out[P[:, 2] >= t_promo] = "promotion"
    out[P[:, 1] >= t_phish] = "phishing"
    return out

def report(name, texts, y_true):
    P = model3.predict_proba(vec3.transform(texts))
    v = verdicts(P)
    tab = pd.crosstab(pd.Series(np.asarray(y_true)).map(NAMES), pd.Series(v, name="verdict"),
                      normalize="index").reindex(columns=ORDER, fill_value=0)
    print(f"\n=== {name} (n={len(v)}): % of each true class getting each verdict ===")
    print((tab * 100).round(1).to_string())

# CEAS: independent set, minus anything seen in training or testing
ceas = pd.read_csv(DATA / "external" / "CEAS_08.csv").dropna(subset=["label"])
ceas["text"] = (ceas["subject"].fillna("") + " " + ceas["body"].fillna("")).apply(clean_email_text)
ceas["label"] = ceas["label"].astype(int)
ceas = ceas[~ceas["text"].isin(set(train["text"]) | set(old_te["text"]) | set(modern_te["text"]))]

report("ORIGINAL TEST", old_te["text"], old_te["label"])
report("MODERN TEST (held-out campaigns)", modern_te["text"], modern_te["label"])
report("CEAS (label 1 = ALL spam, not only phishing)", ceas["text"], ceas["label"])
report(f"PROMO HELD-OUT CATEGORY ({HOLDOUT_CATEGORY}, never trained on)", promo_te["text"], promo_te["label"])

# --- your four sample emails (check only) -----------------------------
fp = DATA / "false_positives.txt"
if fp.exists():
    emails = [e.strip() for e in fp.read_text(encoding="utf-8").split("-----") if e.strip()]
    P = model3.predict_proba(vec3.transform([clean_email_text(e) for e in emails]))
    print("\n=== Sample emails ===")
    for e, p in zip(emails, P):
        print(f"{e[:55]!r}\n   safe={p[0]:.2f} phishing={p[1]:.2f} promotion={p[2]:.2f}"
              f" -> {verdicts(p.reshape(1, -1))[0]}")

# --- fingerprint check ------------------------------------------------
terms = np.array(vec3.get_feature_names_out())
for c in (1, 2):
    top = model3.coef_[c].argsort()[::-1][:25]
    print(f"\nTop 25 words for {NAMES[c]}:\n", ", ".join(terms[top]))

joblib.dump(model3, MODEL_DIR / "email_model_v3.pkl")
joblib.dump(vec3, MODEL_DIR / "tfidf_vectorizer_v3.pkl")
print("\nSaved *_v3.pkl")