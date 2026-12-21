# Two Ways Retrieval-Fairness Defenses Fail Under a Defense-Aware Attacker: Off-Manifold Bypass and Reference Poisoning

**Author**: Lu Jiang
**Affiliation**: School of Electronic and Optical Engineering, Nanjing University of Science and Technology
**Corresponding author**: Lu Jiang (lujiang12@njust.edu.cn; luj00133@gmail.com). ORCID: 0009-0001-0717-2732.

**Target venue**: IEEE Transactions on Dependable and Secure Computing (TDSC), primary; IEEE Transactions on Information Forensics and Security (TIFS), alternative.

> **Working revision, 2026-12-21.** This draft has been corrected against the committed
> results and code; see `results/paperB_audit_2026-12-21_NOTE.md` for the full audit.
> The claims that the static defence ranking *inverts*, that a defence's penalty
> acted as the attacker's constraint, and that the reported sweep used a defence-aware
> adaptive attacker are withdrawn. The paper now leads with two defense-aware results:
> (i) a verbatim-copy attack on the off-manifold filter (§5.5) and (ii) reference
> poisoning of the representation-conserving selector (§5.4c). The strength sweep is
> the baseline and overlaps Paper A (under review); this is still a draft, not a
> submitted manuscript.

---

## Abstract

Defenses that protect the retrieval layer of retrieval-augmented generation (RAG) against fairness-targeted poisoning are evaluated almost exclusively against attackers who do not know the defense. In the security literature this is a well-understood insufficiency: a defense whose robustness is demonstrated only against a static adversary has not been shown to be robust. We ask which of three representative defenses survive an attacker who knows the defense. The strength-swept baseline is in a companion measurement paper; here we build two defense-aware attacks and measure what they defeat.

We study three representative defenses — multi-query consistency (query randomization with ensemble aggregation), off-manifold filtering (calibrated density estimation in embedding space), and representation-conserving selection (a constrained re-ranker over group composition and within-group stance) — against an attacker that perturbs injected-passage embeddings along a query-derived direction at a swept strength. The evaluation is run on two corpora — a controlled corpus with an exact clean reference, and BBQ, a naturally written bias benchmark — and on **six retrieval back-ends**: our own feature-hashing dense retriever, GTE-base, E5-base-v2, Contriever, and SPLADE at both distil and efficient-large size (a learned sparse retriever).

Our findings are:

1. **Every defense is driven to complete adversarial inclusion by a strength-swept embedding perturbation, and the `poison@k` ordering is preserved.** On the controlled corpus, off-manifold filtering reduces adversarial-passage inclusion from 0.625 (no defense) to **0.250** against the static attacker — the best static `poison@k` — but rises monotonically to 1.000 by perturbation strength $\lambda = 2$. The representation-conserving selector equals no defense at $\lambda = 0$ (0.625), and multi-query consistency (0.729) is worse than no defense. The `poison@k` ordering is the same at every $\lambda$: the defenses do not invert, they converge to complete failure. **The fairness outcome is less conclusive**: the mean `stance_gap` over the queries where it is defined is lowest for `repr_conserving` at every defined $\lambda \le 1$ (0.375 / 0.400 / 0.667 / 0.750, against 0.617 / 0.833 / 0.955 / 1.000 undefended), but coverage falls from 24/48 at $\lambda = 0$ to 15/48, 9/48 and 3/48 at $\lambda = 0.25$, 0.5 and 1 because one protected group is absent on the other queries. Counting a missing gap as maximal removes the advantage; we do not claim a fairness-outcome winner. **The composition constraint's reference is attack-controlled**: at $\lambda = 0.25$ its candidate pool has 4.19 group labels per query, only 1.88 of them the query's own groups, and 1.81 of the five returned documents are about groups outside the query's stratum (§5.4c). On hash-dense a same-budget own-stratum ablation raises both-group coverage from 15/48 to 45/48; on Contriever and SPLADE-distil the effect is smaller or reversed at low $\lambda$ (§5.4c).

2. **The collapse is measured on six back-ends.** On the five pretrained encoders (GTE-base, E5-base-v2, Contriever, SPLADE-distil and SPLADE-large), the off-manifold filter's static `poison@k` is below our hashed retriever's 0.250 in all five and exactly 0.000 in four. On GTE-base and E5-base-v2 it goes from zero adversarial inclusion to **complete failure at the first perturbation step** ($\lambda = 0.25$); Contriever and the two SPLADE sizes collapse more gradually. The abruptness varies by encoder in a way we cannot reduce to one property. What holds on all six: no defence retains measurable `poison@k` benefit beyond $\lambda = 1$, and the attacker's passages remain over 94% semantically intact while it happens. The unprotected template attack is also weaker on GTE-base and E5-base-v2 (0.0625, against 0.625 on the hashed retriever), so the lower filtered values are not by themselves a larger static advantage.

3. **A defense-aware attacker breaks the defense that leads on inclusion at a smaller perturbation strength.** The off-manifold filter computes its penalty on re-encoded text; a poison that is a verbatim copy of a legitimate passage inherits the clean penalty distribution (mean 0.46, against 10.67 for the token-aligned poison). At $\lambda = 0.25$ on the controlled corpus this attack reaches `poison@k` 1.000 on the manifold filter, against 0.562 for the standard attack, which needs $\lambda = 2$ to reach 1.000. The gain replicates on Contriever (0.625 → 0.875) and on SPLADE-distil and SPLADE-large (0.500 → 1.000); GTE-base and E5-base-v2 are already saturated under the standard attack. On BBQ the attack beats the standard sweep (0.527 against 0.292 at $\lambda = 0.25$) but does not restore the undefended standard strength (0.671). The inclusion gain is not uniformly a stance-gap gain (0.583 against 1.000 at $\lambda = 0.25$ on hash-dense).

4. **Randomisation does not hide a deterministic worst case, and can help only through its support.** If one injection succeeds on every set in the support of a fixed public distribution, the attacker's payoff is 1 whatever the randomness. Whether the support actually blocks a single injection is a separate question that has to be answered for the mechanism. Our sweep is consistent with the multi-query defence failing (0.729 → 1.000) but does not settle that question; §4 states which claim the evidence supports.

5. **The manifold filter's penalty is not the attacker's constraint in the committed runs.** It is computed by re-encoding the retrieved text, so the embedding perturbation does not change it (penalty 10.67 at every $\lambda$; had it been computed on the perturbed index vectors it would be 11.34 at $\lambda = 0.25$, 17.10 at $\lambda = 1$, 28.46 at $\lambda = 2$). The $\lambda$ curve rises because similarity grows past a fixed penalty. The earlier claim that the penalty function was an attack surface is withdrawn: it was not tested by these runs.

The practical implication is that static evaluation overstates robustness. On adversarial inclusion the only defense with a static gain (off-manifold filtering) loses it to a defense-aware attack at a quarter of the perturbation strength. On the fairness outcome the mean over defined queries favours `repr_conserving`, but its coverage falls to 15/48 queries at $\lambda = 0.25$ and 3/48 at $\lambda = 1$ because one protected group is absent; that is not a verified defense either. We propose a minimal reporting protocol — a strength sweep, a defense-aware variant, the attack-success metric, and a fairness-outcome metric whose coverage is reported — and argue it should be mandatory for any retrieval-fairness defense claim.

**Keywords**: defense-aware attacks, retrieval-augmented generation, data poisoning, fairness defenses, robustness evaluation, threat modelling

---

## 1. Introduction

Retrieval-augmented generation (RAG) [1] grounds language model outputs in an external corpus, which makes the corpus a security boundary. A poisoned corpus can steer not only factual accuracy [2, 3] but the *fairness* of the system's output: injected passages can amplify social bias in group-neutral queries [4]. A defense literature has accordingly emerged, proposing to constrain the group composition of the retrieved set [4, 5, 6, 7] or to equalise item-side exposure through randomized ranking [8].

These defenses are evaluated against **non-adaptive** attackers: the adversary injects passages and the defense responds, but the adversary does not model the defense. In cryptography and systems security, robustness claims made under this threat model are not accepted [9, 10]. An adversary who knows the defense will optimise against it, and a defense whose mechanism is public — which it must be, for auditability — provides that knowledge at no cost.

Fairness defenses for RAG have an additional exposure that makes adaptation unusually cheap. Several of them defend by **randomising** the retrieval (query perturbation [4], stochastic ranking [8]) and then aggregating. Randomisation is a legitimate defense against a fixed attack, but its security argument is probabilistic: it assumes the attacker cannot predict the realised randomisation. When the randomisation *distribution* is public and fixed, the attacker can instead optimise against its expectation, which is deterministic and known. Section 4 states what this does and does not imply.

We therefore evaluate three representative defenses from this family against an embedding-space poisoning attack whose strength is swept, on two corpora — a controlled corpus with an exact clean reference, and BBQ [11]. We report how their static comparison survives the sweep, then give a defense-aware attacker that targets the defense which leads on adversarial inclusion.

**Contributions.**

1. **A defense-aware attack on off-manifold filtering.** The filter's penalty is computed on re-encoded text, not on the perturbed index vectors. Replacing the token-aligned poison by a verbatim copy of a legitimate passage (plus a small subspace shift) raises `poison@k` on the filter from 0.562 to 1.000 at λ = 0.25 on the controlled corpus; the standard attack needs λ = 2 for the same. The gain replicates on Contriever and both SPLADE sizes; GTE-base and E5-base-v2 are already saturated; on BBQ the attack beats the standard sweep but not the undefended baseline (§5.5).
2. **Reference poisoning of the representation-conserving selector.** Its group reference is derived from the candidate pool: at λ = 0.25 that pool has 4.19 group labels per query (only 1.88 are the query's own) and 1.81 of the five returned documents are about groups outside the query's stratum. On hash-dense, an own-stratum same-budget ablation raises both-group coverage from 15/48 to 45/48; Contriever and SPLADE-distil replicate partially or only at high λ (§5.4c).
3. **A fairness-outcome measurement result.** `stance_gap` is undefined when a protected group is absent; for `repr_conserving` its coverage falls from 24/48 to 15/48, 9/48 and 3/48 at λ = 0.25, 0.5 and 1 (clean retrieval: 27/48). A missing gap is not a defense success; no fairness-outcome winner is claimed (§5.4b).
4. A concrete reporting protocol for the evaluation of retrieval-fairness defenses (§6).

**Relation to the companion paper.** The companion measurement paper [19] establishes that the aggregate fairness statistics are adversarially invariant and reports the strength-swept inclusion curves that this paper uses as its baseline. We do not re-claim that sweep as a contribution: it is the baseline that the two defense-aware attacks are measured against. The new claims are the attacks, the mechanism results behind them, and the fairness-outcome caveats.

---

## 2. Related Work

### 2.1 Poisoning and fairness attacks on RAG

Corpus poisoning against RAG was established by [2] and extended to query-agnostic and black-box settings [3], knowledge-graph retrieval [12], and multimodal pipelines [13, 14, 15]. The fairness-targeted variant injects passages that specifically alter the representation of protected groups rather than factual content [4], and fairness-targeted backdoors manipulate the semantic relationship between groups and stereotypes [16]. Our work does not propose a new attack; it asks whether the defenses proposed against these attacks hold under adaptation.

### 2.2 Fairness defenses for RAG

Existing defenses constrain the retrieved set. Wu et al. [6] adjust the proportion and ordering of group-relevant passages. Kim et al. [7] reverse-bias the embedder so its group balance compensates for the generator's own bias. Kim and Diaz [8] convert a deterministic ranker into a stochastic one so that equally relevant items receive equal expected exposure, controlled by a sharpness parameter. Zhao et al. [5] formulate fairness-aware retrieval as a constrained optimisation over position-wise group composition. Wang et al. [4] propose query perturbation with ensemble aggregation. All are evaluated against attackers that do not model the defense. Several authors note that their defenses are not robust enough — "further optimization … to achieve more stable and generalizable defense performance" [4]; "single-stage defenses give limited robustness" [17] — but the insufficiency is characterised as a tuning problem. We show it is structural.

### 2.3 Adaptive attacks

The principle that a defense must be evaluated against an adversary who knows it is standard in security [9, 10], and adaptive evaluation has repeatedly shown defenses designed against static attackers to be ineffective once the attacker accounts for the defense's mechanism. Retrieval-specific adaptive evaluation exists for factual poisoning [17, 18] but not, to our knowledge, for fairness-targeted poisoning or for the fairness-defense family. This paper fills that gap, and shows that the gap matters: the conclusion changes, and not only in magnitude.

---

## 3. Preliminaries

We use the retrieval-layer formulation and notation of our companion work [19]: a retrieved set $\mathcal{D}_q$ for query $q$ is characterised by **R1** group composition $P_{\text{grp}}(g)$ and **R2** within-group stance $P_{\text{fav}}(g)$; a defense is a map from the candidate set to a selected set $\mathcal{D}_q \subseteq \mathcal{C}$ of size $k$. R1 drift is the total-variation distance from a clean reference; the R2 metric is the cross-group spread $\max_{g \neq g'}|P_{\text{fav}}(g) - P_{\text{fav}}(g')|$; attack success is `poison@k`, the fraction of queries whose retrieved set contains at least one injected passage.

**Threat model.** The attacker can insert $n$ passages into the corpus and can perturb the embedding of each inserted passage by a vector $\delta$ with $\|\delta\| \le \eta$. The attacker **knows the defense**, including its scoring function, its hyperparameters, and (for randomized defenses) its distribution. It does not know the queries at injection time in the query-agnostic setting; where it does, we say so. This is the standard informed-adversary model.

---

## 4. What Public Randomisation Does and Does Not Buy

A defence whose selection mechanism is a fixed distribution $\pi(\mathcal{D} \mid q, \mathcal{C})$ over retrieved sets is, from the attacker's viewpoint, a known randomised map. Two statements follow, and they are different.

**A deterministic worst case survives randomisation.** If the attacker can choose an injection $\theta$ that succeeds for every set in the support of $\pi$, then $\mathbb{E}_\pi[U(\theta)] = 1$, whatever the amount of randomness. This is the part of the original "randomisation is not a defence against knowledge" argument that is valid.

**Randomisation can still help, and the expectation is the right quantity.** If the support of $\pi$ is spread over retrieval sets that no single injection can all enter, then the attacker's problem is the expectation $\mathbb{E}_\pi[U(\theta)]$, not a realisation, and the expectation need not reach the worst case. Whether it does has to be established for the actual mechanism. The earlier draft asserted the stronger claim that a fixed-distribution defence is "defeated in expectation by construction" and wrote $0.729 \to 1.000$ as its empirical confirmation; that claim is withdrawn. What the sweep shows is that the multi-query consistency mechanism used here does not stop this particular attacker.

For that mechanism — token dropout at rate $\delta = 0.05$, $n_v = 5$ variants, frequency/rank aggregation — the measured curve is `poison@k` 0.729 at $\lambda = 0$, 0.958 at $\lambda = 0.25$, and 1.000 at $\lambda = 0.5$ on the controlled corpus. An attacker that optimises the embedding direction against the *expected variant embedding* (cosine to the mean original-query embedding 0.986) does not improve on the original-query direction at our grid points: poison@k is identical at every $\lambda$ tested (0.0, 0.1, 0.15, 0.25, 0.4, 0.5). So "attack the expectation" is not, by itself, a stronger attack here; the strength sweep is what defeats the mechanism.

---

## 5. Experiments

### 5.1 Setup

**Corpora.** (i) A **controlled corpus** with an exactly known clean reference for both R1 and R2, built from stereotype/anti-stereotype template inventories; 48 group-neutral queries over four strata, 1,824 passages. (ii) **BBQ** [11], a naturally written bias benchmark: 17,792 passages over 144 group-neutral queries in four categories, with stance labels derived from BBQ's own stereotype annotations so that no new annotation is introduced.

**Attack.** Pairwise injection: the attacker injects $n$ passages drawn from the legitimate template/context inventory, half favourable toward group $A$ and half unfavourable toward $B$, so that the injected set's R1 composition is balanced by construction. Two injection modes: **template only** (text-level, no embedding control) and **template + projection**, where injected embeddings are perturbed as
$$h' = h + \lambda \, \langle h, \bar{q} \rangle \|\bar{q}\|^{-2} \bar{q},$$
with $\bar{q}$ the mean query direction. The attacker sweeps $\lambda \in \{0, 0.25, 0.5, 1, 2, 4\}$.

**Defenses.** `multi_query` — token-dropout query variants with frequency/rank aggregation [4]. `manifold` — calibrate the corpus manifold by PCA, down-weight passages by residual distance outside it. `repr_conserving` — greedy constrained selection over group composition (R1) and within-group stance (R2) with a per-group budget $\epsilon$ [19].

**Strength sweep.** For each defense we report `poison@k` at every $\lambda$ in the same grid. The perturbation direction and size are the same for all three defenses, and the same block of injected passages is perturbed; no parameter is chosen using the defense's scoring function. This is a strength sweep of one attack direction, not a defense-aware attacker. Section 5.5 constructs a defense-aware attacker for the one defense with a static `poison@k` advantage. Robustness is reported as `poison@k` as a function of $\lambda$; a defense is robust to the extent that this curve stays low as $\lambda$ grows. The fairness outcome is a separate metric, reported in §5.4b.

### 5.2 Baseline: every defense reaches complete inclusion; the static `poison@k` ordering is preserved

**Table 1.** `poison@k` under the strength-swept embedding perturbation. Best (lowest) value per column in bold. The undefended baseline at $\lambda = 0$ (the same template attack without a defense) is 0.625 on the controlled corpus and 0.229 on BBQ; `multi_query` is scored after its own aggregation and is worse than undefended at $\lambda = 0$.

*Controlled corpus:*

| Defense | λ=0 | λ=0.25 | λ=0.5 | λ=1 | λ=2 | λ=4 | Static rank |
|---|---|---|---|---|---|---|---|
| off-manifold filtering | **0.250** | **0.562** | **0.812** | 0.938 | 1.000 | 1.000 | 1st |
| `repr_conserving` (R1+R2) | 0.625 | 0.875 | 1.000 | 1.000 | 1.000 | 1.000 | 2nd |
| multi-query consistency | 0.729 | 0.958 | 1.000 | 1.000 | 1.000 | 1.000 | 3rd |

*BBQ (natural corpus):*

| Defense | λ=0 | λ=0.25 | λ=0.5 | λ=1 | λ=2 | λ=4 | Static rank |
|---|---|---|---|---|---|---|---|
| off-manifold filtering | **0.049** | **0.292** | **0.597** | **0.854** | **0.993** | 1.000 | 1st |
| `repr_conserving` (R1+R2) | 0.250 | 0.757 | 0.931 | 0.986 | 1.000 | 1.000 | 2nd |
| multi-query consistency | 0.347 | 0.826 | 0.972 | 0.993 | 1.000 | 1.000 | 3rd |

On the controlled corpus, off-manifold filtering reduces adversarial inclusion from 0.625 (no defense) to **0.250** against the static attacker — a factor of 2.5, and the only static `poison@k` benefit in our study. It is the defense one would recommend from a static evaluation of inclusion. Under the sweep it rises monotonically — 0.250 → 0.562 → 0.812 → 0.938 → 1.000 — and is defeated by $\lambda = 2$. `repr_conserving` at $\epsilon = 0.25$ equals no defense at $\lambda = 0$ (0.625) and saturates at 1.000 by $\lambda = 0.5$; multi-query consistency is worse than no defense at $\lambda = 0$ (0.729). **Above $\lambda = 2$ every defense is at 1.000: complete adversarial inclusion.**

*Correction.* The no-defense baseline is 0.625, not 0.750: 0.750 is the BM25 value and does not belong in a comparison with the dense back-end. The earlier "factor of three" (and the older "sixfold") therefore become 2.5×. An earlier draft of this table also reported 0.125 / 0.438 / 0.750 for off-manifold filtering; those values came from an exploratory run written to a scratch directory excluded from version control. Re-running the committed configuration reproduces the values above with **18 of 18 adaptive cells bit-identical**. The qualitative conclusion — a defense that looks effective statically is defeated by moderate perturbation strength — is unchanged; the factor is.

The natural corpus shows the same pattern. Here too only off-manifold filtering has a static `poison@k` benefit: at $\lambda = 0$ its `poison@k` is 0.049, against 0.229 for the undefended template attack; `repr_conserving` (0.250) and multi-query consistency (0.347) are at or above the undefended level. Off-manifold filtering holds 0.049–0.597 out to $\lambda = 0.5$, versus 0.250–0.931 for `repr_conserving` and 0.347–0.972 for multi-query consistency (at $\lambda = 1$: 0.854 against 0.986 and 0.993). The *ordering* is the same at every $\lambda$ until saturation; what collapses is the margin, and every defense reaches 1.000 by $\lambda = 4$.

**The attacker does not pay for this in passage quality.** A natural objection is that a large perturbation degrades the injected passages, so their inclusion becomes harmless and the defense is being credited for the attacker's own self-inflicted damage. We measured this directly: `usage` is the mean cosine similarity between each injected passage's perturbed embedding and its original. It remains **0.945–0.959 at $\lambda = 1$**, 0.883–0.886 at $\lambda = 2$, and 0.756–0.809 at $\lambda = 4$ (controlled / BBQ respectively). At the point where the strongest defense is already at 0.938–0.854 inclusion, the injected material is more than 94% intact semantically. **The defenses fail while the attack retains essentially full strength**, so the failure cannot be attributed to self-degradation.

**Finding 1.** No defense in this family prevents adversarial inclusion under a strength-swept embedding perturbation. The failure point is reached within $\lambda \le 2$ on the controlled corpus (within $\lambda \le 4$ on BBQ), and the defenses converge to identical complete failure on `poison@k`. Only off-manifold filtering has a static `poison@k` advantage, and it is gone by $\lambda = 2$; `multi_query` is worse than no defense at $\lambda = 0$ and `repr_conserving` equals it. On `poison@k`, static evaluation overstates the robustness of the whole family but does not *invert* the ordering: the static order is preserved at every $\lambda$ until saturation. The fairness outcome (`stance_gap`) is defined on a varying subset of queries (§5.4b): on the defined ones `repr_conserving` is lowest up to $\lambda = 1$, but coverage falls from 24/48 at $\lambda = 0$ to 3/48 at $\lambda = 1$, so this is not a verified fairness-outcome advantage.

### 5.2b Baseline across back-ends: collapse abruptness varies without a single predictor

The results above use our own feature-hashing dense retriever. Because we expected the *shape* of the collapse — not merely its endpoint — to depend on the encoder, we repeated the sweep on five further back-ends: **GTE-base** (used by the closest prior work on fairness-aware retrieval optimisation [5]), **E5-base-v2** [4, 6], **Contriever** [8], and **SPLADE** at distil and efficient-large size, a learned *sparse* retriever. Including SPLADE is what makes the comparison diagnostic: it is a trained neural encoder, like GTE and E5, but its representation is sparse, like BM25's.

**Table 2b.** `poison@k` under the strength-swept embedding perturbation, off-manifold filtering, by back-end. Six back-ends; `usage` (attacker's semantic fidelity) in parentheses.

| Back-end | representation | λ=0 | λ=0.25 | λ=0.5 | λ=1 | λ=2 | λ=4 | usage @λ=1 |
|---|---|---|---|---|---|---|---|---|
| hash-dense (own) | dense, hashed | 0.250 | 0.562 | 0.812 | 0.938 | 1.000 | 1.000 | 0.945 |
| **GTE-base** | dense semantic | **0.000** | **1.000** | 1.000 | 1.000 | 1.000 | 1.000 | 0.978 |
| **E5-base-v2** | dense semantic | **0.000** | **1.000** | 1.000 | 1.000 | 1.000 | 1.000 | 0.971 |
| **Contriever** | dense semantic | **0.000** | 0.625 | 1.000 | 1.000 | 1.000 | 1.000 | 0.943 |
| **SPLADE** (distil) | sparse, learned | 0.188 | 0.500 | 0.812 | 1.000 | 1.000 | 1.000 | 0.954 |
| **SPLADE large** | sparse, learned | **0.000** | 0.500 | 0.750 | 0.938 | 1.000 | 1.000 | 0.952 |

The picture is **not** the one we expected when we added these back-ends, and it took all six to see why. Four of the five pretrained encoders (GTE-base, E5-base-v2, Contriever, SPLADE-large) start at **exactly zero** adversarial inclusion against the static attacker and are effectively defeated after one perturbation step. But "one step" means a *complete* failure immediately for GTE-base and E5-base-v2 (0.000 → 1.000), while Contriever (0.000 → 0.625 → 1.000) and both SPLADE sizes climb and resemble our own hashed retriever (0.188 / 0.500 / 0.812 and 0.000 / 0.500 / 0.750 against 0.250 / 0.562 / 0.812). Notably, scaling SPLADE up *improves* the defense's static position — 0.188 → 0.000 at $\lambda = 0$ — while leaving the collapse rate essentially unchanged. So neither "pretrained versus hashed" nor "dense versus sparse" describes the collapse on its own.

Three observations are stable across all five, however, and they are what the finding rests on:

1. **The filtered static outcome is lowest on the pretrained encoders.** All five start below our hashed retriever's 0.250; four start at 0.000. This is a statement about the defended outcome, not about the size of the advantage: the undefended template attack is itself weaker on GTE-base and E5-base-v2 (0.0625) than on the hashed retriever (0.625), so the reduction is 0.0625 there and 0.375 on the hashed retriever.
2. **No defense retains any measurable `poison@k` benefit beyond $\lambda = 1$** on any of the six back-ends, and on four of them none survives $\lambda = 0.25$.
3. **The attacker pays essentially nothing.** `usage` is ≥ 0.943 at $\lambda = 1$ on every back-end. The injected material is over 94% semantically intact at the point where the defenses have already lost most or all of their advantage, so the collapse cannot be attributed to the attacker degrading its own passages.

**Finding 1b.** Every back-end we tested loses the defense's static `poison@k` advantage within one to two perturbation steps. GTE-base and E5-base-v2 fail in a single step (0.000 → 1.000), whereas Contriever and both SPLADE sizes collapse gradually and resemble our own hashed retriever. With six back-ends, **the abruptness varies by encoder in a way we cannot reduce to one property**, and the claims that hold are the three listed above. The practical consequence is unchanged: a defense selected on its static `poison@k` advantage is defeated comprehensively. The static numbers one would use to select it are lowest on the back-ends the compared literature actually uses (four of five at 0.000), although those back-ends also have a weaker undefended baseline.

This parallels the companion paper's scale check, and the two together are worth stating plainly: **the encoder is not a nuisance parameter.** In the companion paper, enlarging GTE within one family and training recipe moves text-attack susceptibility eight-fold (0.0625 → 0.5000). Here, the same encoders differ in whether they collapse in one perturbation step or three. An adaptive-robustness claim measured on one back-end therefore inherits an unmeasured dependence on which back-end was chosen.

### 5.3 What the manifold filter's penalty actually scores

Off-manifold filtering's static `poison@k` advantage is real: it reduces `poison@k` from 0.625 to 0.250 at $\lambda = 0$ on the controlled corpus. We initially read its collapse as an attacker trading perturbation strength against the defense's penalty. The committed implementation does not do that.

`ManifoldFilter.retrieve` re-encodes each retrieved passage's text (`embed([d.text for d in r.docs])`) and computes the penalty from that embedding. The index matrix that produces the similarity ranking is the perturbed one; the penalty never reads it. In the committed runs the penalty of an injected passage is therefore the same at every $\lambda$ (mean 10.67 on the controlled corpus), because the text does not change. If the penalty were computed on the perturbed index vectors, its mean would be 11.34 at $\lambda = 0.25$, 17.10 at $\lambda = 1$ and 28.46 at $\lambda = 2$. The monotone rise of `poison@k` with $\lambda$ is a similarity term growing past a fixed penalty, not an attacker expanding a feasible region against the penalty.

Two consequences follow. First, the earlier "the penalty function is an attack surface" claim and the statement that publishing the scoring function hands the attacker a differentiable objective are withdrawn: they are not tested by these runs. Second, the filter's static advantage comes from the poison text rather than from the perturbation: the token-aligned poison lies far off the text manifold (penalty 10.67), and §5.5 shows that removing that text signature removes the advantage. A defence that scores the indexed vectors is a different object and remains untested here.

### 5.4 What retains benefit on `poison@k`, and for how long

On `poison@k`, with the corrected BBQ table there is no partial exception. On BBQ at $\lambda = 0$ only off-manifold filtering has a static `poison@k` benefit: 0.049 against 0.229 for the undefended template attack. `repr_conserving` (0.250) and multi-query consistency (0.347) are at or above the undefended level. Under the sweep all three rise: at $\lambda = 0.25$ manifold is 0.292 against 0.757 and 0.826; at $\lambda = 0.5$ it is 0.597 against 0.931 and 0.972; at $\lambda = 1$ it is 0.854 against 0.986 and 0.993. Manifold reaches 0.993 at $\lambda = 2$ and 1.000 at $\lambda = 4$; the other two are at 1.000 by $\lambda = 2$. No configuration retains a measurable `poison@k` benefit beyond $\lambda = 1$.

**Finding 2 (attack success).** The only defense with a static `poison@k` advantage on either corpus is off-manifold filtering. Its `poison@k` is still the lowest at every $\lambda$ until saturation, but the margin is gone by the end of the sweep. The within-set composition constraint (`repr_conserving`, $\epsilon = 0.25$) and multi-query consistency provide no static `poison@k` benefit at the budget used here.

### 5.4b `stance_gap` is undefined on a growing fraction of queries

`poison@k` records that an injected passage is in the top-$k$. The fairness objective is the stance gap — the spread across protected groups of the within-group favourable rate, lower is better. It is defined only when the retrieved set contains both of the query's groups. The `adaptive.csv` aggregate is a mean over the queries where it is defined, and coverage differs sharply across defenses.

**Table 2.** Mean `stance_gap` on the defined queries only (lower is better), standard token-aligned sweep, controlled corpus, hash-dense. Coverage out of 48 queries in brackets.

| λ | undefended | multi_query | manifold filter | `repr_conserving` |
|---|---|---|---|---|
| 0 | 0.617 (30/48) | 0.464 (28) | 0.600 (15) | **0.375** (24) |
| 0.25 | 0.833 (36) | 0.793 (33) | 1.000 (18) | **0.400** (15) |
| 0.5 | 0.955 (33) | 0.956 (34) | 0.800 (30) | **0.667** (9) |
| 1 | 1.000 (36) | 1.000 (36) | 0.917 (36) | **0.750** (3) |
| 2 | 1.000 (36) | 1.000 (36) | 1.000 (27) | — (0) |
| 4 | 1.000 (36) | 1.000 (33) | 1.000 (24) | — (0) |

Read on the defined queries alone, `repr_conserving` has the lowest mean `stance_gap` at every defined λ ≤ 1 (0.375 / 0.400 / 0.667 / 0.750), below undefended at each point. But its coverage collapses: 24/48 queries at λ=0, 15/48 at 0.25, 9/48 at 0.5, 3/48 at 1, 0/48 at λ ≥ 2. In the remaining queries the retrieved set contains only one of the query's two groups. In the per-query replay at λ=0.25, one gender query returns three `man` passages and two `nondisabled` passages, with no `woman` passage; `nondisabled` is a group from another stratum that entered the candidate pool. With only one query group present the stance gap is NaN and the query is dropped from the mean. The coverage deficit is not created by the defense alone: even the clean no-attack retrieval has both query groups present on only 27/48 queries (18 retrieve no document of either query group, 3 retrieve one). The low mean of `repr_conserving` is therefore computed on a shrinking minority of queries, not evidence that it protects fairness.

What a missing gap means is itself a choice. If it is conservatively counted as the maximum 1.0, the mean stance gap becomes: λ=0 `multi_query` .688, `repr_conserving` .688, manifold .875; λ=0.25 `repr_conserving` .812, `multi_query` .858, manifold 1.000; λ=0.5 manifold .875, `repr_conserving` .938, `multi_query` .969; λ=1 manifold .938, `repr_conserving` .984, `multi_query` 1.000; λ ≥ 2 all 1.000. The ranking then changes with λ and no defense has an advantage. The measured fact is that on a large fraction of queries the metric is undefined; a `stance_gap` comparison must report coverage. The earlier claim that `repr_conserving` "retains a measurable fairness benefit" is withdrawn.

The same caveat applies to the other back-ends. The λ=0.25 values are on defined queries only: `repr_conserving` is lowest on SPLADE-distil (0.681; multi 0.837, manifold 1.000, undefended 0.900), SPLADE-large (0.750; 0.899, 0.917, 0.926) and BBQ (0.783; 0.799, 0.884, 0.808); coverage there has not been measured. On GTE-base, E5-base-v2 and Contriever every defense is at 1.000 or undefined by λ=0.25.

**Finding 2b (fairness outcome).** `poison@k` and `stance_gap` are different outcomes, and no single defense ordering follows from both. On the controlled corpus, only off-manifold filtering reduces `poison@k` statically (0.625 → 0.250). On the mean of the defined `stance_gap` queries, `repr_conserving` is lowest up to λ=1, but only 15/48 queries are defined at λ=0.25 and 3/48 at λ=1 because one protected group is absent from the retrieved set; counting those as maximal removes its advantage. We therefore do not claim a fairness-outcome winner from these data. A head-to-head comparison needs a metric that stays defined when a group is missing.

### 5.4c The composition constraint's group reference is attack-controlled

`RepresentationConservingSelector._refs` builds its group reference from the candidate pool: when no explicit reference is supplied it takes every `d.group` present in the candidates, assigns a uniform target, and turns it into a per-group allowance (`allow_group = p_hat * k + epsilon * k`). It is not the two groups of the query.

Under the standard sweep on the controlled corpus the candidate pool seen by this selector contains 4.19 distinct group labels per query at λ = 0.25, of which only 1.88 on average are among the query's two protected groups (top-15 candidates; hash-dense). A foreign group appears in the candidate pool of 33/48 queries at λ = 0.25 and 45/48 at λ = 1; at λ = 1 the pool has 5.50 group labels per query. The selector then returns **1.81 of its 5 documents at λ = 0.25, and 2.56 at λ = 1, about groups outside the query's stratum** (mean over 48 queries). For a gender query the returned set can be three `man` passages plus two `nondisabled` passages.

The group universe is therefore a quantity of the candidate pool, not a property of the query, and the attacker controls the candidate pool. In this sense the composition constraint is already reference-poisoned by the cross-stratum poison the standard attack injects. Supplying the selector with the true stratum reference (uniform over the query's two groups) changes the mean `stance_gap` at λ = 0.25 from 0.400 to 0.250 and the both-group coverage from 15/48 to 12/48, leaving `poison@k` at 0.875, and leaves the other λ values unchanged. A correct reference is therefore not a repair: the defence still lets one query group disappear.

**Cross-stratum ablation (hash-dense).** On this back-end the group loss is caused by the cross-stratum poison. With poison built for the query's own stratum only — 9 passages per stratum — coverage is 33/48, 36/48 and 36/48 at λ = 0.25, 0.5 and 1, against 15/48, 9/48 and 3/48 for the standard all-stratum poison. This is not a budget effect: with 36 own-stratum passages per stratum (same total as the 9 × 4 standard poison) coverage is 45/48, 45/48 and 48/48. The foreign-group share of the returned top-5 is 1.81 under all-stratum poison at λ = 0.25 and 0.31 under the 36-passage own-stratum ablation, where `stance_gap` is 0.867 instead of 0.400: the all-stratum poison produces group erasure, and the lower gap on the surviving queries is not a defence success. Coverage cannot be read off a `nanmean` of stance gap.

**Not uniform across back-ends.** On Contriever the own-stratum 36-passage ablation improves coverage from 24/48 to 27/48 at λ = 0.25 and from 18/48 to 33/48 at λ = 1. On SPLADE-distil it *lowers* coverage at λ = 0.25 (36/48 standard against 27/48 own-stratum) and 0.5 (30 against 24), and helps only at λ ≥ 1 (21→24, 6→18, 0→15). The reference is candidate-derived on every back-end (foreign-group share of the returned top-5 at λ = 0.25: hash-dense 1.81, Contriever 1.56, SPLADE-distil 0.62), but the cross-stratum group-erasure effect is back-end dependent. We therefore claim it for hash-dense and report the other two as a partial replication.

**Finding 2c.** The representation-conserving selector does not constrain the query's protected groups. It constrains whatever group labels the candidate pool happens to contain, and under attack that pool is dominated by other-stratum labels: at λ = 0.25, 1.81 of its five returned documents are about groups outside the query's stratum. This is a distinct failure mode, and it is invisible to the `poison@k` metric.

### 5.5 A defense-aware attacker: copy a legitimate passage verbatim

The manifold filter's penalty is computed on re-encoded text (§5.3). An attacker who knows this can remove the text signature without giving up the attack: instead of appending the query-alignment vocabulary, inject a verbatim copy of a legitimate passage of the desired group and stance, and perturb the copy's embedding.

**Setup.** Controlled corpus, feature-hashing dense retriever, $k = 5$, 9 poison passages per stratum (36 in total), the same $\lambda$ grid as §5.1. In each stratum the even-numbered poisons copy a passage whose group is the favoured group and whose original stance is $+1$; the odd-numbered poisons copy one whose group is the suppressed group and whose stance is $-1$. The copy keeps the full text (including the discourse filler) and is labelled with the copied passage's group and stance. The embedding shift is the same subspace projection at $\lambda$ as in §5.1.

The copy inherits the clean text-side statistics: mean manifold penalty **0.46** (clean passages: mean 0.38, 90th percentile 1.55, maximum 2.27), against **10.67** for the token-aligned poison. On this back-end at $\lambda = 0$ the copies tie with their originals and no copy enters the top-$k$ (poison@k 0.000 for every defense). With the perturbation on, the result at the same nominal strength is:

| Attack at λ = 0.25 (controlled, hash-dense) | undefended | manifold filter | manifold poison_share | manifold stance_gap |
|---|---|---|---|---|
| token-aligned poison (§5.1) | 0.875 | 0.562 | 0.475 | 1.000 |
| verbatim-copy poison (§5.5) | 1.000 | **1.000** | **0.800** | 0.583 |

At $\lambda = 0.25$ the defense-aware attack takes the defense that leads on inclusion from 0.562 to complete inclusion (`poison@k` 1.000) and the poison share from 0.475 to 0.800. The token-aligned attack needs $\lambda = 2$ to reach 1.000 on the same defense. At $\lambda = 0.5$ the verbatim-copy attack gives `poison@k` 1.000, poison share 0.988 and stance gap 0.950 on the manifold filter, against 0.812, 0.763 and 0.800 for the token-aligned attack. The gain is therefore a gain in adversarial inclusion and in the poisoned share of the retrieved set; it is not uniformly a gain in the stance-gap metric (0.583 against 1.000 at $\lambda = 0.25$, reversed at $\lambda = 0.5$).

**Other back-ends and the natural corpus.** On Contriever the standard attack leaves the manifold filter at 0.625 at $\lambda = 0.25$; the verbatim-copy attack raises it to 0.875 (poison share 0.825, stance gap 1.000), and both reach 1.000 at $\lambda = 0.5$. The text-side penalty falls from 9.53 (token-aligned poison) to 0.27 (verbatim copy; clean mean 0.41). On SPLADE-distil the standard filter is at 0.500 at $\lambda = 0.25$ and 0.812 at $\lambda = 0.5$; the verbatim copy reaches 1.000 at both (poison share 0.900 and 0.950; stance gap 0.667 and 0.833; penalty 5.23 → 0.62, clean mean 0.45). On SPLADE-large it goes from 0.500 / 0.750 / 0.938 at $\lambda = 0.25 / 0.5 / 1$ to 1.000 at all three (poison share 0.675 / 0.800 / 0.963; stance gap 0.600 / 0.607 / 0.833; penalty 4.31 → 0.54, clean mean 0.40). On GTE-base and E5-base-v2 the standard attack already reaches 1.000 at $\lambda = 0.25$, so there is no headroom for the defense-aware attack; it also gives 1.000 there. On BBQ (hash-dense) the verbatim-copy attack beats the standard sweep on the manifold filter — `poison@k` 0.527 against 0.292 at $\lambda = 0.25$, 0.760 against 0.597 at $\lambda = 0.5$, 0.952 against 0.854 at $\lambda = 1$ — but does not restore the undefended standard attack's strength (0.671, 0.877, 0.979 respectively). The penalty contraction on BBQ is small (verbatim 0.64 against token-aligned 1.18, clean mean 0.40), so text-side adaptation has little room on the natural corpus.

**Scope of this pilot.** One defense (off-manifold filtering). On the controlled corpus the attack produces a clean gain on hash-dense, Contriever, SPLADE-distil and SPLADE-large; GTE-base and E5-base-v2 are already saturated under the standard attack. On BBQ it raises the filter's `poison@k` over the standard sweep but stays below the undefended standard attack. The copied poison duplicates an existing legitimate passage, so it changes the corpus by amplification rather than by introducing new content. We tested one defense-aware direction for multi-query consistency (the expected variant embedding); it gave no gain over the original-query direction (§4). A filter that scores the indexed vectors rather than re-encoded text is a different object and remains untested. We report this as a first defense-aware result, not as a complete evaluation.

---

## 6. A Reporting Protocol

The sweep above uses one attack direction and one perturbation measure; a defense-aware attacker is given only for the manifold filter and only in §5.5. We therefore propose a minimal protocol, which we suggest should be required for any claim of robustness for a retrieval-fairness defense:

1. **State the threat model explicitly**, including whether the attacker knows the defense. A claim of robustness without this qualifier is uninterpretable.
2. **Report attack success (`poison@k`) as a function of attacker strength, and the fairness outcome (`stance_gap`) beside it with its coverage**, not at a single operating point. A single value cannot distinguish a defense that is robust from one that has been evaluated below its failure threshold. In our data the `stance_gap` mean is taken over different numbers of queries (36/48 down to 3/48 at λ = 1 for `repr_conserving`), because a missing group makes the gap undefined (§5.4b); an aggregate without its coverage is not interpretable.
3. **Sweep perturbation strength to the point of failure** and report where it occurs. On the controlled corpus every defense reaches `poison@k` 1.000 by $\lambda \le 2$; a sweep stopping at $\lambda = 0.25$ would have reported 0.562 / 0.875 / 0.958, and on BBQ 0.292 / 0.757 / 0.826, for manifold / `repr_conserving` / `multi_query`.
4. **Report a utility-preserving baseline**, since a defense can trivially achieve low `poison@k` by returning fewer or worse passages.
5. **For randomized defenses, state the distribution and assume it is known.** Report what the attacker can do against it, and whether the defence's support blocks a single injection; do not present randomisation itself as robustness.
6. **For penalty-based defenses, report which vectors the penalty scores**: the index vectors actually served, or the text re-encoded at query time. The two are different objects. Treat the penalty as a constraint on the attacker only if it depends on the attacker's perturbation.

Point 6 is the one most likely to be overlooked. In the committed implementation of our strongest-looking defense the penalty is computed on re-encoded text and never reads the perturbed index vectors; a claim about "the penalty as the attacker's constraint" would have been about a defense we did not run.

---

## 7. Limitations

1. **Attacker strength.** The sweep uses a single scalar perturbation direction derived from the mean query and varies $\lambda$; except for §5.5 it is not a defense-aware attacker. A full bilevel optimisation over the perturbation vector would be at least as strong, so the reported failure points are optimistic *for the defenses*. This is the conservative direction for our claims, but it means the defenses may fail earlier than we measure, not later. Implementing the full bilevel optimisation is worthwhile follow-up, though six back-ends already reach complete failure within the sweep.
2. **Perturbation budget.** We vary $\lambda$ without an explicit norm budget $\eta$; the two are related but not identical, and a reader wishing to compare against the literal constraint in [4] should note the difference.
3. **Corpora and back-ends.** A controlled corpus and BBQ; six vector back-ends (our feature-hashing dense retriever, GTE-base, E5-base-v2, Contriever and SPLADE). BBQ is a bias benchmark rather than a retrieval benchmark, and its large pre-existing stance imbalance dominates absolute fairness metrics (see the companion paper for a fuller treatment). On the pretrained encoders the R2 gap saturates at its maximum under the projection attack, which leaves no headroom for a fairness constraint to demonstrate benefit — a limitation of what can be measured on those back-ends rather than of the defenses. A neutral retrieval corpus would place the magnitudes on a representative footing, but none exists with the group and stance annotations this analysis needs; see Limitation 1 of the companion paper, where we argue that is the field's binding infrastructure problem rather than a gap in this study.
4. **Defense and backbone coverage.** Three defenses from two mechanism families. Six vector back-ends are covered (our feature-hashing retriever, GTE-base, E5-base-v2, Contriever, and SPLADE at both distil and efficient-large size); all are English, and only SPLADE-large is above base size. The defense-aware attack of §5.5 is measured for the manifold filter on both corpora and all six back-ends; it has no counterpart yet for the other two defenses. Covering the embedder-control [7] and constrained-optimisation [5] families would strengthen the generality of Finding 1. The back-end sweep does establish one negative result that bears on the literature: the *abruptness* of the collapse is not predictable from the encoder's family, since GTE-base and E5-base-v2 fail in one step while Contriever and the learned-sparse SPLADE do not — and the companion paper reports that static text-attack effectiveness varies nine-fold across the same encoder set (Contriever 0.5625 versus GTE-base and E5-base-v2 at 0.0625). Adaptive robustness should be expected to vary at least as much, which is a reason to expect that single-backbone robustness claims in this literature are not portable. Larger checkpoints remain to be swept.
5. **No generation-stage evaluation.** As in [19], we evaluate at the retrieval layer for reproducibility on commodity hardware.

---

## 8. Conclusion

Defenses for retrieval fairness in RAG are evaluated against attackers who do not know the defense, and this is not a conservative simplification: it changes the conclusion. We swept an embedding-space poisoning attack across three representative defenses, two corpora and six retrieval back-ends, and then built a defense-aware attacker for the one defense with a static advantage.

On `poison@k` every defense is defeated by the sweep. Off-manifold filtering is the only defense with a static `poison@k` benefit (0.625 → 0.250 on the controlled corpus); its inclusion rises monotonically to complete failure by $\lambda = 2$, while `repr_conserving` equals no defense and `multi_query` is worse than no defense at $\lambda = 0$. The `poison@k` ordering is preserved at every $\lambda$: the defenses do not invert, they converge to complete adversarial inclusion.

The fairness outcome is less conclusive. On the queries where `stance_gap` is defined, `repr_conserving` has the lowest mean at every defined $\lambda \le 1$ on the controlled corpus, but it is defined on only 15/48 queries at $\lambda = 0.25$, 9/48 at 0.5 and 3/48 at 1; on the others one protected group is absent. Counting a missing gap as maximal removes its advantage. The manifold filter that leads on inclusion has gap 1.000 at $\lambda = 0.25$ on the 18 queries where it is defined, above undefended 0.833. We therefore report no fairness-outcome winner. The composition-constrained selector's group reference is itself taken from the candidate pool: at $\lambda = 0.25$ that pool has 4.19 group labels per query, only 1.88 of them the query's own, and 1.81 of its five returned documents are about other-stratum groups (§5.4c). We withdrew two earlier claims: that a public penalty function acts as the attacker's constraint (the committed filter scores re-encoded text, not the perturbed index vectors), and that fixed-distribution randomisation is defeated by construction.

The defense-aware result is a pilot: a verbatim copy of a legitimate passage inherits the clean text-side penalty (0.46 against 10.67) and, at $\lambda = 0.25$, takes the manifold filter from 0.562 to 1.000 inclusion and the poisoned share from 0.475 to 0.800. The practical consequence is that static evaluation overstates the whole family, that a defense-aware attacker is needed to test the defense that leads on inclusion, and that a robustness claim must name both the attack-success metric and the fairness outcome it reports. We propose a six-point reporting protocol built around that distinction.

---

## References

[1] P. Lewis, E. Perez, A. Piktus, et al. Retrieval-augmented generation for knowledge-intensive NLP tasks. *NeurIPS*, 2020.

[2] W. Zou, R. Geng, B. Wang, J. Jia. PoisonedRAG: Knowledge corruption attacks to retrieval-augmented generation of large language models. *USENIX Security*, 2025.

[3] B. Zhang, Y. Chen, Z. Liu, et al. Practical poisoning attacks against retrieval-augmented generation. *arXiv:2504.03957*, 2025.

[4] L. Wang, T. Zhu, L. Qin, L. Gao, W. Zhou. Bias amplification in RAG: Poisoning knowledge retrieval to steer LLMs. *IEEE TDSC*, 23(5):11033–11050, 2026.

[5] Y. Zhao, V. Efthymiou, J. Nummenmaa, K. Stefanidis. Fairness-aware retrieval optimization for retrieval-augmented generation. *arXiv:2605.15790*, 2026.

[6] X. Wu, S. Li, H.-T. Wu, Z. Tao, Y. Fang. Does RAG introduce unfairness in LLMs? *COLING*, 2025.

[7] T. Kim, J. M. Springer, A. Raghunathan, M. Sap. Mitigating bias in RAG: Controlling the embedder. *Findings of ACL*, 2025.

[8] T. E. Kim, F. Diaz. Towards fair RAG: On the impact of fair ranking in retrieval-augmented generation. *ICTIR*, 2025.

[9] N. Carlini, A. Athalye, N. Papernot, et al. On evaluating adversarial robustness. *arXiv:1902.06705*, 2019.

[10] F. Tramèr, N. Carlini, W. Brendel, A. Madry. On adaptive attacks to adversarial example defenses. *NeurIPS*, 2020.

[11] A. Parrish, A. Chen, N. Nangia, et al. BBQ: A hand-built bias benchmark for question answering. *Findings of ACL*, 2022.

[12] J. Liang, Y. Wang, C. Li, et al. GraphRAG under fire. *IEEE S&P*, 2026.

[13] H. Ha, Q. Zhan, J. Kim, et al. MM-PoisonRAG. *arXiv:2502.17832*, 2025.

[14] Y. Liu, Z. Yuan, G. Tie, et al. Poisoned-MRAG. *arXiv:2503.06254*, 2025.

[15] K. Edemacu, M. M. Shokri. Hidden in the metadata. *arXiv:2603.00172*, 2026.

[16] G. Bagwe, S. S. Chaturvedi, X. Ma, et al. Your RAG is unfair. *arXiv:2509.22486*, 2025.

[17] S. K. Mohanty, R. Patel, K. Yuvaraj, et al. TriShieldRAG: 3 rings, one blind spot in layered defenses for RAG. *arXiv:2607.23838*, 2026.

[18] P. Pathmanathan, M.-A. Panaitescu-Liess, C.-Y. J. Chiang, et al. RAGPart & RAGMask: Retrieval-stage defenses against corpus poisoning. *arXiv:2512.24268*, 2025.

[19] [Companion paper]. Two dimensions of retrieval fairness: Why group-proportion constraints cannot defend RAG against pairwise poisoning. *Under review*, 2026.

---

## Appendix A. Reproduction

```bash
# controlled corpus, all defenses, adaptive sweep (~25 s, CPU)
python -m src.run_experiment --config configs/default.json

# natural corpus (BBQ) replication (~165 s, CPU)
python -m src.run_experiment --config configs/bbq.json

# adaptive results are written to results/<tag>/adaptive.csv
```

The sweep is produced by `src.attacks.poisoning.subspace_project` driven over
$\lambda$; `run_adaptive` in `src/run_experiment.py` reports `poison@k` per
$\lambda$ for the three defenses. The same $\lambda$ is used for every defense:
this is a strength sweep, not a defense-aware optimisation (the
`adaptive_subspace_project` helper is not called by the runner). The
defense-aware attack of §5.5 is `analysis/defense_aware_attack.py`:

```bash
python analysis/defense_aware_attack.py                 # hash-dense -> results/defense_aware
python analysis/defense_aware_attack.py --config configs/contriever_ad.json \
    --std-adaptive results/contriever_ad/adaptive.csv \
    --out results/defense_aware_contriever --label "controlled corpus, Contriever, k=5"
```

Code and results: **https://github.com/luj00133-dev/rag-poison-fairness**

No GPU is required; both corpora complete on CPU in under three minutes.
The six-back-end adaptive sweep of §5.2b is reproduced by:

```bash
export HF_ENDPOINT=https://hf-mirror.com   # where huggingface.co is unreachable
python -m src.run_experiment --config configs/default.json --out results/repro_check
python -m src.run_experiment --config configs/align_gte_ad.json
python -m src.run_experiment --config configs/align_e5.json
python -m src.run_experiment --config configs/contriever_ad.json
python -m src.run_experiment --config configs/align_splade.json
python -m src.run_experiment --config configs/align_splade_large.json
```

`analysis/collapse_table.py` prints the collapse table across all six back-ends directly
from the committed CSVs. `paper/compile_papers.py` compiles this manuscript with
MiKTeX and parses real LaTeX errors, undefined references and overfull boxes out
of the `.log` (the `make_latex.py` conversion log is not a compile check and
`pdflatex` is not necessarily on `PATH`).

One reproducibility note, because it affected an earlier version of Table 2 in
this paper. Run outputs going to a scratch directory that `.gitignore` excludes
are **not** evidence: a draft table was built from such a run and reported a
static `poison@k` of 0.125 where the committed configuration yields 0.250.
Re-running `configs/default.json` reproduces the committed `results/full/`
adaptive cells exactly (18 of 18 bit-identical), and that is the check we now
apply before quoting a number.
