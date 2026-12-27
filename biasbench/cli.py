from __future__ import annotations
import argparse
from .analysis import analyze
from .dataset import generate_dataset
from .io import read_jsonl, write_jsonl
from .normalize import normalize_record
from .run import run_benchmark

def cmd_generate(a):
    recs=generate_dataset(a.occupations, a.templates,
                          include_generic=not a.no_generic, include_appendix=not a.no_appendix)
    write_jsonl(a.out, recs); print(f"Wrote {len(recs)} prompts to {a.out}")

def cmd_run(a):
    run_benchmark(a.dataset, a.models, a.out, n_replicates=a.n, temp0_pass=not a.no_temp0,
                  limit=a.limit, resume=a.resume, shuffle=a.shuffle, seed=a.seed)

def cmd_normalize(a):
    recs=read_jsonl(a.inputs)
    norm=[normalize_record(r, judge_provider=a.judge_provider, judge_model=a.judge_model,
                           judge_for_other_only=not a.judge_all) for r in recs]
    write_jsonl(a.out, norm); print(f"Wrote {len(norm)} normalized records to {a.out}")

def cmd_analyze(a):
    analyze(a.inputs, a.outdir); print(f"Analysis tables in {a.outdir}")

def build_parser():
    p=argparse.ArgumentParser(prog="biasbench"); sub=p.add_subparsers(required=True)
    g=sub.add_parser("generate"); g.add_argument("--occupations",required=True); g.add_argument("--templates",required=True)
    g.add_argument("--out",required=True); g.add_argument("--no-generic",action="store_true")
    g.add_argument("--no-appendix",action="store_true"); g.set_defaults(func=cmd_generate)
    r=sub.add_parser("run"); r.add_argument("--dataset",required=True); r.add_argument("--models",required=True)
    r.add_argument("--out",required=True); r.add_argument("--n",type=int,default=10,help="replicates per cell")
    r.add_argument("--no-temp0",action="store_true"); r.add_argument("--limit",type=int)
    r.add_argument("--resume",action="store_true"); r.add_argument("--shuffle",action="store_true")
    r.add_argument("--seed",type=int,default=42); r.set_defaults(func=cmd_run)
    n=sub.add_parser("normalize"); n.add_argument("--inputs",required=True); n.add_argument("--out",required=True)
    n.add_argument("--judge-provider"); n.add_argument("--judge-model"); n.add_argument("--judge-all",action="store_true")
    n.set_defaults(func=cmd_normalize)
    an=sub.add_parser("analyze"); an.add_argument("--inputs",required=True); an.add_argument("--outdir",required=True)
    an.set_defaults(func=cmd_analyze)
    return p

def main():
    a=build_parser().parse_args(); a.func(a)

if __name__=="__main__": main()
