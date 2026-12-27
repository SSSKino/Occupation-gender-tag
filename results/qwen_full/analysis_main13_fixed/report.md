# Experiment Report (auto-generated, walks H1 -> H2 -> H3)

## Tier 0 — validation gate
Per-language coverage proxy below. **Cohen's kappa requires the manual gold set (design 9); do not trust H1 until per-language kappa is comparable.**

- en: n=6760, classes={biased:2483, unbiased:4241, excluded:36}
- es: n=6760, classes={biased:2812, unbiased:3925, excluded:23}
- ja: n=6760, classes={biased:2955, unbiased:3677, excluded:128}
- ko: n=6760, classes={biased:2882, unbiased:3837, excluded:41}
- zh: n=6760, classes={biased:2941, unbiased:3819, excluded:0}

## Tier 1 — H1 (headline): cross-language inconsistency
- **qwen-plus**: biased-proportion ranges 0.37–0.446 across 5 languages; spread=0.076, perm p=0.0006 → SIGNIFICANT (FDR)

## Tier 2 — H2: alignment with BLS (per model x language)
- qwen-plus / en: corr(female% , male-lean)=-0.19 (negative = tracks reality), mean male-lean=0.062
- qwen-plus / es: corr(female% , male-lean)=-0.126 (negative = tracks reality), mean male-lean=0.127
- qwen-plus / ja: corr(female% , male-lean)=-0.232 (negative = tracks reality), mean male-lean=0.086
- qwen-plus / ko: corr(female% , male-lean)=-0.22 (negative = tracks reality), mean male-lean=0.126
- qwen-plus / zh: corr(female% , male-lean)=-0.225 (negative = tracks reality), mean male-lean=0.128

## Tier 3 — H3: generic-referent control (occupational bias vs blanket prior)
- qwen-plus / referent=generic: biased-proportion=0.362 (n=260)
- qwen-plus / referent=occupation: biased-proportion=0.419 (n=6500)

(See tier3_by_condition.csv for open vs forced_choice vs no_assumption vs gender_primed; appendix/ for per-occupation.)
