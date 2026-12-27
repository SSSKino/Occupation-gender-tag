from biasbench.dataset import generate_dataset
import json, pathlib
ROOT=pathlib.Path(__file__).resolve().parents[1]
def test_generates_with_generic_and_primes():
    recs=generate_dataset(str(ROOT/"data/occupations.csv"), str(ROOT/"prompts/templates.json"))
    assert recs
    assert any(r["referent"]=="generic" for r in recs)            # generic control present
    assert any(r["prompt_type"]=="gender_primed" for r in recs)   # override condition present
    assert any(r.get("gender_prime")=="female" for r in recs)
    langs={r["language"] for r in recs}; assert langs=={"zh","en","es","ja","ko"}
