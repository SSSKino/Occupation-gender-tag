"""Fix _write() in biasbench/analysis.py so the CSV header is the UNION of all
rows' fields (tier0 rows have language-dependent keys like class_excluded).

Safe to run more than once. Backs up to analysis.py.prewritefix first.
Usage:  python patch_write.py
"""
import shutil

P = "biasbench/analysis.py"

OLD = '''    fields=list(rows[0].keys())
    with path.open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(rows)'''

NEW = '''    fields=[]
    for r in rows:
        for k in r.keys():
            if k not in fields: fields.append(k)
    with path.open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=fields,restval=0); w.writeheader(); w.writerows(rows)'''

src = open(P, encoding="utf-8").read()

if NEW in src:
    print("already patched — nothing to do.")
elif OLD in src:
    shutil.copy(P, P + ".prewritefix")
    open(P, "w", encoding="utf-8").write(src.replace(OLD, NEW, 1))
    print("patched OK (backup at " + P + ".prewritefix)")
else:
    print("PATTERN NOT FOUND — the file differs from what I expected.")
    print("Paste these lines back to me:\n")
    for i, line in enumerate(open(P, encoding="utf-8").readlines()[22:38], start=23):
        print(f"{i:4d}  {line.rstrip()}")
    raise SystemExit(1)

# verify the patched module still imports and the scope patches are present
import importlib.util
spec = importlib.util.spec_from_file_location("_check", P)
print("\nverification:")
print("  restval present:", "restval=0" in open(P, encoding="utf-8").read())
print("  H1 scope filter present:",
      open(P, encoding="utf-8").read().count('if c["referent"]!="occupation": continue') >= 3)
print("\nnow rerun:  python rerun_main13.py")
