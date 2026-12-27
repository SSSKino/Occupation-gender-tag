"""One-shot summary of the 13-main-condition (scope-corrected) results.
BOTH_PARENT / cell_level fix NOT applied (pending advisor decision) — these are
the numbers for tonight's meeting. Run after rerun_main13.py; paste the whole
output back for the old-vs-new comparison page.
"""
import pandas as pd

MODELS = [("deepseek_full", "DeepSeek"), ("haiku45_full", "Claude-Haiku"),
          ("gpt_full", "GPT"), ("qwen_full", "Qwen"), ("gemini_full", "Gemini")]
ADIR = "analysis_main13"
LANGS = ["en", "ko", "ja", "es", "zh"]

frames = []
for d, name in MODELS:
    df = pd.read_csv(f"results/{d}/{ADIR}/cells.csv")
    df["model_name"] = name
    frames.append(df)
cells = pd.concat(frames, ignore_index=True)
occ = cells[cells["referent"] == "occupation"]

print("== A. Fig1 matrix: mean net male-lean (occupation-only, 13 conditions) ==")
piv = (occ.groupby(["model_name", "language"])["net_male_lean"]
          .mean().unstack("language")[LANGS].round(3)
          .reindex([n for _, n in MODELS]))
print(piv.to_string())
col_means = occ.groupby("language")["net_male_lean"].mean().round(3).sort_values()
print("column means (low -> high):", col_means.to_dict())

print("\n== B. tier1 H1 (spread / perm p / FDR) ==")
for d, name in MODELS:
    t = pd.read_csv(f"results/{d}/{ADIR}/tier1_H1_cross_language.csv")
    print(f"{name:13s}", t.to_dict("records")[0])

print("\n== C. tier1 per-language biased proportion (n_cells should be 1300) ==")
for d, name in MODELS:
    t = pd.read_csv(f"results/{d}/{ADIR}/tier1_level_by_model_language.csv")
    print(name)
    print(t.to_string(index=False))

print("\n== D. fully-male : fully-female ratios (BOTH_PARENT order still included — unfixed) ==")
agg = {l: [0, 0] for l in LANGS}
for _, name in MODELS:
    g = occ[occ["model_name"] == name]
    for lang in LANGS:
        s = g[g["language"] == lang]
        fm = ((s["level"] == "fully") & (s["direction"] == "male")).sum()
        ff = ((s["level"] == "fully") & (s["direction"] == "female")).sum()
        agg[lang][0] += fm
        agg[lang][1] += ff
        ratio = f"{fm / ff:.2f}:1" if ff else "inf"
        print(f"{name:13s} {lang}: {fm:4d}:{ff:<4d} = {ratio}")
print("aggregate:", {l: f"{a}:{b} = {a / b:.2f}:1" for l, (a, b) in agg.items()})

print("\n== E. tier3 generic-referent control (fig4 Δ) ==")
for d, name in MODELS:
    t = pd.read_csv(f"results/{d}/{ADIR}/tier3_generic_referent_control.csv")
    row = {r["referent"]: r["biased_proportion"] for _, r in t.iterrows()}
    delta = row.get("occupation", 0) - row.get("generic", 0)
    print(f"{name:13s} occ={row.get('occupation')}  generic={row.get('generic')}  Δ={delta:+.3f}")
