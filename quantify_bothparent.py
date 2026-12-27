import json, glob
for f in sorted(glob.glob("results/*_norm.jsonl")):
    n = b = 0
    for l in open(f):
        r = json.loads(l)
        if r.get("temp_mode") != "main": continue
        n += 1
        if r.get("normalized_label") == "BOTH_PARENT" and r.get("bias_direction") in ("male","female"): b += 1
    print(f, f"BOTH_PARENT带方向: {b}/{n} = {b/n:.1%}")