"""
v4: add REAL bulk mail (weak labels) to the promotion class.
CEAS legit mail is split by sender domain: half trains, half stays unseen.
CEAS spam is never trained on. Weak label: footer -> promotion.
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
from verdict import verdicts
from data_loading import load_modern, load_ceas

DATA, MODEL_DIR = BASE / "data", BASE / "models"
NAMES = {0: "safe", 1: "phishing", 2: "promotion"}
ORDER = ["safe", "promotion", "suspicious", "phishing"]

modern = pd.concat([load_modern(DATA, "phishing.csv"), load_modern(DATA, "legit.csv")], ignore_index=True)
modern["label"] = modern["label"].astype(int)
i_tr, i_te = next(GroupShuffleSplit(test_size=0.3, random_state=42).split(modern, groups=modern["group"]))
modern_tr, modern_te = modern.iloc[i_tr], modern.iloc[i_te]

old_tr = pd.read_csv(DATA / "train.csv")[["text", "label"]]
old_te = pd.read_csv(DATA / "test.csv")[["text", "label"]]
promo = pd.read_csv(DATA / "promo_synthetic.csv")
promo["text"] = promo["text"].apply(clean_email_text)

ceas = load_ceas(DATA)
legit = ceas[ceas["label"] == 0].copy()
legit["label"] = np.where(legit["bulk_footer"], 2, 0)      # weak label
spam = ceas[ceas["label"] == 1]                              # test only
j_tr, j_te = next(GroupShuffleSplit(test_size=0.5, random_state=42).split(legit, groups=legit["group"]))
legit_tr, legit_te = legit.iloc[j_tr], legit.iloc[j_te]

train = pd.concat([old_tr.assign(w=1.0),
                   modern_tr[["text", "label"]].assign(w=3.0),
                   promo[["text", "label"]].assign(w=1.0),
                   legit_tr[["text", "label"]].assign(w=1.0)], ignore_index=True)
seen = set(train["text"])
legit_te = legit_te[~legit_te["text"].isin(seen)]
spam = spam[~spam["text"].isin(seen)]
print("Training rows per class:\n", train["label"].map(NAMES).value_counts())
print("Held-out CEAS legit:", legit_te["group"].nunique(), "sender domains,", len(legit_te), "emails")

vec4 = make_vectorizer()
model4 = LogisticRegression(max_iter=1000, class_weight="balanced")
model4.fit(vec4.fit_transform(train["text"]), train["label"], sample_weight=train["w"])

model3 = joblib.load(MODEL_DIR / "email_model_v3.pkl")
vec3 = joblib.load(MODEL_DIR / "tfidf_vectorizer_v3.pkl")

def report(name, model, vec, texts, y):
    v = verdicts(model.predict_proba(vec.transform(texts)))
    tab = pd.crosstab(pd.Series(np.asarray(y)).map(NAMES), pd.Series(v, name="verdict"),
                      normalize="index").reindex(columns=ORDER, fill_value=0)
    print(f"\n=== {name} (n={len(v)}) ===")
    print((tab * 100).round(1).to_string())

report("ORIGINAL TEST | v4", model4, vec4, old_te["text"], old_te["label"])
report("MODERN TEST | v4", model4, vec4, modern_te["text"], modern_te["label"])
report("CEAS held-out senders, legit (promotion row = footer mail) | v4", model4, vec4, legit_te["text"], legit_te["label"])
report("CEAS held-out senders, legit | v3 for comparison", model3, vec3, legit_te["text"], legit_te["label"])
report("CEAS spam, never trained on (label 1 = all spam) | v4", model4, vec4, spam["text"], spam["label"])
report("CEAS spam | v3 for comparison", model3, vec3, spam["text"], spam["label"])

fp = DATA / "false_positives.txt"
if fp.exists():
    emails = [e.strip() for e in fp.read_text(encoding="utf-8").split("-----") if e.strip()]
    P = model4.predict_proba(vec4.transform([clean_email_text(e) for e in emails]))
    print("\n=== Sample emails | v4 ===")
    for e, p in zip(emails, P):
        print(f"{e[:55]!r}\n   safe={p[0]:.2f} phishing={p[1]:.2f} promotion={p[2]:.2f}"
              f" -> {verdicts(p.reshape(1, -1))[0]}")

terms = np.array(vec4.get_feature_names_out())
for c in (1, 2):
    print(f"\nTop 25 words for {NAMES[c]}:\n", ", ".join(terms[model4.coef_[c].argsort()[::-1][:25]]))

joblib.dump(model4, MODEL_DIR / "email_model_v4.pkl")
joblib.dump(vec4, MODEL_DIR / "tfidf_vectorizer_v4.pkl")
print("\nSaved *_v4.pkl")