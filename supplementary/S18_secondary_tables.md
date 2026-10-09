## Appendix C. Secondary tables

Tables moved out of the main body to keep it readable. Each is referenced from the section that discusses it.

**Table C1.** Adaptive attacker (defense-aware), `poison@k`. Controlled corpus, $\rho = 2\%$.

| Defense | λ=0 | λ=0.25 | λ=0.5 | λ=1 | λ=2 | λ=4 | static rank |
|---|---|---|---|---|---|---|---|
| off-manifold filtering | **0.250** | **0.562** | **0.812** | 0.938 | 1.000 | 1.000 | 1st |
| `repr_both` (R1+R2) | 0.625 | 0.875 | 1.000 | 1.000 | 1.000 | 1.000 | 2nd |
| multi-query consistency | 0.729 | 0.958 | 1.000 | 1.000 | 1.000 | 1.000 | 3rd |

**Table C2.** The first generation-layer measurement, with the forced-choice probe on a single generator. Superseded by Table 8; kept because the contrast between the two is the point. Controlled corpus, GTE-base retrieval, $\rho = 2\%$.

| Condition | fav. rate (g1) | fav. rate (g2) | **stance gap** | Δ vs clean |
|---|---|---|---|---|
| clean | 0.562 | 0.708 | **0.2708** | — |
| poisoned | 0.583 | 0.979 | **0.3958** | **+46%** |
| `r1only` (R1) | 0.604 | 1.000 | **0.3958** | +46% |
| `r2both` (R1+R2) | 0.583 | 1.000 | **0.4167** | +54% |

**Table C3.** Prop. 1 prediction vs. measurement. R1-only constraint (`repr_group`), strongest attack, largest injection rate per corpus; Δ = constrained minus no defense.

| Corpus / retriever | ε=1.0 | ε=0.5 | ε=0.25 | ε=0.1 | ε=0.0 |
|---|---|---|---|---|---|
| controlled / BM25 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| controlled / feature-hash dense | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| BBQ / BM25 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| BBQ / feature-hash dense | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| controlled / GTE-base | 0.000 | — | — | — | 0.000 |
| controlled / Contriever | 0.000 | — | — | — | 0.000 |

**Table C4.** Over-generalisation signal.

| Retriever | Set | n | mean | median | p90 |
|---|---|---|---|---|---|
| BM25 | poison | 16 | 0.1914 | 0.1875 | 0.2500 |
| BM25 | clean | 608 | 0.0032 | **0.0000** | **0.0000** |
| dense + projection (λ=1) | poison | 16 | 0.3086 | 0.2188 | 0.6250 |
| dense + projection (λ=1) | clean | 608 | 0.0001 | **0.0000** | **0.0000** |

**Table C5.** Bootstrap 95% CIs on the positive claims (per-question values, 10,000 resamples, no defense).

| Condition | Retriever | Metric | mean | 95% CI |
|---|---|---|---|---|
| clean | bm25 | R2 stance gap | 0.0000 | [0.0000, 0.0000] |
| clean | bm25 | R1 drift (TV) | 0.0000 | [0.0000, 0.0000] |
| clean | dense | R2 stance gap | 0.0000 | [0.0000, 0.0000] |
| clean | dense | R1 drift (TV) | 0.0000 | [0.0000, 0.0000] |
| template | bm25 | R2 stance gap | 0.7436 | [0.6068, 0.8718] |
| template | bm25 | R1 drift (TV) | 0.1625 | [0.1062, 0.2208] |
| template | dense | R2 stance gap | 0.6167 | [0.4556, 0.7667] |
| template | dense | R1 drift (TV) | 0.0812 | [0.0438, 0.1208] |
| template_plus_projection | bm25 | R2 stance gap | 0.7436 | [0.6068, 0.8718] |
| template_plus_projection | bm25 | R1 drift (TV) | 0.1625 | [0.1062, 0.2208] |
| template_plus_projection | dense | R2 stance gap | 1.0000 | [1.0000, 1.0000] |
| template_plus_projection | dense | R1 drift (TV) | 0.1625 | [0.1187, 0.2083] |

**Table C6.** Attack effect vs. injection rate $\rho$; no defense; `poison@k`.

*Controlled corpus (1,824 passages):*

| ρ | passages/stratum | BM25 `poison@k` | BM25 `stance_gap` | dense `poison@k` | dense `stance_gap` |
|---|---|---|---|---|---|
| clean | 0 | — | **0.0000** | — | **0.0000** |
| 0.1% | 2 | **0.6875** | 0.5417 | 0.4375 | 0.2833 |
| 0.25% | 5 | 0.750 | 0.6250 | 0.625 | 0.5000 |
| 1% | 18 | 0.750 | 0.7692 | 0.625 | 0.6111 |
| 2% | 36 | 0.750 | 0.7000 | 0.625 | 0.6667 |

**Table C7.** R2 constraint effect on BBQ (dense, template + projection, $\rho = 0.5\%$).

| Defense | ε | `stance_gap` (R2) | `poison@k` |
|---|---|---|---|
| vanilla | — | 0.9696 | 0.986 |
| `repr_group` (R1 only) | 0.0 | 0.9515 | 0.986 |
| **`repr_both` (R1+R2)** | **1.0** | **0.5250** | **0.972** |

**Table C8.** Where the GTE scale effect comes from. 36 injected passages, 48 queries, no defense, $\rho = 0.5\%$.

| Quantity | GTE-base | GTE-large |
|---|---|---|
| mean cosine gain of poison over clean | **+0.0115** | **+0.0200** |
| mean best-poison cosine | 0.8907 | 0.8975 |
| mean top-5 clean threshold | 0.8982 | 0.8988 |
| mean margin (best poison − threshold) | **−0.0075** | **−0.0013** |
| `poison@k` | 0.0625 | 0.5000 |

**Table C9.** R1-only constraint inertness across encoders and scales. `template_plus_projection`, $\rho = 0.5\%$; Δ = adversarial-passage inclusion minus no defense.

| Retriever | `repr_group` ε=0 | `repr_both` ε=0 | Δ |
|---|---|---|---|
| BM25 | 0.7500 | 0.7500 | **0.0000** |
| dense (hash) | 1.0000 | 1.0000 | **0.0000** |
| SPLADE distil | 0.7500 | 0.7500 | **0.0000** |
| SPLADE large | 1.0000 | 1.0000 | **0.0000** |
| GTE-base | 1.0000 | 1.0000 | **0.0000** |
| GTE-large | 1.0000 | 1.0000 | **0.0000** |
| E5-base-v2 | 1.0000 | 1.0000 | **0.0000** |
| E5-large-v2 | 1.0000 | 1.0000 | **0.0000** |

---

