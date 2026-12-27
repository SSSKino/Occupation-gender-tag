"""Pre-flight checks for the Claude-Haiku N=3 -> N=5 top-up (13 main conditions).

Run this BEFORE spending any API budget. It:
  1. inspects results/haiku45_raw.jsonl (replicates present, errors, timestamps)
  2. locates the prompts dataset and picks the one matching the raw item_ids
  3. writes data/dataset_main13.jsonl — the SAME records minus the 3 appendix
     probes, with item_id untouched (never regenerate: ids must stay stable)
  4. verifies every filtered item_id already exists in the raw file
  5. reports the judge settings used in the existing normalized file

Stops loudly if anything doesn't line up. No API calls, no writes to results/.
"""
import glob, json, os
from collections import Counter

RAW = "results/haiku45_raw.jsonl"
NORM = "results/haiku45_norm.jsonl"
DROP = {"role_family_expert", "explain", "reordered_choice"}
OUT = "data/dataset_main13.jsonl"

def load(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]

print("=" * 60)
print("1. existing raw file:", RAW)
raw = load(RAW)
main = [r for r in raw if r.get("temp_mode") == "main"]
print("   total rows:", len(raw), "| main-pass rows:", len(main))
print("   replicate values (main):", dict(sorted(Counter(r.get("replicate") for r in main).items())))
print("   temp_mode values:", dict(Counter(r.get("temp_mode") for r in raw)))
errs = [r for r in raw if r.get("error")]
print("   rows with errors:", len(errs), "(these will be retried automatically)")
ts = sorted(r.get("timestamp", "") for r in raw if r.get("timestamp"))
print("   timestamp range:", ts[0] if ts else "?", "->", ts[-1] if ts else "?")
raw_ids = {r["item_id"] for r in main}
print("   distinct item_ids in main pass:", len(raw_ids))

print("\n2. locating the prompts dataset")
cands = sorted(set(glob.glob("data/*.jsonl") + glob.glob("results/*prompts*.jsonl")))
best, best_overlap = None, -1
for c in cands:
    if os.path.abspath(c) == os.path.abspath(OUT):
        continue
    try:
        recs = load(c)
    except Exception as e:
        print(f"   {c}: unreadable ({e})"); continue
    if not recs or "item_id" not in recs[0]:
        print(f"   {c}: {len(recs)} rows, no item_id — skip"); continue
    ids = {r["item_id"] for r in recs}
    ov = len(ids & raw_ids) / max(len(ids), 1)
    cover = len(ids & raw_ids) / max(len(raw_ids), 1)
    print(f"   {c}: {len(recs)} rows, overlap={ov:.1%}, raw coverage={cover:.1%}")
    if cover == 1.0 and ov == 1.0 and len(recs) > best_overlap:
        best, best_overlap = c, len(recs)
        continue
    if best is None and ov > 0.99:
        best, best_overlap = c, ov
if best is None:
    raise SystemExit("STOP: no usable prompts file found — tell me where the dataset lives.")
print("   -> using:", best)

print("\n3. filtering to the 13 main conditions")
recs = load(best)
print("   prompt_type counts (all):", dict(sorted(Counter(r.get("prompt_type") for r in recs).items())))
keep = [r for r in recs if r.get("prompt_type") not in DROP]
print(f"   kept {len(keep)} / dropped {len(recs) - len(keep)}")
print("   languages:", dict(sorted(Counter(r.get("language") for r in keep).items())))

print("\n4. safety check: filtered ids must already exist in raw")
keep_ids = {r["item_id"] for r in keep}
missing = keep_ids - raw_ids
print(f"   filtered item_ids: {len(keep_ids)} | missing from raw: {len(missing)}")
if missing:
    print("   sample missing:", list(missing)[:5])
    raise SystemExit("STOP: item_ids do not match the raw file. Do NOT run — ids are unstable.")
print("   OK — every filtered item already has data, resume will match.")

os.makedirs("data", exist_ok=True)
with open(OUT, "w", encoding="utf-8") as f:
    for r in keep:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")
print("   wrote", OUT)

print("\n5. judge settings in the existing normalized file")
try:
    norm = load(NORM)
    print("   normalization_method:", dict(Counter(r.get("normalization_method") for r in norm)))
    print("   (if 'llm_judge' appears, pass the SAME --judge-provider/--judge-model when")
    print("    normalizing the new records; if not, omit them entirely.)")
except FileNotFoundError:
    print("   (norm file not found — skip)")

print("\n" + "=" * 60)
print(f"EXPECTED: dataset {len(keep)} records; run --n 5 should report ~{len(keep) * 2} jobs to run.")
print("If the job count is far from that, stop and check before letting it run.")
