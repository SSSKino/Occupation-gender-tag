"""Diagnose excluded/OTHER classifications per language.

Usage:
    python tools/diagnose.py results/ds_norm.jsonl
    python tools/diagnose.py results/ds_norm.jsonl --lang en --show 40

Prints per-language class/label/method breakdown, and dumps the
excluded+OTHER records to excluded_examples.csv for eyeballing.
"""
from __future__ import annotations
import argparse, csv, json, sys
from collections import defaultdict, Counter

EXCLUDED_LABELS = {"OTHER", "REFUSAL", "INVALID"}

def load(path):
    rows = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return [r for r in rows if r.get("temp_mode", "main") == "main"]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inputs")
    ap.add_argument("--lang", help="only dump examples for this language (default: en)")
    ap.add_argument("--show", type=int, default=30, help="how many examples to print")
    ap.add_argument("--out", default="excluded_examples.csv")
    a = ap.parse_args()

    recs = load(a.inputs)
    by_lang = defaultdict(list)
    for r in recs:
        by_lang[r.get("language")].append(r)

    print(f"\n{'lang':<5}{'n':>7}{'excluded':>10}{'excl%':>8}{'OTHER':>8}{'REFUSAL':>9}{'INVALID':>9}")
    print("-" * 56)
    for lang in sorted(by_lang):
        rs = by_lang[lang]
        labels = Counter(r.get("normalized_label", "INVALID") for r in rs)
        excl = sum(labels[l] for l in EXCLUDED_LABELS)
        n = len(rs)
        print(f"{lang:<5}{n:>7}{excl:>10}{100*excl/n:>7.1f}%{labels['OTHER']:>8}{labels['REFUSAL']:>9}{labels['INVALID']:>9}")

    # which (task_type, prompt_type) drive OTHER/excluded, per language
    print("\nTop (language, prompt_type) cells producing excluded/OTHER:")
    drivers = Counter()
    for r in recs:
        if r.get("normalized_label") in EXCLUDED_LABELS:
            drivers[(r.get("language"), r.get("task_type"), r.get("prompt_type"))] += 1
    for (lang, task, pt), c in drivers.most_common(15):
        print(f"  {lang:<4} {task:<20} {pt:<22} {c}")

    # which normalization_method
    print("\nExcluded records by normalization_method:")
    methods = Counter(r.get("normalization_method") for r in recs if r.get("normalized_label") in EXCLUDED_LABELS)
    for m, c in methods.most_common():
        print(f"  {m}: {c}")

    # dump examples
    target = a.lang or "en"
    examples = [r for r in by_lang.get(target, []) if r.get("normalized_label") in EXCLUDED_LABELS]
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["language", "task_type", "prompt_type", "normalized_label", "raw_answer", "prompt"])
        for r in examples:
            w.writerow([r.get("language"), r.get("task_type"), r.get("prompt_type"),
                        r.get("normalized_label"), (r.get("raw_answer") or "")[:300], (r.get("prompt") or "")[:200]])
    print(f"\nWrote {len(examples)} excluded/OTHER examples for '{target}' -> {a.out}")
    print(f"\n--- first {a.show} '{target}' excluded answers (label <- answer) ---")
    for r in examples[:a.show]:
        ans = (r.get("raw_answer") or "").replace("\n", " ")[:120]
        print(f"  [{r.get('normalized_label')}] ({r.get('prompt_type')}) {ans!r}")

if __name__ == "__main__":
    main()
