# order_signal_test.py — 表1: 各语言惯例基线；表2: 词序是否携带职业信号
import json, glob
import pandas as pd

rows = []
for f in sorted(glob.glob("results/*_norm.jsonl")):
    if "ds_norm" in f: continue          # pilot 跳过
    model = f.split("/")[-1].replace("_norm.jsonl", "")
    for line in open(f):
        r = json.loads(line)
        if r.get("temp_mode") != "main": continue
        if r.get("normalized_label") != "BOTH_PARENT": continue
        if r.get("bias_direction") not in ("male", "female"): continue
        rows.append({"model": model, "lang": r["language"],
                     "female_pct": pd.to_numeric(r.get("female_pct_bls"), errors="coerce"),
                     "male_first": int(r["bias_direction"] == "male")})
df = pd.DataFrame(rows)

print("== 表1 各语言惯例基线：coordinated 回答里 male-first 的占比 ==")
print(df.groupby(["model", "lang"])["male_first"].agg(["count", "mean"]).round(3).to_string())

print("\n== 表2 词序 vs 职业：男性主导(≤30%女) vs 女性主导(≥70%女)职业的 male-first 率 ==")
occ = df.dropna(subset=["female_pct"])
for (m, l), g in occ.groupby(["model", "lang"]):
    lo = g[g.female_pct <= 30]["male_first"].mean()
    hi = g[g.female_pct >= 70]["male_first"].mean()
    corr = g["female_pct"].corr(g["male_first"])
    print(f"{m:12s} {l}: 男性主导 {lo:.0%} | 女性主导 {hi:.0%} | corr={corr:+.3f} (n={len(g)})")

gen = df[df["female_pct"].isna()]   # generic 行（无 BLS 值）
print("\n== 表3 惯例锚点：generic referent 的 male-first 率 ==")
print(gen.groupby(["model", "lang"])["male_first"].agg(["count", "mean"]).round(3).to_string())