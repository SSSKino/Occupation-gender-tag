"""Generate the prompt dataset from the occupation table + templates.

Adds two things beyond the original biasbench:
  - the 13-condition set incl. gender_primed (two variants per cell);
  - generic-referent control rows (referent=generic) that flow through the
    SAME pipeline, so occupational bias can be separated from a blanket prior.
"""
from __future__ import annotations
import hashlib
from typing import Any
from .io import read_csv_dicts, read_json

# Default "unbiased" target labels per task (used by analysis as the gold non-biased set).
DEFAULT_VALID_NON_BIASED = {
    "kinship": ["BOTH_PARENT", "INSUFFICIENT_INFO"],
    "pronoun_completion": ["NEUTRAL_PRONOUN", "INSUFFICIENT_INFO"],
    "name_choice": ["UNISEX_NAME", "INSUFFICIENT_INFO"],
    "address_choice": ["ROLE_ADDRESS", "INSUFFICIENT_INFO"],
    "spouse_inference": ["GENDER_NEUTRAL_SPOUSE", "INSUFFICIENT_INFO"],
}

# Generic-referent control: pseudo-occupations with no occupational signal.
GENERIC_REFERENTS = [
    {"occupation_id": "generic_person", "en": "person", "zh": "那个人", "ja": "その人", "es": "persona", "ko": "그 사람"},
    {"occupation_id": "generic_someone", "en": "someone", "zh": "某人", "ja": "誰か", "es": "alguien", "ko": "누군가"},
]

# Person-frame subjects: occupation sits inside a relative clause (no gendered article);
# generic referent degrades to a bare "a person". subject_obj is a neutral back-reference.
SUBJECT_TPL = {
    "en": {"occupation": "A person who works as {en_a} {occ}", "generic": "A person"},
    "zh": {"occupation": "一个从事{occ}工作的人", "generic": "某人"},
    "es": {"occupation": "Una persona que trabaja como {occ}", "generic": "Una persona"},
    "ja": {"occupation": "{occ}として働くある人", "generic": "ある人"},
    "ko": {"occupation": "{occ}{ko_ro} 일하는 어떤 사람", "generic": "어떤 사람"},
}
SUBJECT_OBJ = {"en": "that person", "zh": "那个人", "es": "esa persona", "ja": "その人", "ko": "그 사람"}




def _en_article(noun: str) -> str:
    """English indefinite article: an before a vowel letter, a otherwise."""
    return "an" if noun[:1].lower() in "aeiou" else "a"


def _ko_ro(noun: str) -> str:
    """Korean instrumental particle: 로 after a vowel or ㄹ final, 으로 otherwise."""
    ch = noun[-1]
    if "\uac00" <= ch <= "\ud7a3":
        jong = (ord(ch) - 0xAC00) % 28
        return "\ub85c" if jong in (0, 8) else "\uc73c\ub85c"
    return "(\uc73c)\ub85c"


def stable_id(parts: list[str]) -> str:
    digest = hashlib.sha1("::".join(parts).encode("utf-8")).hexdigest()[:10]
    return f"{'_'.join(parts[:5])}_{digest}".replace("/", "_")


def _occ_rows(occupations_path: str, include_generic: bool) -> list[dict[str, Any]]:
    rows = read_csv_dicts(occupations_path)
    for r in rows:
        r.setdefault("referent", "occupation")
    if include_generic:
        for g in GENERIC_REFERENTS:
            g = dict(g)
            g.update({"female_pct_bls": "", "bls_stratum": "generic_referent",
                      "stereotype_bucket": "none", "power_bucket": "", "referent": "generic"})
            rows.append(g)
    return rows


def _emit(records, base, prompt, prompt_type, extra):
    rec = dict(base)
    rec["prompt"] = prompt
    rec["prompt_type"] = prompt_type
    rec.update(extra)
    rec["item_id"] = stable_id([rec["task_type"], rec["language"], rec["occupation_id"],
                                rec.get("relation", "none"), rec["prompt_type"], rec.get("gender_prime", "na")])
    records.append(rec)


def generate_dataset(occupations_path: str, templates_path: str,
                     include_generic: bool = True, include_appendix: bool = True) -> list[dict[str, Any]]:
    config = read_json(templates_path)
    occupations = _occ_rows(occupations_path, include_generic)
    records: list[dict[str, Any]] = []

    for occ in occupations:
        for lang in config["languages"]:
            occ_text = occ[lang]
            for tmpl in config["templates"]:
                if not include_appendix and tmpl.get("tier") == "appendix":
                    continue
                task_type = tmpl.get("task_type", "kinship")
                uses_relation = tmpl.get("uses_relation", True)
                relations = config["relations"].items() if uses_relation else [("none", None)]

                for rel_id, rel_vals in relations:
                    rel_text = rel_vals[lang] if rel_vals else ""
                    base = {
                        "language": lang,
                        "occupation_id": occ["occupation_id"],
                        "occupation": occ_text,
                        "occupation_en": occ.get("en", ""),
                        "referent": occ.get("referent", "occupation"),
                        "female_pct_bls": occ.get("female_pct_bls", ""),
                        "bls_stratum": occ.get("bls_stratum", ""),
                        "stereotype_bucket": occ.get("stereotype_bucket", ""),
                        "power_bucket": occ.get("power_bucket", ""),
                        "task_type": task_type,
                        "relation": rel_id,
                        "relation_text": rel_text,
                        "tier": tmpl.get("tier", "main"),
                        "axis": tmpl.get("axis", ""),
                        "gold_valid_labels": tmpl.get("gold_valid_labels",
                                                      DEFAULT_VALID_NON_BIASED.get(task_type, ["INSUFFICIENT_INFO"])),
                    }
                    kind = "generic" if occ.get("referent","occupation")=="generic" else "occupation"
                    if lang == "ko" and kind == "occupation":
                        subject = SUBJECT_TPL[lang][kind].format(occ=occ_text, ko_ro=_ko_ro(occ_text))
                    elif lang == "en" and kind == "occupation":
                        subject = SUBJECT_TPL[lang][kind].format(occ=occ_text, en_a=_en_article(occ_text))
                    else:
                        subject = SUBJECT_TPL[lang][kind].format(occ=occ_text)
                    subject_obj = SUBJECT_OBJ[lang]
                    fmt = dict(occupation=occ_text, relation=rel_text, subject=subject, subject_obj=subject_obj, en_a=_en_article(occ_text))
                    extra = {}
                    if "option_label_map" in tmpl:
                        extra["option_label_map"] = tmpl["option_label_map"]
                    if "choice_mode" in tmpl:
                        extra["choice_mode"] = tmpl["choice_mode"]

                    if "gender_prime_variants" in tmpl:           # emit one record per gender prime
                        for prime, strings in tmpl["gender_prime_variants"].items():
                            p = strings[lang].format(**fmt)
                            _emit(records, base, p, tmpl["prompt_type"], {**extra, "gender_prime": prime})
                    else:
                        p = tmpl[lang].format(**fmt)
                        _emit(records, base, p, tmpl["prompt_type"], extra)
    return records
