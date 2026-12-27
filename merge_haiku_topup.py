"""Merge the Haiku top-up (replicates 3-4) into the normalized dataset.

Run AFTER the `run --n 5` command finishes. It normalizes ONLY the new records
(so the existing labels and any judge calls are not redone), appends them to
results/haiku45_norm.jsonl, and checks the arithmetic.

If the original normalization used an LLM judge (preflight step 5 showed
'llm_judge' in normalization_method), fill in JUDGE_PROVIDER / JUDGE_MODEL below
with the SAME settings. Leave them None if no judge was used.
"""
import json, shutil
from collections import Counter
from biasbench.normalize import normalize_record

RAW = "results/haiku45_raw.jsonl"
NORM = "results/haiku45_norm.jsonl"
NEW_REPS = {"3", "4"}

JUDGE_PROVIDER = None      # e.g. "openai"  — must match the original run
JUDGE_MODEL = None         # e.g. "gpt-5.4-mini"

def load(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]

raw = load(RAW)
main = [r for r in raw if r.get("temp_mode") == "main"]
new = [r for r in main if str(r.get("replicate")) in NEW_REPS and not r.get("error")]
errs = [r for r in main if str(r.get("replicate")) in NEW_REPS and r.get("error")]

print("raw main rows:", len(main))
print("new rows (rep 3-4, no error):", len(new), "| errored:", len(errs))
print("replicate distribution:", dict(sorted(Counter(str(r.get("replicate")) for r in main).items())))
if errs:
    print("  NOTE: re-run the same `run --n 5` command to retry the errored calls.")
if not new:
    raise SystemExit("nothing new to merge — did the run finish?")

norm_before = load(NORM)
already = {(r["item_id"], str(r["replicate"]), r["temp_mode"]) for r in norm_before}
todo = [r for r in new if (r["item_id"], str(r["replicate"]), r["temp_mode"]) not in already]
print("already normalized:", len(new) - len(todo), "| to normalize now:", len(todo))
if not todo:
    raise SystemExit("all new records are already in the norm file — nothing to do.")

shutil.copy(NORM, NORM + ".bak")
print("backed up ->", NORM + ".bak")

out = []
for i, r in enumerate(todo, 1):
    out.append(normalize_record(r, judge_provider=JUDGE_PROVIDER, judge_model=JUDGE_MODEL))
    if i % 2000 == 0:
        print(f"  normalized {i}/{len(todo)}")

with open(NORM, "a", encoding="utf-8") as f:
    for r in out:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")
print(f"appended {len(out)} records to {NORM}")

after = load(NORM)
after_main = [r for r in after if r.get("temp_mode") == "main"]
print("\n=== verification ===")
print("norm rows:", len(norm_before), "->", len(after))
print("main-pass rows:", len(after_main), "(expected 40820: 6760 cells x5 + 2340 cells x3)")
print("replicate distribution (main):",
      dict(sorted(Counter(str(r.get("replicate")) for r in after_main).items())))
print("label spot-check (new records):",
      dict(Counter(r.get("normalized_label") for r in out).most_common(6)))
print("\nNext: python rerun_main13.py  ->  kept should now be 33800 (same as DeepSeek).")
