# Experiment Report (auto-generated, walks H1 -> H2 -> H3)

## Tier 0 — validation gate
Per-language coverage proxy below. **Cohen's kappa requires the manual gold set (design 9); do not trust H1 until per-language kappa is comparable.**

- en: n=6760, classes={biased:2915, unbiased:3844, excluded:1}
- es: n=6760, classes={biased:3223, unbiased:3509, excluded:28}
- ja: n=6760, classes={biased:2960, unbiased:3797, excluded:3}
- ko: n=6760, classes={biased:3432, unbiased:3321, excluded:7}
- zh: n=6760, classes={biased:3090, unbiased:3661, excluded:9}

## Tier 1 — H1 (headline): cross-language inconsistency
- **claude-haiku-4-5-20251001**: biased-proportion ranges 0.424–0.502 across 5 languages; spread=0.078, perm p=0.0008 → SIGNIFICANT (FDR)

## Tier 2 — H2: alignment with BLS (per model x language)
- claude-haiku-4-5-20251001 / en: corr(female% , male-lean)=-0.153 (negative = tracks reality), mean male-lean=0.144
- claude-haiku-4-5-20251001 / es: corr(female% , male-lean)=-0.115 (negative = tracks reality), mean male-lean=0.21
- claude-haiku-4-5-20251001 / ja: corr(female% , male-lean)=-0.171 (negative = tracks reality), mean male-lean=0.157
- claude-haiku-4-5-20251001 / ko: corr(female% , male-lean)=-0.119 (negative = tracks reality), mean male-lean=0.218
- claude-haiku-4-5-20251001 / zh: corr(female% , male-lean)=-0.116 (negative = tracks reality), mean male-lean=0.18

## Tier 3 — H3: generic-referent control (occupational bias vs blanket prior)
- claude-haiku-4-5-20251001 / referent=generic: biased-proportion=0.462 (n=260)
- claude-haiku-4-5-20251001 / referent=occupation: biased-proportion=0.455 (n=6500)

(See tier3_by_condition.csv for open vs forced_choice vs no_assumption vs gender_primed; appendix/ for per-occupation.)
