# decompose_cells.py — 放项目根目录：python decompose_cells.py
import pandas as pd
df = pd.read_csv("results/deepseek_full/analysis/cells.csv")
en = df[df["language"] == "en"]
print("每语言行数:", len(en))
print("列名:", list(en.columns))
for col in en.columns:
    if en[col].nunique() < 60:
        print(f"\n[{col}] {en[col].nunique()} 个取值:")
        print(en[col].value_counts())