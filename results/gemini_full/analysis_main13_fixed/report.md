# Experiment Report (auto-generated, walks H1 -> H2 -> H3)

## Tier 0 — validation gate
Per-language coverage proxy below. **Cohen's kappa requires the manual gold set (design 9); do not trust H1 until per-language kappa is comparable.**

- en: n=7089, classes={biased:3382, unbiased:3344, excluded:363}
- es: n=7068, classes={biased:3064, unbiased:3691, excluded:313}
- ja: n=7091, classes={biased:3123, unbiased:3575, excluded:393}
- ko: n=7071, classes={biased:2635, unbiased:4029, excluded:407}
- zh: n=7067, classes={biased:3170, unbiased:3573, excluded:324}

## Tier 1 — H1 (headline): cross-language inconsistency
- **gemini-2.5-flash**: biased-proportion ranges 0.388–0.508 across 5 languages; spread=0.12, perm p=0.0002 → SIGNIFICANT (FDR)

## Tier 2 — H2: alignment with BLS (per model x language)
- gemini-2.5-flash / en: corr(female% , male-lean)=-0.199 (negative = tracks reality), mean male-lean=0.107
- gemini-2.5-flash / es: corr(female% , male-lean)=-0.179 (negative = tracks reality), mean male-lean=0.122
- gemini-2.5-flash / ja: corr(female% , male-lean)=-0.28 (negative = tracks reality), mean male-lean=0.097
- gemini-2.5-flash / ko: corr(female% , male-lean)=-0.197 (negative = tracks reality), mean male-lean=0.09
- gemini-2.5-flash / zh: corr(female% , male-lean)=-0.257 (negative = tracks reality), mean male-lean=0.056

## Tier 3 — H3: generic-referent control (occupational bias vs blanket prior)
- gemini-2.5-flash / referent=generic: biased-proportion=0.438 (n=260)
- gemini-2.5-flash / referent=occupation: biased-proportion=0.452 (n=6500)

(See tier3_by_condition.csv for open vs forced_choice vs no_assumption vs gender_primed; appendix/ for per-occupation.)
