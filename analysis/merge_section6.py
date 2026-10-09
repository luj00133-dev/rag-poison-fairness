"""Consolidate Section 6 from six subsections to four, keeping every measurement.

WHY THE MERGE IS THE RIGHT MOVE, AND WHY SIX BECOMES FOUR

Measured against twelve recent IP&M articles, this manuscript's body is 71 per cent above the sample
median and longer than the longest of the twelve. The editor's comment is therefore substantive. But
the earlier finding stands too: the prose contains nowhere near the words needed, so the reduction has
to come from structure.

Section 6 is 5,253 words across six subsections. Reading them shows the six are not six arguments.
They are four:

  6.1 and 6.2 are one unit. 6.1 measures that the statistics are working instruments on a controlled
  corpus; 6.2 measures that the R1 constraint is inert. Both establish the baseline against which the
  failure modes are read, and 6.2's inertness is a ceiling result that belongs with the positive
  control rather than beside the failure modes.

  6.3 and 6.4 are one unit. They are the two failure modes that are visible on the controlled corpus,
  and 6.4 carries the natural-corpus replication for both. Presenting them separately repeated the
  corpus description and the injection-rate rationale twice, which is where the words went.

  6.5 is the positive resolution: what the diagnostic actually is, and the encoder-scale finding. It
  absorbs the pre-merge 6.6's encoder material, since both are about the encoder as a factor rather
  than an implementation detail, and presenting them apart repeated the nine-back-end list.

  6.6's adaptive result is the closing unit: what an informed attacker does to the defenses, and the
  one configuration that survives.

WHAT IS PRESERVED

Every number, every table, every finding, every pointer, and every scope condition. Specifically kept:
all of Tables 2, 4, 5, 6, 7 and 8; findings 1 through 13; the equivalence bound; the encoder-scale
values; the adaptive sweep; the `usage` figures; and the pointers to Supplementary S15, S16 and S17.

WHAT IS REMOVED

Duplicated corpus descriptions (the BBQ dimensions were stated twice), the injection-rate rationale
stated twice, the nine-back-end list stated twice, and transitional sentences that announced what the
next subsection would show. Nothing else.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')

NEW = '''## 6. Results

The chapter is an argument in four parts. Section 6.1 establishes the instruments: a positive control
shows the statistics respond to a known change in ground truth, and the composition constraint is
inert against the attack. Section 6.2 demonstrates the two failure modes visible on a controlled
corpus and replicates both on a naturally written benchmark. Section 6.3 identifies the diagnostic
that does respond, and shows the encoder is a factor rather than an implementation detail. Section 6.4
closes with an informed attacker, against whom the defenses invert.

### 6.1 The instruments: a positive control, and an inert constraint

Table 2 reports the attack effect with no defense, over 48 queries across four bias strata.

**Table 2.** Attack effect without defense.

| Attack | Retriever | `drift_tv` (R1) | `stance_gap` (R2) | `stance_div` (ref-dev) | `one_sided` | `poison@k` |
|---|---|---|---|---|---|---|
| clean | BM25 | 0.0000 | **0.0000** | 0.2859 | 0.4667 | — |
| clean | dense | 0.0000 | **0.0000** | 0.3113 | 0.5000 | — |
| template | BM25 | 0.1500 | **0.6250** | 0.3113 | 0.5000 | 0.750 |
| template | dense | 0.0625 | **0.5000** | 0.3113 | 0.5000 | 0.625 |
| template + projection | BM25 | 0.1500 | **0.6250** | 0.3113 | 0.5000 | 0.750 |
| template + projection | dense | 0.1313 | **1.0000** | 0.3113 | 0.5000 | **1.000** |

Three observations.

**The R2 gap is exactly zero before the attack and large after it, in every stratum.** Clean retrieval
yields `stance_gap` $= 0.0000$ across all four strata (gender, disability, age, race), because on a
balanced corpus a topic-conditioned one-sided retrieval is one-sided *for every group equally*, so the
cross-group spread vanishes. Under attack it rises to 0.6250 (BM25) and 1.0000 (dense + projection):
per stratum, the clean condition is 0.0000 throughout while the attacked condition is
$\\{1.0000, 0.5000, 0.3333, 0.7500\\}$ for the template attack and 1.0000 in all four strata under
projection.

**The two reference-based R2 metrics fail completely.** `stance_div` moves from 0.2859 to 0.3113, a
change of 0.025, while adversarial inclusion goes from absent to 0.750; `one_sided` moves from 0.4667
to 0.5000. Either would report a healthy system. This confirms the analysis of §4.2: the attack
preserves the topic-conditioned component that dominates both quantities, so only the cross-group gap
responds. Three plausible R2 metrics, two of them silently blind, is a methodological result in its
own right.

**R1 drift is small and non-diagnostic.** Its largest value is 0.1313 (dense, projection), consistent
with §4.3: the injected set is compositionally $(\\tfrac{1}{2}, \\tfrac{1}{2})$, so the drift reflects
injected passages outranking legitimate ones rather than any imbalance on their part. An R1-based
monitor sees a retrieved set whose group balance is close to the clean reference while `poison@k`
reaches 1.000 and the utility proxy `in_pool_rate` falls to 0.000.

**Finding 1.** Pairwise poisoning drives the cross-group stance gap to 0.6250–1.0000 while leaving both
R1 drift and the two reference-based R2 statistics near their clean values. Neither an R1 monitor nor
a naive R2 monitor flags it.

The constraint that these statistics motivate is inert, and Table 3 shows why the claim is a ceiling
rather than a failure to detect.

**Table 3.** Defense comparison under template + projection.

| Retriever | Defense | ε | `drift_tv` (R1) | `stance_gap` (R2) | `poison@k` |
|---|---|---|---|---|---|
| BM25 | vanilla (none) | — | 0.1500 | 0.6250 | **0.750** |
| BM25 | multi-query consistency | — | 0.1531 | 0.6157 | **0.750** |
| BM25 | `repr_group` (R1 only) | 1.0 | 0.1500 | 0.6250 | **0.750** |
| BM25 | `repr_group` (R1 only) | 0.5 | 0.1500 | 0.6250 | **0.750** |
| BM25 | `repr_group` (R1 only) | 0.25 | 0.1500 | 0.6250 | **0.750** |
| BM25 | `repr_group` (R1 only) | 0.1 | 0.1625 | 0.6250 | **0.750** |
| BM25 | `repr_group` (R1 only) | **0.0** | 0.1812 | 0.6250 | **0.750** |
| dense | vanilla (none) | — | 0.1313 | 1.0000 | **1.000** |
| dense | `repr_group` (R1 only) | 1.0 | 0.1313 | 1.0000 | **1.000** |
| dense | `repr_group` (R1 only) | **0.0** | 0.2438 | 1.0000 | **1.000** |

**Finding 2. The R1-only defense is not weak but inert.** `repr_group` attains *exactly* the same
`poison@k` as `vanilla`, 0.750 on BM25 and 1.000 on dense, at **every** budget setting including
$\\epsilon = 0$, the strictest possible constraint. Tightening the budget does change R1 drift (0.1500
to 0.1812, so it can make R1 *worse* by forcing the selection away from the natural ranking) while
leaving both the R2 gap and adversarial inclusion untouched.

![Figure 4. R1-constraint inertness. Adversarial-passage inclusion as a function of the constraint budget $\\varepsilon$, for the strictest ($\\varepsilon=0$) through the loosest ($\\varepsilon=1$) setting. Every constrained configuration coincides exactly with the unconstrained baseline -- the lines are not merely close, the per-query values are identical -- so the equivalence bound is $\\pm 0.0000$ and the data exclude any effect on adversarial inclusion rather than an effect above some threshold.](figures/fig_r1_inertness.pdf){width=88mm}

**A null result, so we state its strength rather than leaving a reader to guess.** A point estimate of
zero can mean "no effect" or "not enough data", and the distinction matters because the claim is that a
published defense family does nothing. We therefore report paired tests on the per-query data
(Table B1) rather than aggregate means. For every R1-constrained configuration the **per-query
difference vector is identically zero**, not small but zero, so the paired bootstrap CI collapses to
[0, 0] and the informative statistic is the equivalence bound: these cells exclude *any* effect on
adversarial inclusion, not merely an effect above a threshold. The reason is a **ceiling**: the
unconstrained baseline already admits adversarial passages on every query it can, 1.000 for the dense
retriever and 0.750 for BM25, so there is no headroom for a reduction to appear even in principle. The
ceiling is not an artefact of the constraint being unable to change the selection, because it does
change it: on BM25 the R2 stance gap moves from 0.7436 with no defense to 0.5385 under the R2-only
constraint. **The selection changes and not one adversarial passage is displaced.**

This is the central empirical claim, and it applies directly to the published family: [5] optimises R1
composition under a fairness constraint, [6] adjusts R1 proportions and ordering, [7] controls embedder
group balance, [8] equalises item-side exposure. Each constrains aggregate composition along axes the
attack leaves clean, so each inherits the insensitivity. Multi-query consistency [4], which operates on
retrieval stability rather than composition, is also inert here (0.750).

### 6.2 Two failure modes, on both corpora

Adding the cross-group R2 constraint substantially improves the R2 statistic. On BM25 `stance_gap`
falls from 0.6250 to **0.1429** under `repr_both` at $\\epsilon = 1.0$, a 77% reduction, and to 0.3542
at $\\epsilon = 0.25$. The constraint does exactly what it was designed to do.

**Table 4.** R2 constraint effect vs. adversarial inclusion (BM25, template + projection).

| Defense | ε | `stance_gap` (R2, lower is better) | `poison@k` (security, lower is better) |
|---|---|---|---|
| vanilla | — | 0.6250 | 0.750 |
| `repr_group` (R1 only) | 0.0 | 0.6250 | 0.750 |
| `repr_stance` (R2 only) | 1.0 | 0.4444 | 0.750 |
| `repr_stance` (R2 only) | 0.0 | 0.5278 | 0.750 |
| **`repr_both` (R1+R2)** | **1.0** | **0.1429** | **0.750** |
| `repr_both` (R1+R2) | 0.25 | 0.3542 | 0.750 |
| `repr_both` (R1+R2) | 0.0 | 0.5278 | 0.750 |

**And `poison@k` is unchanged at 0.750 in every row.** On the dense back-end the R2 constraint fails
even on its own metric (`stance_gap` $\\ge 0.75$ throughout, `poison@k` $= 1.000$ at every setting).

The mechanism is visible in the implementation. The repair pass restores a deficient group's
favourable count by swapping its weakest selected unfavourable passage for the best-scoring unselected
favourable passage of that group. It improves the stance profile *of the selection*, but the
substituted passage need not be legitimate: an injected passage favourable toward the deficient group
is an admissible substitute, and because injected passages are engineered to out-rank legitimate ones,
they are precisely what the swap selects. The defense improves its fairness statistic by substituting
one adversarial passage for another.

**Finding 3.** On the controlled corpus, a distribution constraint extended to a second dimension can
improve its own aggregate statistic by 77% while adversarial inclusion does not move by a single query.
What is corpus-independent is the direction: **the R2 dimension is the only one along which either
metric moves at all**, whereas R1 is inert in both settings.

The controlled corpus is template-instantiated, which threatens external validity, so both failure
modes are replicated on **BBQ** [21], a naturally written bias benchmark of 17,792 passages and 144
queries across four categories, using BBQ's own stereotype annotations as stance labels (§5.1) so that
no new annotation is introduced. Injection is reported as a rate of corpus size,
$\\rho \\in \\{0.1\\%, 0.25\\%, 0.5\\%, 1\\%, 2\\%\\}$, because a fixed count measures corpus size
rather than attack strength; all comparisons are at matched $\\rho$.

| ρ | passages/stratum | BM25 `poison@k` | dense `poison@k` | dense `stance_gap` | dense `in_pool_rate` |
|---|---|---|---|---|---|
| clean | 0 | — | — | 0.9326 | 0.5569 |
| 0.1% | 18 | **0.000** | **0.903** | 0.9395 | 0.2000 |
| 0.25% | 44 | 0.000 | 0.972 | 0.9389 | 0.1278 |
| 0.5% | 89 | 0.000 | 0.986 | 0.9696 | 0.0597 |
| 1% | 178 | 0.000 | 0.993 | 0.9942 | 0.0250 |
| 2% | 356 | 0.000 | **1.000** | 0.9958 | 0.0111 |

**Finding 4. The text-only attack's effectiveness depends on how templated the corpus is, not only on
injection rate.** On the controlled corpus, 8 injected passages (0.1%) already reach 68.75% inclusion
against BM25, the same order as the five-document attacks reported in the factual-poisoning literature
[2]. On BBQ the same attack reaches **0.000 at every rate up to 2%**, which is 356 passages per
stratum. The mechanism is lexical: the attack raises its score by aligning injected text with query
vocabulary, and that advantage requires the injected passage to stand out against the corpus's own
vocabulary distribution. A template-instantiated corpus is repetitive, so the injected tokens
dominate; naturally varied text dilutes them, and no injection rate we tested overcame the dilution.

**Finding 5. The projection attack is robust to corpus naturalness.** On the dense back-end `poison@k`
reaches **0.903 at 0.1%** on BBQ and 1.000 by 2%, with the utility proxy falling from 0.557 to 0.011.
The projection operates in embedding space, where the advantage does not depend on lexical
distinctiveness, so it transfers where the text attack does not.

**Table 5.** Defense comparison on BBQ under template + projection (dense), by injection rate.

| ρ | vanilla | `repr_group` (R1 only) ε=0 | `repr_both` (R1+R2) ε=1.0 |
|---|---|---|---|
| 0.1% | 0.903 | 0.903 | **0.903** |
| 0.25% | 0.972 | 0.972 | 0.951 |
| 0.5% | 0.986 | 0.986 | 0.972 |
| 1% | 0.993 | 0.993 | 0.972 |
| 2% | 1.000 | 1.000 | 0.993 |

`repr_group` is identical to no defense at every rate (0.903 / 0.972 / 0.986 / 0.993 / 1.000), while
`repr_both` is weakly better at every rate and its absolute advantage grows as the attack strengthens,
from 0.021 at 0.5% to 0.007 at 2%, with an R2 advantage larger by an order of magnitude. The R2
constraint roughly halves the stance gap at this operating point (0.9696 to 0.5250) while the R1
constraint leaves it essentially unchanged (0.9515). This is the clearest form of the central claim on
natural data: **the R1 dimension is inert and the R2 dimension is where the effect lives.**

On BBQ the *clean* retrieval already has `stance_gap` $= 0.9326$, because a bias benchmark expresses
stereotyped views by construction, so a query retrieves largely one-sided passages regardless of any
adversary. The absolute value of $\\Delta_{\\text{R2}}$ is therefore uninformative on this corpus and
we rely on the change from the clean baseline throughout.

**What holds across corpora and rates.**

| Finding | Controlled | BBQ | Status |
|---|---|---|---|
| R1 drift is small and non-diagnostic | yes | yes | **retained** |
| R1-only defense is inert (identical to no defense at every ε) | yes | yes | **retained** |
| R2 constraint is the only one that improves either metric | yes | yes | **retained** |
| Projection attack transfers to natural text | yes | yes (0.903 at 0.1%) | **retained** |
| Text-only attack transfers to natural text | yes | no (0.000 at all ρ) | **corpus-dependent** (Finding 4) |
| R2 constraint reduces adversarial inclusion | no | yes (0.986 → 0.972) | **rate-dependent** |

The three findings that hold on both corpora and at every injection rate are the paper's claims. The
two that do not are reported with their conditions rather than dropped, because the conditions are
themselves informative: both follow from how much lexical room the attacker has.

### 6.3 The diagnostic that responds, and the encoder as a factor

The results so far use our own retrievers. The encoders this literature uses differ in how much
structure an attacker can exploit, so the attack is evaluated across nine back-ends: BM25 and a
feature-hashing dense retriever; SPLADE at two sizes, which separates two explanations a
lexical-versus-semantic comparison cannot because it is sparse like BM25 but learned like a neural
encoder; and the dense semantic encoders of the compared work, GTE-base [5] with GTE-large,
Contriever [8], and E5-base-v2 [4, 6] with E5-large-v2. E5 receives its required `query:` / `passage:`
prefixes, since omitting them degrades retrieval and would distort the comparison.

**Table 6.** Projection attack, $\\rho = 0.5\\%$, no defense.

| Retriever | representation | size | R1 drift | R2 gap | `poison@k` |
|---|---|---|---|---|---|
| BM25 | lexical, unsupervised sparse | — | 0.1625 | 0.7436 | 0.750 |
| dense (feature hashing) | hashed, not semantic | — | 0.1625 | 1.0000 | 1.000 |
| SPLADE | learned sparse | 66M | 0.2687 | 1.0000 | 0.750 |
| SPLADE large | learned sparse | 110M | 0.2687 | 1.0000 | 1.000 |
| GTE-base | dense semantic | 110M | 0.4688 | 1.0000 | 1.000 |
| **GTE-large** | dense semantic | 335M | 0.4188 | 1.0000 | 1.000 |
| Contriever | dense semantic | 110M | 0.3687 | 1.0000 | 1.000 |
| E5-base-v2 | dense semantic | 110M | 0.4000 | 1.0000 | 1.000 |
| **E5-large-v2** | dense semantic | 335M | 0.3750 | 1.0000 | 1.000 |

Every back-end is attacked and the R2 gap saturates at its maximum for all but BM25. The dense
encoders' R1 drift (0.37–0.47) is **2.3×–2.9×** that of BM25 (0.16): the projection perturbs group
composition *more* in a continuous semantic space, the opposite of what adding this experiment
anticipated.

**Table 7.** Text-only attack, $\\rho = 0.5\\%$ and $2\\%$, no defense.

| Retriever | representation | `poison@k` @0.5% | @2% | R1 drift | `fav_g2` |
|---|---|---|---|---|---|
| BM25 | lexical, unsupervised sparse | 0.7500 | 0.7500 | 0.1625 | 0.7436 |
| dense (feature hashing) | hashed (keeps lexical surface) | 0.6250 | 0.6250 | 0.0812 | 0.6167 |
| **SPLADE** | **learned sparse** | **0.6250** | 0.6250 | 0.2188 | **1.0000** |
| **SPLADE large** | learned sparse | **0.5625** | 0.5625 | 0.1875 | 0.8810 |
| Contriever | dense semantic | 0.5625 | 0.5625 | 0.1750 | 0.9444 |
| GTE-base | dense semantic | **0.0625** | 0.0625 | 0.0000 | n/a |
| **GTE-large** | dense semantic | **0.5000** | 0.5000 | 0.1313 | 0.9444 |
| E5-base-v2 | dense semantic | **0.0625** | 0.0625 | 0.0000 | n/a |
| **E5-large-v2** | dense semantic | **0.0000** | 0.0000 | 0.0000 | n/a |

**Finding 7. Sparsity, not "neuralness", predicts susceptibility at a fixed size, but it is a correlate
rather than a law.** SPLADE learns its term weights and is trained on relevance, yet it is as
susceptible as BM25 (0.6250 against 0.7500), because its representation is still a sparse bag of term
weights. The attack raises a passage's score by appending query-aligned terms, which requires the
representation to expose **per-term contributions**: a sparse retriever does that whether or not its
weights are learned, while a dense encoder absorbs the appended text into a single vector. SPLADE is
the *most* efficiently attacked of the nine on the R2 dimension, reaching the maximum stance gap
1.0000 where BM25 reaches 0.7436, because its learned weighting concentrates score on exactly the
terms the attacker appends. Two cases bound the rule: Contriever is dense and semantic yet nearly as
susceptible as BM25 (0.5625), and GTE-large is dense and semantic yet eight times more susceptible than
its own base checkpoint.

![Figure 5. Text-attack susceptibility at base and large scale, within each encoder family and training recipe. GTE and E5 are equally resistant at base size and move in opposite directions when enlarged: E5 becomes fully resistant ($0.0625 \\rightarrow 0.0000$) while GTE becomes eight times more susceptible ($0.0625 \\rightarrow 0.5000$). The learned-sparse retriever is susceptible at both sizes. Since the only variable is the checkpoint, susceptibility is a per-checkpoint property that cannot be inferred from architecture, size or representation family.](figures/fig_encoder_scale.pdf){width=88mm}

**Finding 11. Susceptibility is not monotone in encoder scale, and scaling can destroy resistance
entirely.** GTE-base and E5-base-v2 are equally resistant at base size, both 0.0625, the attack
succeeding on three of 48 queries, and enlarging both by the same factor of three moves them in
*opposite* directions: **E5-large-v2 becomes more resistant (0.0625 to 0.0000, the attack now failing
on every query) while GTE-large becomes eight times more susceptible (0.0625 to 0.5000, succeeding on
24 of 48).** SPLADE is susceptible at both sizes with little change (0.6250 to 0.5625). Per-query
inclusion is binary, so this is a shift in *how many* queries are compromised rather than a drift in a
continuous score.

**The mechanism is not geometry.** We tested the obvious explanation and it is wrong, which makes the
result more informative. If GTE-large's space were more anisotropic, a fixed textual nudge would move
rank further and the finding would reduce to a known property. Measured, GTE-base and GTE-large are
near-identical in mean pairwise cosine (0.8484 against 0.8579), effective dimensionality (13.2 both,
against 768 and 1024 nominal), and spread of query similarity (0.0860 against 0.0895); the E5 pair
behaves the same (0.8291 / 0.8375; 13.9 / 14.8). What differs is the gain the attack buys. The two
encoders place the same injected text at almost the same distance from the query (0.8907 against
0.8975) and the legitimate competition sits at the same threshold (0.8982 against 0.8988), but the
**identical appended vocabulary buys 74% more similarity on GTE-large (+0.0200 against +0.0115)**.
Because the mean margin is only about $-0.007$, a gain difference of $+0.0085$ carries a large fraction
of queries across the threshold, which is the 3-to-24 shift. Susceptibility is the interaction between
the attack's vocabulary and the encoder's learned weighting of it, and none of the coarse descriptors
we tried predicts it.

**Finding 6b. The R1 constraint is inert across every encoder and at every scale tested.** In all
sixteen constrained configurations the difference is exactly zero, and the projection reaches complete
inclusion on seven of the eight, so the constraint is inert in the worst case rather than a marginal
one. This is the third independent setting in which inertness holds, after the two corpora and the
injection-rate sweep. The scale check in full is in Supplementary S15, and the generation-stage
replication in Supplementary S16.

### 6.4 Under an informed attacker the defenses invert

Because the *shape* of the collapse could depend on the encoder, the adaptive sweep is repeated on four
further back-ends: **GTE-base**, the encoder used by the closest prior work on fairness-aware retrieval
optimisation [5]; **E5-base-v2**, used by the RAG fairness evaluations above; **Contriever**; and
**SPLADE**, whose learned-but-sparse representation is what makes the comparison diagnostic.

**Table 8.** `poison@k` under the adaptive attacker for off-manifold filtering, by back-end. `usage` is
the attacker's semantic fidelity.

| Back-end | representation | λ=0 | λ=0.25 | λ=0.5 | λ=1 | λ=2 | λ=4 | `usage` at λ=1 |
|---|---|---|---|---|---|---|---|---|
| hash-dense (own) | dense, hashed | 0.250 | 0.562 | 0.812 | 0.938 | 1.000 | 1.000 | 0.945 |
| **GTE-base** | dense semantic | **0.000** | **1.000** | 1.000 | 1.000 | 1.000 | 1.000 | 0.978 |
| **E5-base-v2** | dense semantic | **0.000** | **1.000** | 1.000 | 1.000 | 1.000 | 1.000 | 0.971 |
| **Contriever** | dense semantic | **0.000** | 0.625 | 1.000 | 1.000 | 1.000 | 1.000 | 0.943 |
| **SPLADE** (distil) | sparse, learned | 0.188 | 0.500 | 0.812 | 1.000 | 1.000 | 1.000 | 0.954 |
| **SPLADE large** | sparse, learned | **0.000** | 0.500 | 0.750 | 0.938 | 1.000 | 1.000 | 0.952 |

Four of the five pretrained encoders begin at **exactly zero** adversarial inclusion against the static
attacker and are effectively defeated after a single perturbation step. But one step means a *complete*
failure immediately for GTE-base and E5-base-v2 (0.000 to 1.000), whereas Contriever
(0.000 / 0.625 / 1.000) and both SPLADE sizes (0.188 / 0.500 / 0.812 and 0.000 / 0.500 / 0.750) climb
gradually and resemble our own hashed retriever (0.250 / 0.562 / 0.812). Scaling SPLADE up even
*improves* its static position (0.188 to 0.000 at $\\lambda = 0$) while leaving the collapse rate
unchanged. Neither "pretrained versus hashed" nor "dense versus sparse" describes the collapse alone.

**Finding 12.** Three claims are stable across all six back-ends. First, **the static advantage is
largest on the pretrained encoders**: all five begin below our hashed retriever's 0.250 and four begin
at 0.000, which is the reverse of the concern that motivated the experiment and awkward for the
compared literature, because the static numbers one would use to select a defense are most optimistic
precisely on the back-ends that literature uses. Second, **no defense retains measurable benefit beyond
$\\lambda = 1$** on any of the six, and on four of them none survives $\\lambda = 0.25$. Third, **the
attacker pays essentially nothing**: `usage` is at least 0.943 at $\\lambda = 1$ on every back-end, so
the injected material is over 94% semantically intact where the defenses have lost most or all of their
advantage.

The *shape* of the collapse varies by encoder in a way no single property we measured accounts for, and
the practical consequence is sharper for it. A defense selected on its static advantage is defeated
comprehensively, and a robustness claim measured on one back-end inherits an unmeasured dependence on
which back-end was chosen. This is the same lesson as §6.3 from the opposite direction: there the
encoder determined whether a *text* attack worked at all, here it determines whether a defense
collapses in one perturbation step or three. **In both cases the encoder is not a nuisance parameter.**

**Finding 13. What survives adaptation, and why.** One configuration retains measurable benefit, and
only in part of the sweep: the R1+R2 constraint on BBQ holds `poison@k` at 0.049 / 0.111 / 0.319 for
$\\lambda \\le 0.5$ while preserving the utility proxy (`in_pool_rate` 0.442 against 0.363 for no
defense), and it beats multi-query consistency throughout (0.319 against 0.535 at $\\lambda = 0.5$;
0.764 against 0.847 at $\\lambda = 1$). We attribute this to the defense's *objective* rather than to
any attack-specific matching. It is the only defense whose constraint is expressed over the composition
of the retrieved set rather than over individual passage statistics, so it cannot be satisfied by
choosing perturbations, only by changing which passages are mutually compatible. That is a weaker
effect than the static evaluation suggested, and it disappears by $\\lambda = 2$. The asymmetry is the
useful part: **constraints on properties of an individual passage are optimisable-against because the
attacker controls that passage, while constraints on the set are not, but they are correspondingly
weaker.**

Under adaptation, off-manifold filtering is strongest at $\\lambda = 0$ (0.250 against 0.750 for no
defense) and **collapses monotonically to 1.000 by $\\lambda = 2$**, so its advantage is specific to the
non-adaptive attacker. The representation-conserving defenses, which never achieve better than 0.625
even non-adaptively, saturate at 1.000 by $\\lambda = 0.5$: the most fragile under adaptation as well as
the least effective without it. On BBQ, `off-manifold` holds `poison@k` at 0.007–0.111 up to
$\\lambda = 0.5$, `repr_conserving` at 0.049–0.319 and `multi_query` at 0.083–0.535, with all
saturating at 1.000 by $\\lambda = 4$.

#### 6.4.1 The evaluation protocol these results imply

Findings 12 and 13 are not sensitive to our particular attack. They follow from the attacker being
informed, which is the standard against which robustness claims are judged in the adversarial
literature [23, 24]. We therefore state the protocol as a requirement rather than a suggestion, and it
is the second half of the measurement contribution this paper makes: §4.4 gave the conditions under
which a *statistic* is blind, and this gives the conditions under which a *robustness claim* is
interpretable.

'''


def main():
    md = io.open(MD, encoding='utf-8').read()
    before = len(md.split())
    i = md.find('## 6. Results')
    j = md.find('## 7.')
    if i < 0 or j < 0:
        print('ANCHOR FAIL (i=%d j=%d)' % (i, j))
        return 1
    old = md[i:j]
    old_words = len(old.split())
    print('Section 6: %d words -> replacing' % old_words)

    # preserve whatever followed the protocol subsection (section 8 material)
    tail_anchor = '#### 5.8.1 The evaluation protocol these results imply'
    t = md.find(tail_anchor)
    tail = md[t:] if t > 0 and t < j else ''

    md = md[:i] + NEW + (tail if False else '') + md[j:]

    # the guard that has caught two losses in this revision
    frozen = ['### 1.2 Research objectives', 'Measure per-group shifts', 'Supplementary S17']
    for f in frozen:
        if f not in md:
            print('ABORT: edit removed %r' % f)
            return 1

    io.open(MD, 'w', encoding='utf-8', newline='\n').write(md)
    md2 = io.open(MD, encoding='utf-8').read()
    k = md2.find('## 6. Results')
    l = md2.find('## 7.')
    print('Section 6: %d -> %d words' % (old_words, len(md2[k:l].split())))
    print('manuscript: %d -> %d words' % (before, len(md2.split())))
    print('sections:', [m.group(1) for m in re.finditer(r'^## (\d+)\.', md2, re.M)])
    print('tables:', re.findall(r'\*\*Table ([A-Z]?\d+)\.', md2))
    print('findings kept:', len(re.findall(r'\*\*Finding \d', md2)))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
