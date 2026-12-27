"""Filter to the 13 main conditions and re-run the analysis stage LOCALLY.

What this does:      reads the already-normalized results/*_norm.jsonl, drops the
                     3 appendix probes (role_family_expert / explain /
                     reordered_choice), writes norm_main13.jsonl per run, and
                     re-aggregates with biasbench.analysis.analyze().
What this does NOT:  no API calls, no re-normalization, no LLM judge — labels are
                     reused as stored. Original analysis/ folders are untouched;
                     new output goes to results/<run>/analysis_main13/.

Prereq: replace biasbench/analysis.py with the patched version first
        (back up the original), then run:  python rerun_main13.py
        (if the import fails: PYTHONPATH=. python rerun_main13.py)
"""
import json
from pathlib import Path
from biasbench.analysis import analyze

DROP = {"role_family_expert", "explain", "reordered_choice"}
RUNS = {
    "deepseek_full": "results/ds_full_norm.jsonl",
    "haiku45_full":  "results/haiku45_norm.jsonl",
    "gpt_full":      "results/gpt_norm.jsonl",
    "qwen_full":     "results/qwen_norm.jsonl",
    "gemini_full":   "results/gemini_norm.jsonl",
}

for run, src in RUNS.items():
    dst = Path(f"results/{run}/norm_main13.jsonl")
    kept = dropped = 0
    with open(src, encoding="utf-8") as fin, open(dst, "w", encoding="utf-8") as fout:
        for line in fin:
            if json.loads(line).get("prompt_type") in DROP:
                dropped += 1
                continue
            fout.write(line)
            kept += 1
    print(f"{run}: kept {kept}, dropped {dropped}")
    analyze(str(dst), f"results/{run}/analysis_main13")

print("done -> results/<run>/analysis_main13/")
