"""
Inspect the big 3-class dataset in chunks (it's 630 MB, so we never
load it all at once).
"""
import pandas as pd
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data" / "external2"
csv_path = next(DATA.glob("*.csv"))
print("File:", csv_path.name)

head = pd.read_csv(csv_path, nrows=5)
print("Columns:", list(head.columns))
print(head.head(3).to_string()[:1500])

label_cols = [c for c in head.columns
              if c.lower() in ("label", "labels", "class", "target", "type", "category")]
print("\nLabel column guess:", label_cols)

total, counts, lengths = 0, {}, []
for chunk in pd.read_csv(csv_path, chunksize=50_000):
    total += len(chunk)
    for col in label_cols:
        for k, v in chunk[col].value_counts().items():
            counts[(col, k)] = counts.get((col, k), 0) + v
    text_col = next((c for c in chunk.columns if c.lower() in ("text", "email", "body", "message")), None)
    if text_col:
        lengths.append(chunk[text_col].astype(str).str.len().median())

print("\nTotal rows:", total)
for k, v in sorted(counts.items(), key=lambda x: str(x[0])):
    print(k, v)
if lengths:
    print("Median text length (avg of chunks):", round(sum(lengths) / len(lengths)))