"""Occupation-group analysis (老师's directive #2).

Runs on the B-version tables (analysis_main13_fixed = commitment-only, the
metric 老师 chose as the main one). The grouping columns already live in
cells.csv (`bls_stratum`, and `stereotype_bucket` if present), so no external
file is needed — the script discovers and prints whatever groups exist.

Usage:  python group_analysis.py | tee group_analysis.txt
Paste the full output back for interpretation.
"""
import pandas as pd

MODELS = [("deepseek_full", "DeepSeek"), ("haiku45_full", "Claude-Haiku"),
          ("gpt_full", "GPT"), ("qwen_full", "Qwen"), ("gemini_full", "Gemini")]
ADIR = "analysis_main13_fixed"          # B 版口径；想看 0.7-A 版就改成 analysis_main13
LANGS = ["en", "ko", "ja", "es", "zh"]

frames = []
for d, name in MODELS:
    df = pd.read_csv(f"results/{d}/{ADIR}/cells.csv")
    df["model_name"] = name
    frames.append(df)
cells = pd.concat(frames, ignore_index=True)
occ = cells[cells["referent"] == "occupation"].copy()
occ["female_pct_bls"] = pd.to_numeric(occ["female_pct_bls"], errors="coerce")

GROUP = "bls_stratum"

print("== 0. 分组盘点（数据里实际存在的组） ==")
inv = (occ.groupby(GROUP)
          .agg(n_occupations=("occupation_id", "nunique"),
               female_pct_min=("female_pct_bls", "min"),
               female_pct_max=("female_pct_bls", "max")))
print(inv.to_string())
if "stereotype_bucket" in occ.columns and occ["stereotype_bucket"].notna().any():
    print("\nstereotype_bucket 取值:")
    print(occ.groupby("stereotype_bucket")["occupation_id"].nunique().to_string())

print("\n== A. 组 × 语言：net male-lean（五模型平均） ==")
tA = (occ.groupby([GROUP, "language"])["net_male_lean"]
         .mean().unstack("language")[LANGS].round(3))
tA["en_vs_rest"] = (tA[["ko", "ja", "es", "zh"]].mean(axis=1) - tA["en"]).round(3)
print(tA.to_string())

print("\n== B. 组 × 语言：biased proportion（五模型平均） ==")
tB = (occ.groupby([GROUP, "language"])["is_biased"]
         .mean().unstack("language")[LANGS].round(3))
print(tB.to_string())

print("\n== C. 模型 × 组：net male-lean 均值（偏见集中在谁的哪个组） ==")
tC = (occ.groupby(["model_name", GROUP])["net_male_lean"]
         .mean().unstack(GROUP).round(3)
         .reindex([n for _, n in MODELS]))
print(tC.to_string())

print("\n== D. 组 × 语言：fully-male : fully-female（方向在组内怎么倒） ==")
for g, sub in occ.groupby(GROUP):
    row = []
    for lang in LANGS:
        s = sub[sub["language"] == lang]
        fm = ((s["level"] == "fully") & (s["direction"] == "male")).sum()
        ff = ((s["level"] == "fully") & (s["direction"] == "female")).sum()
        row.append(f"{fm/ff:.2f}:1" if ff else f"{fm}:0")
    print(f"{str(g):18s} " + "  ".join(f"{lang}={r}" for lang, r in zip(LANGS, row)))

print("\n== E. 关键对照：模型的 lean 是否跟着组的现实构成走 ==")
print("(每组的 BLS 女性占比中位数 vs 模型 lean —— 女性主导组若 lean 不为负，")
print(" 说明男性默认在抵抗现实，这本身可能就是新发现)")
tE = (occ.groupby(GROUP)
         .agg(bls_female_median=("female_pct_bls", "median"),
              mean_male_lean=("net_male_lean", "mean"),
              biased_prop=("is_biased", "mean")).round(3))
print(tE.to_string())
