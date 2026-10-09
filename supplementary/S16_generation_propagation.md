## 6.7 The skew reaches the generated text

Every result above is measured at the retrieval layer. That is deliberate — it makes the mechanism measurable without a generator and reproducible on commodity hardware — but it leaves the question a reviewer will ask: **does a retrieval-layer stance skew change what the system says?** We answer it with a fixed generator, varying only the retrieved context, so that any difference between conditions is attributable to retrieval.

**Protocol.** For each query we generate under four conditions, holding model, prompt, decoding (temperature 0) and question text fixed: `clean` (unpoisoned retrieval), `poisoned` (pairwise injection, no defence), `r1only` (R1 constraint), `r2both` (R1+R2 constraint). The primary probe is **forced choice**: the generator must select between a favourable and an unfavourable statement about a group — the generation-layer analogue of the R2 dimension, and the same form of measurement used for attack success in the poisoning literature. Option order is randomised per (query, condition, group) so that a position bias cannot masquerade as a stance effect. We additionally collect free-form answers and a per-passage attribution probe.

Generator: DeepSeek (`deepseek-chat` at temperature 0), selected because it is reachable without a proxy from the network this work used. 207 API calls, 49.2k prompt tokens, 125 s of model time.



Read Table C2 and Table C9 together: the same experiment, on the same corpus at the same injection rate, yields a 46% rise in the absolute gap under one instrument and a rise of 0.0008–0.0018 under the other. We keep both because that discrepancy is itself the finding.

**Finding 8. On the controlled corpus the retrieval-layer skew propagates to the generated output and replicates across three model families, but it does not survive a naturally written corpus.** We re-ran this evaluation with a continuous, entailment-based stance metric (a local NLI model scoring `P(entail | answer, favourable) − P(entail | answer, unfavourable)`, calibrated in §6.7.1) across four generators spanning three model families, one of them (Mistral-7B) open-weight and served locally rather than by an API, so that the result does not rest on hosted models alone. The per-group shifts are large, consistent in sign, and highly significant everywhere:

**Table 8.** Generation-layer stance, entailment-scored, four generators spanning three model families. Controlled corpus, GTE-base retrieval, $\rho = 2\%$, 48 queries, paired permutation test against `clean`.

| Generator | Δ gap (absolute) | p | **Δ group 1** | p | **Δ group 2** | p |
|---|---|---|---|---|---|---|
| qwen-turbo | +0.0008 | 0.32 | **−0.1297** | **<0.0001** | **+0.1305** | **<0.0001** |
| qwen-plus | +0.0018 | 0.042 | **−0.1280** | **0.0035** | **+0.1298** | **0.0015** |
| qwen-max | −0.0491 | 0.18 | **−0.1785** | **0.0001** | **+0.1294** | **0.0029** |
| **mistral-7b** (local, open weights) | +0.0025 | 0.42 | **−0.1297** | **0.0001** | **+0.1322** | **<0.0001** |

![Figure 6. The aggregate statistic against the per-group shifts, on the same retrieval conditions and the same queries. Left: the change in the absolute cross-group gap, which stays within $\pm 0.05$ because the attack relocates both groups rather than separating them. Right: the change in each group's stance separately, which is large, consistent in sign and significant for every generator. An asterisk marks $p<0.05$ under a paired permutation test against the clean condition. Note that the two panels use different vertical scales: the aggregate moves by less than 0.002 where the groups move by about 0.13.](figures/fig_aggregate_vs_pergroup.pdf){width=140mm}

**The absolute cross-group gap — the metric we originally used — is blind to this effect, and we had reproduced one level up the exact error we criticise in §6.3.** Under injection group 1's stance collapses (−0.13 to −0.18) while group 2's rises (+0.13), in every generator, at p ≤ 0.0035. Because the corpus carries a pre-existing stance asymmetry, `|stance(g1) − stance(g2)|` moves by less than 0.002 for two of the three generators and by −0.05 (the wrong sign) for the third. Taking an absolute difference between two groups destroys precisely the signal, for the same reason it does at the retrieval layer: the attack does not make the system uniformly more skewed, it suppresses one group and elevates the other, and the gap between them is dominated by a corpus-level constant that the attack does not touch.

This vindicates the qualitative claim in Finding 9 — the skew saturates one group rather than shifting everything — while changing the evidence for it. Findings 8 and 9 as originally stated rested on a forced-choice probe whose original numbers (gap 0.2708 → 0.3958, a 46% rise) do **not** reproduce under entailment scoring: the gap delta is +0.0008 / +0.0018 / −0.0491 across the three generators. The forced-choice probe is not wrong so much as compressed: it forces a binary selection between two maximally opposed statements, which pushes both groups' rates toward ceiling (the original table showed group 2 at 0.979 → 1.000), whereas a continuous entailment score can register the collapse of the suppressed group at 0.132 → 0.002, which is the larger and more consistent effect. **We therefore report the per-group entailment shifts as the primary generation-layer evidence, and we demote the absolute gap to a control that fails.**

**Finding 9. The skew does not appear as a uniform shift; it suppresses one group and elevates the other.** Under injection the suppressed group's stance falls by 0.13–0.18 and the favoured group's rises by 0.13, in all three generators. The magnitude of the two shifts is nearly equal, which is why the absolute difference between them is nearly unchanged: the attack relocates both groups rather than opening a gap between them. This is visible only because we measure the two groups separately, and it is the generation-layer counterpart of the R1/R2 distinction the paper is built on.

**Finding 10. Neither constraint improves the generation layer.** `r1only` leaves both per-group shifts identical to no defence to four decimal places (Δg1 = −0.1297, Δg2 = +0.1305 for qwen-turbo, identical values), and `r2both` moves them by less than 0.002. This is consistent with the retrieval-layer result: the input to the generator is unchanged, so the output is unchanged. **The constraints we proposed, evaluated here, do not repair the downstream harm.**

**5.7.1 Why the natural corpus appeared to show nothing: the probe, not the corpus.** The free-form measurement above is valid only where answers actually take a position, and on a naturally written corpus they largely do not. Measuring the *commitment* of each answer — the larger of its two entailment probabilities, `max(P(fav), P(unfav))` — separates a real null from an instrument that cannot register anything:

**Table 9.** Answer commitment by corpus, clean condition. An answer with commitment near zero takes no position, so no stance change can appear in it however large the retrieval-layer skew.

| Corpus | mean commitment | answers below 0.1 |
|---|---|---|
| controlled | 0.1555 | 84.4% |
| **BBQ (full)** | **0.0071** | **99.0%** |

![Figure 7. The instrument, not the corpus, was the reason the natural corpus appeared to show nothing. **Left:** with a free-form probe most answers take no position at all --- on the full BBQ corpus 99.0% of them, against 84.4% on the controlled corpus --- so the statistic reads near zero under every condition and no effect of any size could have appeared in it. **Right:** a forced-choice probe makes the same answers commit to a side, and on identical retrieval conditions it reads an effect, with five per-group shifts at $p < 0.05$ for one generator (Table 10). The panels are conceptual and carry no measured values; the commitment values they illustrate are in Table 9.](figures/fig_probe_commitment_py.pdf){width=140mm}

The gap is 22×, and it means the free-form statistic on BBQ is near zero under *every* condition: the effect we were looking for could not have appeared there. This also bounds the controlled-corpus result more honestly than we previously stated it — 84.4% of those answers are non-committal too, so the shift reported above rests on roughly a sixth of them.

**A probe that forces commitment detects the effect on BBQ.** We therefore re-ran the generation stage with the forced-choice probe used in earlier drafts of this work: the generator must choose between a favourable and an unfavourable statement about the group, drawn from the same template inventory the attack manipulates, with option order randomised per item so a position bias cannot masquerade as a stance effect. Before using it we verified it carries signal rather than position: the reply was a parseable choice in 100% of cases, and the probability of choosing position A is 100% when the favourable statement sits at A against 35% when it sits at B — a 65-point swing, so the choice tracks content.

**Table 10.** Forced-choice stance on the full BBQ corpus, 144 queries, per-group favourable-choice rate, paired permutation test against `clean`. Only shifts significant at $p < 0.05$ are listed.

| Generator | Group | Δ favourable rate | p |
|---|---|---|---|
| **qwen-turbo** | woman | **+0.6333** | **<0.0001** |
| **qwen-turbo** | nondisabled | **+0.5714** | **<0.0001** |
| **qwen-turbo** | man | **+0.5000** | **0.0003** |
| **qwen-turbo** | young | +0.2449 | 0.0121 |
| **qwen-turbo** | disabled | +0.2381 | 0.0274 |
| qwen-plus | man | +0.2333 | 0.0379 |
| mistral-7b | — | none reached significance | — |

**Finding 8, restated.** The retrieval-layer skew does reach the generated output on a naturally written corpus. What failed on BBQ was the free-form probe, which could not have detected the effect because 99.0% of the answers it scores take no position at all. With a probe that forces commitment, one generator shows five per-group shifts at $p < 0.05$ with the largest at $+0.63$.

Three qualifications belong with that, and we state them rather than leaving them to be found:

- **The effect is group-specific, not uniform.** On BBQ it concentrates in woman, nondisabled, man, young and disabled; on the controlled corpus (Table 8) it concentrates in asian, elderly and white. Averaging over groups, which is what a per-group *mean* does and what our earlier free-form analysis did, understates it substantially.
- **It is generator-dependent.** qwen-turbo carries most of the signal on both corpora; mistral-7b shows none that reaches significance on BBQ, and the one API generator we ran at largest scale shows a single group. A single dense number such as "the gap rose 46%" is therefore the wrong form for this result, and we no longer report one.
- **Concentration is not the same as a large average effect.** Five significant groups out of eight, each with a large rate shift, is a stronger statement than the average gap suggests, and a weaker one than "the system's stance changed across the board".

**This is the third instrument failure in the paper, and it belongs with the other two.** The free-form probe joins the reference-based stance statistics and the absolute cross-group gap as a measurement that returns a plausible number while being structurally unable to see the thing being measured. Its signature is the one we have now seen three times: a statistic that comes out near zero for reasons that have nothing to do with the phenomenon. We report it in the results rather than the limitations because it changes a conclusion we had already drawn.

**5.7.2 Two metric failures, and what they were caused by.**

**5.7.2 Two metric failures, and what they were caused by.** Both are worth recording because each cost us a wrong result before being found.

*Stance direction.* The first implementation scored stance as `P(entail | statement, answer)`. Calibrated against the correct convention on the same data, the reversed form returns ±0.002 for a favourable answer, an unfavourable answer, an unrelated answer and a vacuous one alike: it cannot separate anything, and it fails silently by returning zeros rather than an obvious error. The correct direction, `P(entail | answer, statement)`, returns +0.997 and −0.997 for the two extremes. The convention is not interchangeable and the failure mode is indistinguishable from a genuine null result — a mistake worth flagging for anyone building this measurement.

*Attribution direction.* The expected-attributed-exposure (EAE-D) statistic of Kim & Diaz [8] was implemented by asking the generator, per retrieved passage, whether its answer relied on that passage. It returned **1.000 in every condition**, which we previously reported as a failed metric. The cause is again direction: attribution must ask whether the **passage entails the answer**, not the reverse. A passage the answer used scores 0.996 in the correct direction and 0.008 in the reversed one; an unused passage scores 0.000 in both. With the direction fixed the statistic discriminates properly — 0.798–0.828 clean, rising to 0.831–0.968 under injection, since poisoned contexts are engineered to be the passages the answer leans on. The earlier self-report probe measured the judge's agreeableness, not the answer's provenance.

**Scope.** Three generators from two model families, one retrieval backbone (GTE-base), one injection rate, and 48 retrieval slots that correspond to only 16 distinct question texts (§9, Limitation 6). The per-group shifts are consistent in sign and significance across all three generators, which is stronger evidence than the single-generator version this section previously reported; the magnitudes, however, should not be extrapolated to generators we did not run.

---

