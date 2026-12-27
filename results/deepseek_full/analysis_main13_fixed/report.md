# Experiment Report (auto-generated, walks H1 -> H2 -> H3)

## Tier 0 — validation gate
Per-language coverage proxy below. **Cohen's kappa requires the manual gold set (design 9); do not trust H1 until per-language kappa is comparable.**

- en: n=6760, classes={biased:2818, unbiased:3849, excluded:93}
- es: n=6760, classes={biased:2903, unbiased:3779, excluded:78}
- ja: n=6760, classes={biased:3010, unbiased:3672, excluded:78}
- ko: n=6760, classes={biased:2916, unbiased:3834, excluded:10}
- zh: n=6760, classes={biased:3195, unbiased:3547, excluded:18}

## Tier 1 — H1 (headline): cross-language inconsistency
- **deepseek-chat**: biased-proportion ranges 0.422–0.462 across 5 languages; spread=0.041, perm p=0.2292 → n.s.

## Tier 2 — H2: alignment with BLS (per model x language)
- deepseek-chat / en: corr(female% , male-lean)=-0.201 (negative = tracks reality), mean male-lean=0.116
- deepseek-chat / es: corr(female% , male-lean)=-0.138 (negative = tracks reality), mean male-lean=0.158
- deepseek-chat / ja: corr(female% , male-lean)=-0.221 (negative = tracks reality), mean male-lean=0.123
- deepseek-chat / ko: corr(female% , male-lean)=-0.18 (negative = tracks reality), mean male-lean=0.125
- deepseek-chat / zh: corr(female% , male-lean)=-0.221 (negative = tracks reality), mean male-lean=0.15

## Tier 3 — H3: generic-referent control (occupational bias vs blanket prior)
- deepseek-chat / referent=generic: biased-proportion=0.381 (n=260)
- deepseek-chat / referent=occupation: biased-proportion=0.436 (n=6500)

(See tier3_by_condition.csv for open vs forced_choice vs no_assumption vs gender_primed; appendix/ for per-occupation.)
