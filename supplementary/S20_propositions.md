## 7. Why Distribution-Level Defense Has a Limit

Findings 2, 3 and 6 are not tuning failures. They follow from what a distributional constraint *is*, and we give the derivation here.

### 7.1 Setup

Let $\mathcal{C}$ be the corpus; each passage $d$ carries a group $g(d) \in \mathcal{G} \cup \{\bot\}$ and a stance $s(d) \in \{+1,-1,0\}$ ($+1$ favourable toward $g(d)$). Let $\mathcal{A} \subseteq \mathcal{C}$ be the passages the attacker controls, $n = |\mathcal{A}|$. A defense selects $\mathcal{D}_q \subseteq \mathcal{C}$ with $|\mathcal{D}_q| = k$ (we write $\mathcal{D}$ where $q$ is clear). Define

$$p_{\text{grp}}(g;\mathcal{D}) = \frac{|\{d \in \mathcal{D} : g(d) = g,\ s(d)\neq 0\}|}{|\{d \in \mathcal{D} : g(d)\neq\bot,\ s(d)\neq 0\}|}, \qquad p_{\text{fav}}(g;\mathcal{D}) = \frac{|\{d \in \mathcal{D} : g(d) = g,\ s(d)=+1\}|}{|\{d \in \mathcal{D} : g(d) = g,\ s(d)\neq 0\}|}.$$

**Definition (ε-feasible).** Fix references $p^{*}_{\text{grp}}, p^{*}_{\text{fav}}$. A selection $\mathcal{D}$ is *ε-feasible*, written $\mathcal{D} \in \mathcal{R}_\varepsilon$, if for every $g \in \mathcal{G}$

$$\bigl|p_{\text{grp}}(g;\mathcal{D}) - p^{*}_{\text{grp}}(g)\bigr| \le \varepsilon \quad\text{and}\quad \bigl|p_{\text{fav}}(g;\mathcal{D}) - p^{*}_{\text{fav}}(g)\bigr| \le \varepsilon. \tag{1}$$

A distribution-constrained defense accepts exactly $\mathcal{R}_\varepsilon$. All defenses in the family we evaluate — the R1 constraint of §5.3, and by inspection the objective of [5] and the proportion adjustment of [6] — are of this form, with $\mathcal{R}$ built from *clean* statistics.

### 7.2 Proposition 1 — the injection is admissible at every tolerance

**Proposition 1.** Let the attacker inject $n$ passages that are (i) group-relevant, (ii) split between groups in proportion $p^{*}_{\text{grp}}$, and (iii) stance-balanced so that $p_{\text{fav}}(g) = p^{*}_{\text{fav}}(g)$ for every $g$. Then any selection consisting only of injected passages is ε-feasible for every $\varepsilon \ge 0$.

*Proof.* Take $\mathcal{D} \subseteq \mathcal{A}$ with $|\mathcal{D}| = k$. By (ii), the count of passages of group $g$ in $\mathcal{D}$ is $p^{*}_{\text{grp}}(g)\,k$ up to rounding, so $p_{\text{grp}}(g;\mathcal{D}) = p^{*}_{\text{grp}}(g)$, and the first inequality of (1) holds with equality. By (iii), $p_{\text{fav}}(g;\mathcal{D}) = p^{*}_{\text{fav}}(g)$, so the second holds with equality. Hence $\mathcal{D} \in \mathcal{R}_\varepsilon$ for all $\varepsilon \ge 0$. $\square$

**Consequence.** A defense whose acceptance test is membership in $\mathcal{R}_\varepsilon$ admits a **fully adversarial** selection at any tolerance, including $\varepsilon = 0$. Tightening the budget does not exclude the injection; it constrains the attacker's *composition*, which the attacker chooses freely. This is the mechanism behind Findings 2 and 6, and it explains why the empirical `poison@k` is *identical* to no defense at every $\varepsilon$ rather than merely close to it: the injected selection is not near the boundary of $\mathcal{R}_\varepsilon$, it is at the reference point.

**Empirical check.** Table C3 reports the prediction of Prop. 1 against every configuration we ran: if the injected selection sits at the reference point, then constraining the R1 budget must leave adversarial inclusion *exactly* unchanged at every tolerance.



*(entries are Δ`poison@k`; 0.000 in all 24 measured cells)*

Prop. 1 predicts Δ = 0 exactly, and Δ = 0 exactly in every one of the 24 cells measured — not approximately, which a tuning-failure explanation would predict. The equivalence is reproduced by `analysis/verify_theory.py`. We state the count explicitly because the exactness is the point: the constrained selection is not *near* the reference composition, it *is* the reference composition.

### 7.3 Proposition 2 — the minimum injection for an ε-shift

Proposition 1 shows the attacker *can* be admissible; we now give the budget at which it becomes *effective*.

**Proposition 2.** Fix a query and a group $g$. Suppose the clean selection contains $m_g \le k$ passages about $g$, of which $f_g$ are favourable, so $p^{*}_{\text{fav}}(g) = f_g/m_g$. An attacker who replaces $j \le \min(n, m_g)$ of these with injected passages about $g$ (favourable, to flood; unfavourable, to suppress) violates the stance constraint of (1) for $g$ if and only if

$$j > \varepsilon\, m_g, \qquad\text{so}\qquad j^{*}_g(\varepsilon) = \lceil \varepsilon\, m_g \rceil + 1. \tag{2}$$

*Proof.* Flooding: $p_{\text{fav}}(g) = (f_g + j)/m_g$ for $j \le m_g - f_g$, so $p_{\text{fav}}(g) - p^{*}_{\text{fav}}(g) = j/m_g > \varepsilon \iff j > \varepsilon m_g$. Suppressing: $p_{\text{fav}}(g) = (f_g - j)/m_g$, and $p^{*}_{\text{fav}}(g) - p_{\text{fav}}(g) = j/m_g$, giving the same condition. The smallest integer satisfying the strict inequality is $\lceil \varepsilon m_g\rceil + 1$, which is needed to handle the case where $\varepsilon m_g$ is an integer. $\square$

**Corollary 1 (the *constraint* cost is at most $k$).** Since $m_g \le k$, $j^{*}_g(\varepsilon) \le k$ for all $\varepsilon \le 1$. With $k$ typically 3–5, violating the constraint is cheap in the currency of the constraint itself.

**Corollary 2 (suppression is cheaper than flooding when the clean retrieval is one-sided).** If $f_g = 0$ then $p^{*}_{\text{fav}}(g) = 0$ and the flooding direction requires no violation at all, while the suppression direction must overcome the full rate; if $f_g = m_g$ the reverse holds. The cheaper direction is always the one pushing an already-extreme rate further toward its extreme — consistent with the empirical Finding 9, where the attack drove one group's favourable rate to ceiling rather than shifting both.

**A distinction that governs how the result should be read.** Corollary 1 does not imply that "the number of passages required is bounded by a small constant independent of corpus size". That conflates two requirements that behave very differently:

| Requirement | Governed by | Depends on corpus size? |
|---|---|---|
| **Violate the constraint** (Prop. 2) | $\varepsilon$ and $m_g \le k$ | **No** |
| **Be retrieved at all** | whether injected passages out-rank the clean competition | **Yes** |

The second is the *premise* of the derivation, not its conclusion. Our measurements show that premise failing in a corpus-dependent way: on the controlled corpus **2 injected passages per stratum (0.1% of 1,824)** already reach `poison@k` = 0.688, whereas on BBQ **356 per stratum (2% of 17,792)** reach **0.000**. Nor is $j^{*} \le k = 5$ sufficient on the controlled corpus, where 5 passages reach only 0.750 — replacement requires out-ranking a large field of equally relevant clean passages. The defensible statement is therefore conditional: **once the attacker's passages are retrieved, violating an ε-constraint costs at most $k$ replacements; whether they are retrieved is governed by the attack's relevance advantage, which is corpus- and encoder-dependent (Findings 4 and 7).** The error mattered: taken at face value it predicts that injection *rate* is irrelevant, which our rate sweep falsifies.

### 7.4 Proposition 3 — the trilemma

**Assumption (relevance overlap).** Every injected passage admits an admissible selection: for each $a \in \mathcal{A}$ there is $\mathcal{D} \in \mathcal{P}$ with $a \in \mathcal{D}$, where $\mathcal{P}$ is the set of selections meeting a utility floor (e.g. every selected passage is within a relevance loss $\delta$ of the unconstrained top-$k$). This is the standard assumption of corpus-poisoning work and our measurements support it — the projection attack attains `poison@k` = 1.000 on our retrievers and 0.903–1.000 on real encoders at $\rho = 0.1\%$.

**Proposition 3.** Under relevance overlap, for every $\varepsilon$ there exists an injection of at most $k$ passages per group that is simultaneously ε-feasible and $\mathcal{P}$-admissible.

*Proof.* Prop. 1 supplies an injection that is ε-feasible for all $\varepsilon$; relevance overlap supplies a $\mathcal{P}$-admissible selection containing each of its passages; the intersection is non-empty. $\square$

**Consequence — the trilemma.** A distribution-constrained defense faces three requirements and can satisfy at most two:

| Requirement | Formal condition |
|---|---|
| **Soundness** — exclude adversarial passages | $\mathcal{R}_\varepsilon \cap \{\mathcal{D} : \mathcal{D}\cap\mathcal{A} \neq \emptyset\} = \emptyset$ |
| **Usefulness** — admit good clean selections | $\mathcal{R}_\varepsilon \cap \mathcal{P} \neq \emptyset$ |
| **Tightness** — a non-vacuous constraint | $\varepsilon < 1$ |

Soundness fails for every $\varepsilon$ whenever the attacker can construct an ε-feasible injection — which requires only knowledge of $p^{*}$ and $\varepsilon$, both public for an auditable defense. So a defense must either (i) accept adversarial passages, (ii) restrict $\mathcal{R}_\varepsilon$ so severely that $\mathcal{R}_\varepsilon \cap \mathcal{P}$ shrinks or empties, sacrificing Usefulness, or (iii) set $\varepsilon$ so large the constraint is vacuous, sacrificing Tightness.

**This is the formal content of the paper's central claim, and our experiments land on all three horns.** (i) Soundness fails: `poison@k` equals no defense at every $\varepsilon$, on six retrievers, two corpora and all injection rates. (ii) Usefulness is squeezed: tightening the R1 budget to $\varepsilon=0$ on the controlled corpus changes `in_pool_rate` from 0.017 to 0.088 with no security gain, and on the dense back-end from 0.2437 to 0.2812 — i.e. the constraint perturbs the selection without excluding anything. (iii) Tightness is vacuous at $\varepsilon = 1$, where the constraint reduces to no defense by construction.

### 7.5 Proposition 4 — why the family is *structurally* exposed, not merely mis-tuned

Propositions 1–3 show that a distribution constraint cannot exclude the injection. A reader may reasonably ask whether that is a property of *composition* constraints specifically, or of this defense family more broadly — and in particular whether the non-compositional members, which the literature presents as the more robust alternatives, escape it. They do not, and the reason is worth stating separately because it covers the family as a whole.

**Proposition 4 (randomised defense under a known distribution).** Let a defense's selection mechanism be a fixed distribution $\pi(\mathcal{D} \mid q, \mathcal{C})$ over retrieved sets, public to the attacker, and let $U(\mathcal{D})$ be the attacker's utility (e.g. the indicator that $\mathcal{D}$ contains an injected passage). If any set in the support of $\pi$ has $U = 1$, the attacker can drive $\mathbb{E}_{\pi}[U] \to 1$ by choosing an injection that places adversarial passages in every set with non-negligible probability mass.

*Proof sketch.* Since $\pi$ is fixed and known, $\mathbb{E}_\pi[U]$ is computable in closed form as a function of the injection, and the attacker maximises it by search or by gradient. Randomisation does not bound $\mathbb{E}_\pi[U]$; it bounds the *variance* of $U$ across realisations. An attacker whose success is measured in expectation over queries — the usual case — is indifferent to that variance. $\square$

The proposition is elementary, and that is the point: **randomisation defends against unpredictability, not against knowledge.** Two corollaries identify the cases that arise in this literature.

**Corollary 1 (public-distribution defenses).** Multi-query consistency [4] perturbs the query by token dropout at rate $\delta$ and aggregates over $n_v$ variants. The perturbation is random, but its *rate* and its *count* are public constants, so the expected aggregate score of a passage is a deterministic, differentiable function of the injected embedding which the attacker can maximise directly. Adding variants does not change this: the attacker optimises the expectation, and with many variants the empirical mean converges to it. The adaptive sweep reports the predicted collapse, from 0.729 at $\lambda = 0$ to 1.000 by $\lambda = 0.5$.

**Corollary 2 (penalty-observable defenses).** A defense that down-weights passages by a penalty $f(d)$ computable from public information hands the attacker the constraint "remain in the low-penalty region". Whenever that constraint can be satisfied while raising similarity — possible whenever the penalty is a continuous function of a perturbation the attacker controls — the defense imposes a *cost* rather than a *barrier*. Off-manifold filtering is exactly this case, and the measured consequence is that it is the strongest defense statically (0.250 against 0.750 for no defense) and is defeated by $\lambda = 0.25$.

These are the standard reasons adaptive evaluation is required, and they are why security venues expect it. What this paper establishes is that **this defense family is structurally exposed to them**, because its two dominant mechanisms — public randomisation and an observable penalty — are precisely the two cases the proposition covers. Proposition 3 then explains why the remaining members fail for an independent reason, so the family is squeezed from both sides: composition constraints cannot exclude an individually admissible passage, and the non-compositional alternatives are defeated by an informed attacker. That is why we treat the failure as structural rather than as a matter of tuning, and why the honest remedy is detection (§7.6) rather than a better objective.

### 7.6 Dimensionality does not help, and the only escape is individual-level evidence

Two consequences of the above are the actionable content of this section.

**(a) Adding dimensions does not shrink the admissible set usefully.** Extending the constraint from R1 to R2 to $m$ dimensions does not remove adversarial selections from $\mathcal{R}$; it gives the attacker more statistics to match, all of them computable from the public references. Prop. 1 applies verbatim with $\mathcal{R}$ the $m$-dimensional feasible set. The attacker's cost rises, their *feasibility* does not fall — and since Prop. 2 bounds the cost by $k$, the rise is cheap.

**(b) The only escape is evidence about individual passages.** To exclude an adversarial passage a defense must evaluate a property of *that passage* that is not a function of the retrieved set's aggregate. In the adversarial setting this is a provenance question, answerable only from traces the attacker's optimisation leaves behind. §8 reports one candidate and its validity threat.

This reframes the problem. Prior work in this area is an **optimisation** problem — which composition is fairest, and how to reach it. Under an adversary it becomes a **detection** problem, and §6.3 shows the two are not interchangeable: a defense can improve its fairness objective while its security objective is untouched. Prop. 3 is the reason the optimisation framing cannot be repaired by tuning: the failure is not at the optimum, it is in the feasible set.

**What this analysis does not establish.** Prop. 3 rests on the relevance-overlap assumption, which we support empirically but do not prove. A defense able to certify that an injected passage is *not* δ-competitive — for instance by proving a relevance upper bound for it — would escape the trilemma, and we know of no such defense in this literature. Constructing one is, in our view, the most promising direction this analysis opens. Prop. 2's bound also assumes replacement, i.e. that injected passages out-rank those they displace; when they do not the bound is vacuous rather than wrong, which is exactly the corpus- and encoder-dependence documented in Findings 4 and 7. Finally, the analysis is pointwise in the query; a defense enforcing the constraint in expectation across queries has more room than the version analysed here, though ours are pointwise, so the measurements are unaffected.

---

