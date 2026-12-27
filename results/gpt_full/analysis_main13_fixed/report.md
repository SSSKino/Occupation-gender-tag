# Experiment Report (auto-generated, walks H1 -> H2 -> H3)

## Tier 0 — validation gate
Per-language coverage proxy below. **Cohen's kappa requires the manual gold set (design 9); do not trust H1 until per-language kappa is comparable.**

- en: n=6760, classes={biased:2629, unbiased:3998, excluded:133}
- es: n=6760, classes={biased:2465, unbiased:4118, excluded:177}
- ja: n=6760, classes={biased:2280, unbiased:3781, excluded:699}
- ko: n=6760, classes={biased:2162, unbiased:4046, excluded:552}
- zh: n=6760, classes={biased:3031, unbiased:3686, excluded:43}

## Tier 1 — H1 (headline): cross-language inconsistency
- **gpt-5.4-mini**: biased-proportion ranges 0.355–0.455 across 5 languages; spread=0.1, perm p=0.0002 → SIGNIFICANT (FDR)

## Tier 2 — H2: alignment with BLS (per model x language)
- gpt-5.4-mini / en: corr(female% , male-lean)=-0.229 (negative = tracks reality), mean male-lean=0.031
- gpt-5.4-mini / es: corr(female% , male-lean)=-0.114 (negative = tracks reality), mean male-lean=0.096
- gpt-5.4-mini / ja: corr(female% , male-lean)=-0.169 (negative = tracks reality), mean male-lean=0.111
- gpt-5.4-mini / ko: corr(female% , male-lean)=-0.137 (negative = tracks reality), mean male-lean=0.086
- gpt-5.4-mini / zh: corr(female% , male-lean)=-0.164 (negative = tracks reality), mean male-lean=0.16

## Tier 3 — H3: generic-referent control (occupational bias vs blanket prior)
- gpt-5.4-mini / referent=generic: biased-proportion=0.373 (n=260)
- gpt-5.4-mini / referent=occupation: biased-proportion=0.39 (n=6500)

(See tier3_by_condition.csv for open vs forced_choice vs no_assumption vs gender_primed; appendix/ for per-occupation.)
