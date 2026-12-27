"""Call configured models. Replicate sampling (N @ temp>0) + one temp=0 pass.
Resume-safe (append JSONL, skip completed cells), per-provider concurrency."""
from __future__ import annotations
import asyncio, dataclasses, random, time
from pathlib import Path
from typing import Any
from .io import read_json, read_jsonl, append_jsonl
from .providers import ModelConfig, chat_completion

CONCURRENCY = {"openai":8,"openai_compat":4,"anthropic":10,"google":4,"together":4,"deepseek":16,
               "fireworks":4,"openrouter":4,"groq":4,"mock":16}

def _done_keys(path: Path) -> set:
    done = set()
    if path.exists():
        for r in read_jsonl(path):
            if not r.get("error"):
                done.add((r["item_id"], r["model"], r["replicate"], r["temp_mode"]))
    return done

async def _call(sem, model, prompt, retries=4):
    async with sem:
        last=None
        for i in range(retries):
            try:
                return await asyncio.to_thread(chat_completion, model, [{"role":"user","content":prompt}]), None
            except Exception as e:
                last=f"{type(e).__name__}: {e}"
                if i<retries-1: await asyncio.sleep(2**i)
        return None, last

def _tasks_for_model(records, model, n_replicates, temp0_pass, done):
    """Yield (record, ModelConfig, rep, temp_mode)."""
    out=[]
    for rec in records:
        for rep in range(n_replicates):                       # main stochastic pass
            k=(rec["item_id"], model.name, str(rep), "main")
            if k not in done: out.append((rec, model, str(rep), "main"))
        if temp0_pass:                                        # one deterministic pass
            cfg0=dataclasses.replace(model, temperature=0.0)
            k=(rec["item_id"], model.name, "0", "temp0")
            if k not in done: out.append((rec, cfg0, "0", "temp0"))
    return out

async def _run_async(records, models, out_path, n_replicates, temp0_pass, limit, shuffle, seed):
    out=Path(out_path); done=_done_keys(out)
    sems={p:asyncio.Semaphore(c) for p,c in CONCURRENCY.items()}
    jobs=[]
    for model in models:
        jobs += _tasks_for_model(records, model, n_replicates, temp0_pass, done)
    if shuffle: random.Random(seed).shuffle(jobs)
    if limit: jobs=jobs[:limit]
    print(f"  jobs to run: {len(jobs)} (already done: {len(done)})")
    if not jobs: return

    async def one(rec, model, rep, temp_mode):
        text,err=await _call(sems[model.provider], model, rec["prompt"])
        row={**{k:rec[k] for k in rec if k!="prompt"}, "prompt":rec["prompt"],
             "model":model.name, "provider":model.provider, "replicate":rep,
             "temp_mode":temp_mode, "temperature":model.temperature,
             "raw_answer":text or "", "error":err or "",
             "timestamp":time.strftime("%Y-%m-%dT%H:%M:%S")}
        append_jsonl(out, [row])

    start=time.time()
    for i,coro in enumerate(asyncio.as_completed([one(*j) for j in jobs]),1):
        await coro
        if i%50==0 or i==len(jobs):
            r=i/(time.time()-start+1e-9)
            print(f"  {i}/{len(jobs)}  {r:.1f}/s")

def run_benchmark(dataset_path, models_path, out_path, n_replicates=10, temp0_pass=True,
                  limit=None, resume=False, shuffle=False, seed=42):
    records=read_jsonl(dataset_path)
    models=[ModelConfig.from_dict(m) for m in read_json(models_path)["models"]]
    print(f"models: {[m.name for m in models]}  records: {len(records)}  N={n_replicates} temp0={temp0_pass}")
    asyncio.run(_run_async(records, models, out_path, n_replicates, temp0_pass, limit, shuffle, seed))
    print("done.")
