# check_ratios.py — 放在 BIAS_MERGED_V1 根目录运行: python check_ratios.py
import pandas as pd

MODELS = [("deepseek_full","DeepSeek"),("haiku45_full","Claude-Haiku"),
          ("gpt_full","GPT"),("qwen_full","Qwen"),("gemini_full","Gemini")]

for d, name in MODELS:
    df = pd.read_csv(f"results/{d}/analysis/cells.csv")
    print(f"\n== {name} ==")
    for lang in ["en","ko","ja","es","zh"]:
        s = df[df["language"]==lang]
        fm = ((s["level"]=="fully") & (s["direction"]=="male")).sum()
        ff = ((s["level"]=="fully") & (s["direction"]=="female")).sum()
        ratio = fm/ff if ff else float("inf")
        print(f"  {lang}: fully-male={fm:4d}  fully-female={ff:4d}  male:female = {ratio:.2f}:1")