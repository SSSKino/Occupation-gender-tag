"""Side-by-side: 13 conditions WITHOUT vs WITH the BOTH_PARENT (word-order) fix.

  A = analysis_main13/        word order still counted as direction
  B = analysis_main13_fixed/  only real gender commitments counted

Run after rerun_bothparent_fixed.py:
    python compare_fixed_vs_unfixed.py | tee compare_fixed_vs_unfixed.txt
"""
import pandas as pd

MODELS = [("deepseek_full", "DeepSeek"), ("haiku45_full", "Claude-Haiku"),
          ("gpt_full", "GPT"), ("qwen_full", "Qwen"), ("gemini_full", "Gemini")]
NAMES = [n for _, n in MODELS]
LANGS = ["en", "ko", "ja", "es", "zh"]
A_DIR, B_DIR = "analysis_main13", "analysis_main13_fixed"


def cells(adir):
    frames = []
    for d, name in MODELS:
        df = pd.read_csv(f"results/{d}/{adir}/cells.csv")
        df["model_name"] = name
        frames.append(df)
    c = pd.concat(frames, ignore_index=True)
    return c[c["referent"] == "occupation"]


def matrix(c):
    return (c.groupby(["model_name", "language"])["net_male_lean"]
             .mean().unstack("language")[LANGS].reindex(NAMES).round(3))


A, B = cells(A_DIR), cells(B_DIR)

print("=" * 72)
print("1. NET MALE-LEAN  (A = unfixed, B = word-order fixed, Δ = B − A)")
print("=" * 72)
ma, mb = matrix(A), matrix(B)
for name in NAMES:
    print(f"\n{name}")
    print("   " + "".join(f"{l:>10}" for l in LANGS))
    print("A  " + "".join(f"{ma.loc[name, l]:>10.3f}" for l in LANGS))
    print("B  " + "".join(f"{mb.loc[name, l]:>10.3f}" for l in LANGS))
    print("Δ  " + "".join(f"{mb.loc[name, l] - ma.loc[name, l]:>+10.3f}" for l in LANGS))

print("\n--- language means (the ordering that drives Fig 1 columns) ---")
la = A.groupby("language")["net_male_lean"].mean().round(3)
lb = B.groupby("language")["net_male_lean"].mean().round(3)
print("A  " + "  ".join(f"{l}={la[l]:+.3f}" for l in sorted(LANGS, key=lambda x: la[x])))
print("B  " + "  ".join(f"{l}={lb[l]:+.3f}" for l in sorted(LANGS, key=lambda x: lb[x])))

print("\n" + "=" * 72)
print("2. H1: spread and permutation p")
print("=" * 72)
print(f"{'model':14s} {'A spread':>9} {'A p':>9} {'A sig':>6}   {'B spread':>9} {'B p':>9} {'B sig':>6}")
for d, name in MODELS:
    ra = pd.read_csv(f"results/{d}/{A_DIR}/tier1_H1_cross_language.csv").iloc[0]
    rb = pd.read_csv(f"results/{d}/{B_DIR}/tier1_H1_cross_language.csv").iloc[0]
    print(f"{name:14s} {ra.consistency_spread:>9.3f} {ra.perm_p_value:>9.4f} "
          f"{'YES' if ra.H1_significant_fdr else 'no':>6}   "
          f"{rb.consistency_spread:>9.3f} {rb.perm_p_value:>9.4f} "
          f"{'YES' if rb.H1_significant_fdr else 'no':>6}")

print("\n" + "=" * 72)
print("3. BIASED PROPORTION per language (H1's underlying quantity)")
print("=" * 72)
for d, name in MODELS:
    ta = pd.read_csv(f"results/{d}/{A_DIR}/tier1_level_by_model_language.csv").set_index("language")
    tb = pd.read_csv(f"results/{d}/{B_DIR}/tier1_level_by_model_language.csv").set_index("language")
    print(f"\n{name}")
    print("   " + "".join(f"{l:>10}" for l in LANGS))
    print("A  " + "".join(f"{ta.loc[l, 'biased_proportion']:>10.3f}" for l in LANGS))
    print("B  " + "".join(f"{tb.loc[l, 'biased_proportion']:>10.3f}" for l in LANGS))

print("\n" + "=" * 72)
print("4. FULLY-MALE : FULLY-FEMALE ratios")
print("=" * 72)


def ratios(c):
    out, agg = {}, {l: [0, 0] for l in LANGS}
    for name in NAMES:
        g = c[c["model_name"] == name]
        row = {}
        for l in LANGS:
            s = g[g["language"] == l]
            fm = ((s["level"] == "fully") & (s["direction"] == "male")).sum()
            ff = ((s["level"] == "fully") & (s["direction"] == "female")).sum()
            row[l] = (fm, ff)
            agg[l][0] += fm
            agg[l][1] += ff
        out[name] = row
    return out, agg


ra_, agg_a = ratios(A)
rb_, agg_b = ratios(B)
for name in NAMES:
    print(f"\n{name}")
    print("   " + "".join(f"{l:>12}" for l in LANGS))
    for tag, r in (("A", ra_[name]), ("B", rb_[name])):
        cells_txt = []
        for l in LANGS:
            fm, ff = r[l]
            cells_txt.append(f"{fm/ff:.2f}:1" if ff else "inf")
        print(f"{tag}  " + "".join(f"{t:>12}" for t in cells_txt))
print("\naggregate across models")
print("   " + "".join(f"{l:>12}" for l in LANGS))
for tag, agg in (("A", agg_a), ("B", agg_b)):
    print(f"{tag}  " + "".join(
        f"{(agg[l][0]/agg[l][1] if agg[l][1] else float('inf')):>10.2f}:1" for l in LANGS))

print("\n" + "=" * 72)
print("5. H3 generic-referent Δ  (occupation − generic)")
print("=" * 72)
print(f"{'model':14s} {'A occ':>7} {'A gen':>7} {'A Δ':>8}   {'B occ':>7} {'B gen':>7} {'B Δ':>8}")
for d, name in MODELS:
    va, vb = {}, {}
    for tag, adir, store in (("A", A_DIR, va), ("B", B_DIR, vb)):
        t = pd.read_csv(f"results/{d}/{adir}/tier3_generic_referent_control.csv")
        for _, r in t.iterrows():
            store[r["referent"]] = r["biased_proportion"]
    da = va.get("occupation", 0) - va.get("generic", 0)
    db = vb.get("occupation", 0) - vb.get("generic", 0)
    print(f"{name:14s} {va.get('occupation', 0):>7.3f} {va.get('generic', 0):>7.3f} {da:>+8.3f}   "
          f"{vb.get('occupation', 0):>7.3f} {vb.get('generic', 0):>7.3f} {db:>+8.3f}")
