import sys
import pandas as pd
from pathlib import Path

folder = sys.argv[1] if len(sys.argv) > 1 else "external4"
DATA = Path(__file__).resolve().parent.parent / "data" / folder

for f in sorted(DATA.rglob("*.csv")):
    df = pd.read_csv(f)
    print(f"\n=== {f.name} === shape={df.shape}")
    print("columns:", list(df.columns))
    obj_cols = list(df.select_dtypes(include="object").columns)
    if not obj_cols:
        continue
    text_col = max(obj_cols, key=lambda c: df[c].astype(str).str.len().median())
    print("Likely text column:", text_col)
    cat_cols = [c for c in df.columns if df[c].nunique() <= 15]
    for col in cat_cols:
        print(f"\n'{col}' values:\n{df[col].value_counts(dropna=False)}")
    if cat_cols:
        for val in df[cat_cols[0]].dropna().unique()[:4]:
            row = df[df[cat_cols[0]] == val].iloc[0]
            print(f"\n[{cat_cols[0]}={val}]", str(row[text_col])[:300])
    else:
        print("Sample:", str(df[text_col].iloc[0])[:300])