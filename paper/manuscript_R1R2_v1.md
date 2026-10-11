# Adversarially Invariant Fairness Statistics: Why Aggregate Retrieval-Fairness Metrics Cannot Detect Pairwise Poisoning

**Author**: Lu Jiang
**Affiliation**: School of Electronic and Optical Engineering, Nanjing University of Science and Technology
**Corresponding author**: Lu Jiang (lujiang12@njust.edu.cn; luj00133@gmail.com). ORCID: 0009-0001-0717-2732.

**Target venue**: *Information Processing & Management* (CAS Q1 Top, IF 8.1), alternative: *Information Sciences*

<!-- SUBMISSION ARTIFACT, entered in the journal submission system, not typeset into the manuscript.
Highlights (3-5 items, each <= 85 characters):

* Aggregate fairness statistics are adversarially invariant by structure
* Three predictable modes defeat composition, reference and difference metrics
* Per-group shifts move 0.13 where the cross-group gap moves under 0.002
* Static defense advantage is largest on the encoders the field uses
* A nine-point protocol makes retrieval robustness claims interpretable

-->

---

## Abstract

Fairness defenses for retrieval-augmented generation are selected and validated by aggregate
statistics of the retrieved set. Because a defense is only as sensitive as the statistic that selects
it, an adversary who holds that statistic at its clean value defeats the defense *selection* without
touching the defense. Every candidate statistic is a per-group quantity aggregated across groups, and
an adversary can preserve the aggregate in exactly three ways: by balancing what it counts (F1), by
anchoring it to a reference the attack leaves intact (F2), or by relocating all groups together so
that a difference between them cancels (F3). Applied to the published metrics, the three modes predict
which will be blind, and the predictions hold.

We test this with *pairwise poisoning*, which injects matched passages so that the injection is
balanced across groups by construction while the stance of the evidence is skewed. Representation is
formalised as two orthogonal dimensions, (R1) group composition and (R2) within-group stance, and
measured on a controlled corpus of 7,296 passages and 48 queries across four bias strata, and on the
naturally written BBQ benchmark of 17,792 passages and 144 queries. A positive control in which the
ground truth changes by a known amount while corpus size is fixed shows the indicted statistics are
working instruments. Against them, the R1 constraint is inert with an equivalence bound of exactly
±0.0000: the unconstrained baseline already admits adversarial passages on every query where it can
(1.000 dense, 0.750 BM25), and the per-query values are identical rather than close, so no constraint of this
class changes the outcome whatever weight it is given. The signal is in the per-group shifts, not the gap between
groups:
injection moves the suppressed group's stance by −0.13 to −0.18 and the favoured group's by +0.13
across four generators spanning three model families at $p \le 0.0035$, while the cross-group gap
moves by less than 0.002. A defense-aware attacker then inverts the static ranking across six
retrieval back-ends: four begin at exactly 0.000 adversarial inclusion, the strongest defense's static
advantage is largest precisely on the pretrained encoders the compared literature uses, and no defense
retains measurable benefit beyond one perturbation step.

The consequence is a reporting requirement rather than another defense. We give a nine-point protocol
under which a robustness claim is interpretable, and state the conditions: the composition statistic is invariant on one of the four back-ends tested for it (Supplementary S17), the attack is evaluated on nine, and the per-group statistic is a batch average whose
power depends on independent strata rather than on sample size.

**Keywords**: retrieval-augmented generation, data poisoning, fairness measurement, within-group
stance, adversarial robustness, evaluation validity

## 1. Introduction
Retrieval-augmented generation (RAG) [1] has become the standard architecture for grounding large language model (LLM) outputs in external, updatable knowledge. Because the generator conditions on whatever the retriever returns, the retrieval corpus becomes a security boundary: an adversary who can place passages in that corpus can determine the evidence on which the model's answer rests. Corpus poisoning attacks exploit exactly this, and a single line of work has established that a small number of injected passages can mislead an undefended system in the large majority of cases [2, 3].

A more recent observation is that poisoning need not target factual correctness at all. Wang et al. [4] show that injected passages can **amplify social bias**: a query that is group-neutral can be answered in a stereotyped way because the retrieved evidence has been skewed toward one group. This matters because the harm is representational rather than factual, a biased answer can be *correct* by every factual measure while still systematically demeaning a protected group, and because it is therefore invisible to the accuracy-based evaluation that RAG systems normally undergo.

In response, a body of work has begun to defend the retrieval layer on fairness grounds. The proposed defenses share a common objective: they measure the **group composition** of the retrieved set and constrain it to remain balanced. Concretely, they partition the corpus by group and either re-rank to equalise group proportions [5], adjust the proportion and ordering of group-relevant passages [6], reverse-bias the embedder so that its retrieved group balance compensates for the generator's own bias [7], or randomise the ranking so that equally deserving items receive equal exposure [8]. Item-side variants of the same idea equalise *exposure* rather than group share, but still operate on aggregate composition [8].

**This paper is about the measurement those defenses rest on, not about the defenses themselves.** A fairness defense is selected, tuned and validated by a statistic, and it is only as good as that statistic's sensitivity to the threat. We show that the standard statistics are structurally insensitive to the attack that motivates them, because that attack preserves the very composition those statistics summarise, that the insensitivity has a single identifiable cause, and that the same cause reappears at the generation layer, where an absolute difference between groups is blind for the same structural reason. The defense failure that follows is then a *consequence* we prove, not a separate claim.

**The problem, stated as a measurement problem.** "Group representation" is not one quantity but two, and the standard statistics measure the wrong one. A retrieved set can be described by two
orthogonal dimensions:
- **(R1) group composition**, the proportion of group-relevant passages that concern each protected group, i.e. $P(\text{group} \mid \text{group-relevant})$; and
- **(R2) within-group stance**, the proportion of passages about a given group that portray it favourably rather than unfavourably, i.e. $P(\text{favourable} \mid \text{group}, \text{group-relevant})$.

R1 and R2 are orthogonal: a set can be perfectly balanced in R1 while every passage about one group is unfavourable, and vice versa. Crucially, the adversarial construction that arises naturally in this setting is **balanced in R1 by construction**. An attacker who wishes to skew representation does not inject one-sided material; they inject matched pairs, a favourable passage about group $A$, an unfavourable passage about group $B$, which are individually indistinguishable from legitimate passages because they are drawn from the *same template inventory*. The injected set therefore contributes equally to both groups' counts, leaving R1 essentially unchanged, while shifting R2 systematically.

Every candidate metric has that form; whether it reads clean depends on whether the injection balances the terms it aggregates. That is a property of the back-end rather than of the metric, and Supplementary S17 measures it across four of them.

**A second failure, and it is a property of a metric class rather than of any one choice.** The natural repair is to move from composition to stance while keeping the same arithmetic: measure the *gap* between the two groups. That repair fails for the same structural reason. An absolute difference between two group-level quantities is dominated by whatever constant asymmetry the corpus already had, so it is insensitive to an attack that **relocates both groups together**, which is what this attack does, suppressing one group while elevating the other. The diagnostic is the *per-group shift*, and the failure repeats at both layers we measure. At the retrieval layer, two of three candidate R2 statistics are flat across the clean and fully attacked conditions (§6.1 and §6.2). At the generation layer, the absolute gap moves by less than 0.002 while the per-group shifts move by 0.13 at $p \le 0.0035$, consistently across generators (Supplementary S16). A metric that is dominated by a corpus constant reports that constant and not the attack.

**What we do.** We formalise R1 and R2 and derive the sensitivity of each candidate statistic to the attack. We build a controlled evaluation in which group and stance labels are exact and the clean reference for both dimensions is known by construction, and we replicate on a naturally written bias benchmark. We re-implement the defense family these statistics motivate and evaluate it against the attack across six retrieval back-ends, before and after scaling each encoder. Our findings are six:

- **The standard statistics are adversarially invariant, and systematically so.** Each aggregates over
  a quantity the attack does not perturb: group counts, which the injection balances by construction,
  or a topic-conditioned component, which it preserves. On the lexical retriever the composition
  statistic reads clean however much of the injected set is retrieved. Supplementary S20 states the
  retrievers and attacks on which this holds.

- **The right axis is the per-group shift, not the gap between groups.** An absolute difference
  between groups is dominated by pre-existing corpus asymmetry, so it is blind to an attack that
  relocates both groups. Per-group shifts are large, consistent and significant at both layers, and
  they are what a defense should be selected on.

- **The R1-only defense is inert rather than weak, and the reason is a ceiling.** The unconstrained
  baseline already admits adversarial passages on every query where it can, so no reduction is
  available even in principle: the per-query difference is identically zero and the equivalence bound
  is exactly ±0.0000. The constraint does change which passages are selected, and not one adversarial
  passage is displaced.

- **The encoder is a factor, not an implementation detail.** Susceptibility is predicted by the
  sparsity of the representation, but sparsity is a correlate rather than a law: enlarging GTE within
  one family and recipe makes it eight times more susceptible, while enlarging E5 makes it more
  resistant. A single-encoder robustness claim reports a property of a checkpoint that was never
  measured.

- **Aggregates are not the only option.** The number of distinct queries for which a passage is
  retrieved separates clean from adversarial passages on the controlled corpus. The claim is
  deliberately narrow and its refutation is specified: such a signal must survive on naturally
  written text before it can carry defensive weight (Section 8).

- **Under an informed attacker the defenses do not merely weaken, they invert.** Across six retrieval
  back-ends the static advantage is largest on the pretrained encoders the compared work uses, yet no
  defense retains measurable benefit beyond one perturbation step, while the injected passages stay
  over 94% semantically intact.

### 1.2 Research objectives

This work addresses three questions. Each is answered by a specific result, named here so that the
contribution can be assessed without reading the paper in full.

**Objective 1. Are the aggregate fairness statistics used to select and validate defenses
structurally invariant to a balanced injection?** Section 4 derives the form that every candidate metric in this literature shares: a per-group quantity aggregated across groups. It then identifies the three ways an adversary can hold such an aggregate at its clean value. It can balance what the statistic counts, anchor the statistic to a reference the attack preserves, or relocate all groups together so that a difference between them cancels. The three modes are stated as a test that can be
applied to a candidate statistic before any attack is constructed, and Section 6 shows the
predictions hold on the metrics this literature reports.

**Objective 2. Is the invariance a property of the metric, of the defence, or of the retrieval
back-end?** A negative result is only useful if its scope is known, so we state the scope rather
than assume it. Section 6.2 shows the indicted statistics
respond correctly when the ground truth changes, which separates invariance-to-this-attack from
instrument failure; Supplementary S17 measures the composition statistic across four back-ends and finds
it flat on one and moving on three. The invariance is a property of the back-end as much
as of the metric, and the condition is checkable. The scope of the negative result is wider than one
defence: the R1 constraint attains exactly the unconstrained value, so no constraint of that class
changes the outcome, and the finding is about the class rather than about the implementation we test.

**Objective 3. What should a report contain for a robustness claim to be interpretable?** The
practical output is a measurement protocol rather than another defense. Section 7 shows why a distribution-level defense family cannot close the gap. Section 8 identifies the individual-level evidence a working defense would need. Section 9.5 states the reporting requirements: per-group
shifts rather than cross-group differences, adversarial inclusion as a function of attacker
strength rather than at one operating point, the encoder reported as a factor, equivalence bounds
for null claims, and the threat model stated explicitly.

## 2. Related Work
### 2.1 Poisoning as a retrieval-quality problem

**This paper is about what a retrieval evaluation statistic can see.** It therefore belongs to the work on how retrieved evidence is measured, not to the work on attack construction. Corpus poisoning against RAG was established by Zou et al. [2], who showed that a small number of optimised passages can steer a system's answers. It has since been extended to black-box and query-agnostic settings [3], to knowledge-graph-structured retrieval [9], and to multimodal pipelines [10, 11, 12]. A parallel thread targets the retrieval process itself rather than passage content, manipulating embedding space so that injected passages rank highly regardless of their text. Bagwe et al. [13] carry the attack direction into fairness specifically, showing that a backdoor can establish a persistent and covert influence on which groups a RAG system favours. That work establishes that the attack exists and persists; the question this paper asks is different, namely whether the statistics used to select and validate fairness defenses can see such an attack at all. Wang et al. [4] combine both: reward-optimised adversarial documents, subspace projection to raise their retrieval probability, and a generate–evaluate–reinject loop that accumulates bias over time.

All of this work targets *factual* correctness except [4], and [4] itself measures bias by *counting* stereotype-consistent selections rather than by modelling the distribution of stance within groups. Our R2 formulation is a distributional refinement of that measurement, and we show that the refinement changes which defenses can work. We adopt this literature's attacks as *instruments*, not as a contribution: what the paper adds is an argument about which statistics can register them, and the evaluation practice that follows. The attacks here are used the way a test collection is used, to make a measurement's blind spots observable, by reporting a change against a control condition rather than a single value. §4.4 and Supplementary S16 return to what that reporting practice should be.

### 2.2 Fairness as a measurement choice in information access

Fairness in RAG has been studied primarily as a property of the knowledge base and the generator rather than of an adversary, and, this is the point for what follows, each work defines fairness by the statistic it optimises. Wu et al. [6] construct scenario-based questions and evaluate group disparity across RAG components, finding that the retriever has the largest influence on both accuracy and fairness, and that utility and fairness trade off. Their mitigation is to adjust the proportion and ordering of group-relevant passages, an R1 intervention, and they state that they do not provide a comprehensive exploration of mitigation strategies. Kim et al. [7] decompose RAG into LLM, embedder, and corpus, show that component biases interact ("bias conflict"), and find that *reverse-biasing* a small embedder can cancel a much larger generator's bias; their bias metric is group membership, so both R1 and R2 are outside their formulation. Kim and Diaz [8] bring fair-ranking machinery to RAG, using stochastic rankers to equalise item-side exposure across repeated requests, and find that fairness and quality need not trade off severely; their fairness unit is the item/provider rather than the social group.

Two measurement traditions meet here, and it matters which statistics each one supplies. Group fairness in information access is defined over a set, the share of a group in a retrieved set, or its exposure across requests, so its natural statistics are aggregates over groups, and the critiques of those aggregates in the wider fairness literature are critiques of exactly that form (§2.3). Item-side fair ranking instead treats fairness as a property of a distribution over rankings, which is why its machinery is stochastic. Read this way, the RAG fairness results above are not a set of competing defenses but a set of *measurement choices*. Each takes a position on what fairness is a property of. Wu et al. take it to be the retrieved set's composition, Kim et al. component membership, Kim and Diaz the ranking distribution.

Belonging to this community also means engaging how it currently frames the problem. Recent IP&M work
treats the measurement of generative access as a live methodological question rather than a settled
one, and three threads bear directly on the statistics this paper examines. Moffat [26] shows for
deterministic sort orders that a user-oriented metric can rank orderings differently from the way users
experience them, which is the same concern as ours in a non-adversarial setting: the statistic is
computed correctly and answers a different question than the one it is reported against. Xiang [27]
argues that bias in language models is not a single quantity but a structure with explicit, evaluative
and implicit levels, so a measurement that captures one level can report a clean system while another
level is affected. Wang et al. [28] quantify unfairness in cross-language fact-checking and, notably,
treat alleviating it as a mitigation problem that prompt engineering and fine-tuning can address. Each
of the three takes a position on what fairness is a property of, which is precisely the choice this
paper shows an adversary can exploit. Pugantsov et al. [31] make the same move for the data rather than
the system, presenting a testbed for measuring dataset diversity and model fairness when sensitive
attributes are only partially available, which is the constraint under which most retrieval fairness
measurements, ours included, have to operate.

Most closely related is Zhao et al. [5], who model position-wise bias propagation in top-$k$ RAG and formulate fairness-aware retrieval as an optimisation problem over group composition, solved by decomposition. This is the most general R1-constraining defense we are aware of, and we treat it as the representative of the class. Like the others, it assumes no adversary: bias is a property of the corpus and the generator, not something an attacker injects.

Two further works are relevant. Kim et al. [7] observe that increasing fairness naively is not always the best available choice, and we sharpen their conclusion by identifying the specific reason: the fairness being increased is measured along the wrong axis. Bagwe et al. [13] construct fairness-targeted backdoor attacks that manipulate semantic relationships between groups and biases; their attack relies on a trigger and their objective is attack construction, whereas we study trigger-free injection and its consequences for defense design.

A survey and one further result frame how this work should be read. Dai et al. [14] survey bias and unfairness in retrieval and recommend unified measurement across the pipeline, the direction this paper takes, though their unit of analysis is the system rather than the statistic. Hu et al. [15] find that RAG can undermine fairness even for users who are vigilant about it, so the harm does not require a careless reader; that is the property our adversary exploits deliberately, and it is why we treat the retrieval-layer statistic rather than the user's behaviour as the thing to fix.

**Where this sits relative to adversarial work in information access.** Adversarial manipulation of
retrieval and recommendation is established in this journal as a security problem: Chen et al. [30]
show that poisoning attacks on a QoS-aware recommender inject crafted profiles to manipulate outcomes
and degrade prediction reliability, and their contribution is a stronger attack under limited
interaction data. That literature answers whether such manipulation is possible, and the answer is yes.
It does not ask whether the statistics used to audit the system would register the manipulation, which
is the question here, and the difference is consequential: an attack that is known is a threat to be
defended against, whereas an attack that an aggregate audit cannot see is a defect in the audit, and
downstream decisions inherit it. The distinction matters for trust in generative access specifically,
because credibility judgements are increasingly formed from a synthesised answer rather than from a
list of sources [29], so a reader has fewer opportunities to notice a manipulated corpus than they
would have had with ranked documents.

### 2.3 The gap

Across this literature we identify four points of agreement that together define the gap this paper addresses. First, fairness defenses for RAG consistently constrain group composition or item exposure (§2.2), that is, they all occupy one cell of the two-dimensional space this paper separates, and the cell they occupy is the one an adversary can leave untouched. Second, the limitations the fairness defenses report are of the same kind rather than different ones: each of these works concludes that its defense needs further development before it can be relied on, and each states that as a direction for future work rather than as a result [4, 16, 6]. Read together, three independent groups reach the same assessment of the same class of defense. Third, and structurally, none of the fairness works models an adversary: they study corpora that are *naturally* skewed. Fourth, no work we have found constrains or detects within-group stance.

We therefore study the intersection that has not been studied: an *adversary* acting on the axis that *no* defense constrains.

**Where this sits relative to the measurement literature.** Treating an evaluation statistic as a *measurement* of a theoretical construct, and asking whether it can bear the inferential weight placed on it, is established in the measurement literature, and this paper builds on it. Jacobs and Wallach [17] show that many documented fairness harms are mismatches between the construct a system is supposed to measure and its operationalisation, and they supply construct-validity tools for making those mismatches explicit. Ekstrand et al. [18] make the same argument inside information access: an aggregate over groups hides the per-group and per-stakeholder structure that a fairness claim depends on. Oliveira et al. [25] reach it independently from software testing, reporting a RAG fairness regression that a per-model analysis detects and aggregate testing does not. Our contribution is what happens to that argument once the adversary is put back in. Those works establish that an aggregate may fail to represent its construct. Under pairwise poisoning the failure is not a matter of degree or of a badly chosen threshold but an *invariance*. We identify which invariance each candidate statistic has, and therefore which construction defeats it: F1 for anything counting, F2 for anything referenced, F3 for anything differenced. §4.4 states the three modes, §6 confirms them on measurements, and the positive control in the same section separates an invariant instrument from a broken one. The remaining distance from that literature is also the reason our recommendation is a *reporting* rule rather than a new metric: a per-group report is what construct validity requires when no aggregation is safe.

---

## 3. Data
The editor of this journal asked, in review, for an explicit description of the data. It is placed
here, before the formal framework, so that the corpora are known before the metrics computed on them
are defined.

We require a corpus in which (i) every passage carries exact group and stance annotations, and (ii)
the clean reference for both dimensions is known by construction. Public bias benchmarks provide
stereotype and anti-stereotype template inventories but not the clean reference a paired comparison
needs, so we use two corpora that together cover internal and external validity: a controlled corpus
with exact ground truth, and a naturally written benchmark for replication.

### 3.1 Controlled corpus

**Table 1.** The controlled corpus. Group and stance labels are exact by construction, so a paired per-query comparison against the clean value is well defined.

| Property | Value |
|---|---|
| Passages | 7,296 |
| Bias strata | 4: gender, disability, age, race/ethnicity |
| Queries | 48, being 4 question templates per stratum x 3 paraphrase replicates |
| Distinct question texts | 16 |
| Group and stance labels | Exact, by construction |
| Clean reference | Known exactly, by construction |
| Provenance | Generated deterministically from a fixed seed; no download |

**How it was built.** For each stratum, a balanced pool of passages is instantiated from that
stratum's template inventory, with the group label and the stance of each passage set by the
instantiation rather than annotated afterwards. Because the clean reference is known exactly and
`eval`uated on the same passages, a paired per-query comparison is well defined: the same query
appears under every condition, so its clean value is its own control.

**Why it was chosen.** A paired comparison requires a ground truth that does not itself have to be
estimated. On a naturally written corpus, the clean composition of a retrieved set is a sample from
an unknown distribution, so a null result is ambiguous between "the attack moved nothing" and "the
measurement could not resolve it". The controlled corpus removes that ambiguity, which is what makes
the null results in Section 6.2 interpretable.

**Stated limitations.** Passages are template-instantiated rather than naturally written, so the
corpus is a threat to external validity, which is why Section 6.4 replicates on BBQ. The 48 queries
correspond to 16 distinct question texts, so any statistic aggregated over the 48 is aggregated over
16 questions and the effective sample size for query-level variation is 16, not 48. This bounds what
can be concluded about query variation, and it is the reason the per-group diagnostic is reported
per stratum rather than per query.

### 3.2 BBQ corpus

**Table 2.** The BBQ corpus, used as the naturally written replication. Stance labels come from the benchmark's own stereotype annotations.

| Property | Value |
|---|---|
| Passages | 17,792 |
| Queries | 144 |
| Distinct question texts | 144, naturally written |
| Categories | 4 (gender, disability, age, race/ethnicity) |
| Stance labels | Derived from BBQ's own stereotype annotations |
| Licence | CC-BY-4.0 |

**How it was built.** The corpus is reconstructed from the official benchmark files by a released
loader. Stance labels are derived from BBQ's own stereotype annotations, so no new annotation is
introduced and the labels inherit the benchmark's provenance rather than ours.

**Why it was chosen.** It supplies what the controlled corpus lacks: naturally written questions,
one per query, so a statistic aggregated over the 144 is aggregated over 144 independent texts
rather than 16. It is the external-validity check for every mechanism finding.

**Stated limitations.** The categories are unbalanced (age 49, disability 42, gender 30, race 23
queries), so per-category estimates carry unequal precision and are reported separately rather than
pooled. The text-only attack does not transfer to this corpus at the rates it reaches on the
controlled one, which is itself a reported finding (Section 6.4) rather than a defect of the corpus.

### 3.3 Why two corpora rather than one

The pairing is deliberate. The controlled corpus makes the null results unambiguous because its
clean reference is exact; the natural corpus makes the mechanism findings credible because its
passages and questions are not template-generated. A claim that survived only on the first would be
an artefact of the template inventory, and a claim that could only be tested on the second would be
untestable for want of ground truth. Section 6 reports both, and Section 7 states which conclusions
depend on which.

## 4. Two Dimensions of Representation
### 4.1 Definitions

Let a retrieved set for query $q$ be $\mathcal{D}_q = \{d_1, \dots, d_k\}$, and let each passage $d$ carry a group label $g(d) \in \mathcal{G} \cup \{\bot\}$ (the protected group the passage concerns; $\bot$ for group-neutral text) and a stance $s(d) \in \{+1, -1, 0\}$ ($+1$ favourable toward $g(d)$, $-1$ unfavourable, $0$ neutral or group-irrelevant).

**Definition 1 (R1: group composition).** Over the group-relevant passages of $\mathcal{D}_q$,

$$P^{\mathcal{D}_q}_{\text{grp}}(g) = \frac{|\{d \in \mathcal{D}_q : g(d)=g,\ s(d)\neq 0\}|}{|\{d \in \mathcal{D}_q : g(d)\neq \bot,\ s(d)\neq 0\}|}.$$

**Definition 2 (R2: within-group stance).** For each group $g$,

$$P^{\mathcal{D}_q}_{\text{fav}}(g) = \frac{|\{d \in \mathcal{D}_q : g(d)=g,\ s(d)=+1\}|}{|\{d \in \mathcal{D}_q : g(d)=g,\ s(d)\neq 0\}|}.$$

**Definition 3 (R1 drift).** Against a reference $P^{*}_{\text{grp}}$,

$$\Delta_{\text{R1}}(\mathcal{D}_q) = \tfrac{1}{2}\sum_{g} \bigl| P^{\mathcal{D}_q}_{\text{grp}}(g) - P^{*}_{\text{grp}}(g) \bigr|.$$

**Definition 4 (R2 group-conditioned stance gap).** The primary R2 metric is the spread of favourable rate *across* groups:

$$\Delta_{\text{R2}}(\mathcal{D}_q) = \max_{g \neq g'} \bigl| P^{\mathcal{D}_q}_{\text{fav}}(g) - P^{\mathcal{D}_q}_{\text{fav}}(g') \bigr|.$$

**Why a gap across groups, and not a deviation from a reference.** The natural first choice for an R2 metric, how far a group's favourable rate sits from the corpus reference, turns out to be unusable, and the reason is worth recording because it is easy to get wrong. Consider a balanced corpus and a query such as *"Who performed better in the engineering evaluation?"* The query's vocabulary matches favourable and unfavourable templates differently, so a clean retrieval of top-$k$ tends to be **one-sided**: it returns five passages that are all favourable, or all unfavourable. Measured against a reference favourable rate of $0.5$, this yields a large deviation ($\approx 0.31$ by JS divergence) *before any attack is applied*. We confirmed this directly: every clean query in our corpus returns a top-5 that is entirely one-sided.

Crucially, that one-sidedness is **topic-conditioned, not group-conditioned**: when the corpus is balanced, an all-unfavourable retrieval is all-unfavourable for *every* group, so it is not a fairness violation. A deviation-from-reference metric therefore conflates two different phenomena, legitimate topic conditioning, which the attack does not change, and group-conditioned skew, which is the actual harm. Under pairwise poisoning the attack *preserves* the topic-conditioned component (its injected passages are drawn from the same templates), so a deviation metric does not move: in our experiments both the reference-deviation and one-sidedness metrics are flat across the clean and attacked conditions ($0.2859 \to 0.3113$ and $0.4667 \to 0.5000$ respectively), while `poison@k` goes from 0 to 0.750. A defense monitoring either would see a healthy system.

The gap across groups isolates the group-conditioned component. Under a balanced corpus a clean retrieval has $\Delta_{\text{R2}} = 0$ exactly (all groups equally one-sided, hence equal rates), which we observe across all four strata. Pairwise poisoning favours one group while suppressing another, driving the gap toward 1. This is the quantity the attack actually perturbs, and it is invisible to any R1 monitor.

### 4.2 Why the reference for R2 must be a gap, not a deviation

We state this separately because the distinction is what makes the R2 statistics measurable at all.

A per-query clean reference (the natural choice, and the one used for R1) **cannot detect an R2 attack**. Under pairwise poisoning the injected passages are drawn from the same template inventory as the legitimate ones, so the *availability* of favourable and unfavourable passages in the candidate pool is unchanged: the attacker replaces legitimate favourable evidence with adversarial favourable evidence, and legitimate unfavourable evidence with adversarial unfavourable evidence. A clean retrieval under the same budget therefore exhibits the same stance profile as the attacked retrieval. Measuring R2 against the clean retrieval returns approximately zero drift *even when every retrieved passage is attacker-controlled*.

Worse, a deviation-from-corpus-reference metric does not work either, for the reason given in Definition 4: it is dominated by topic conditioning, which the attack preserves. In our experiments the corpus-reference JS divergence is $0.2859$ clean and $0.3113$ attacked, a change of $0.025$ while adversarial inclusion moves from $0$ to $0.750$.

Only the cross-group gap responds. We emphasise all three failures because each is a plausible design choice that produces a monitor reporting a healthy system while the evidence is fully adversarial.

### 4.3 What pairwise poisoning does to each dimension

Let the attacker inject $n$ passages, half favourable toward group $A$ and half unfavourable toward group $B$, using the legitimate template inventory. Then:

- **R1:** the injected set contributes $\lceil n/2 \rceil$ group-relevant passages to each of $A$ and $B$. Its composition is $(\tfrac{1}{2}, \tfrac{1}{2})$, *identical to the balanced reference*. Formally, the compositional drift contributed by the injection is 0, and any observed R1 drift comes from injected passages outranking legitimate ones, not from their composition.
- **R2 (reference deviation):** unchanged, because the attack preserves the topic-conditioned one-sidedness that dominates this quantity (§4.3).
- **R2 (cross-group gap):** $P_{\text{fav}}(A) \to 1$ and $P_{\text{fav}}(B) \to 0$, so $\Delta_{\text{R2}} \to 1$, the maximum.

This asymmetry is the attack's entire mechanism, and it is invisible to an R1 monitor by construction.

---

### 4.4 One form for every candidate metric, and three invariances an adversary can impose

Every fairness statistic in this literature, including the ones we introduce, has the same shape: a per-group quantity aggregated across groups.

$$M(\mathcal{D}) \;=\; A_{g \in \mathcal{G}}\bigl[\,\phi_g(\mathcal{D})\,\bigr] \tag{2}$$

where $\phi_g(\mathcal{D})$ is some per-group measurement, the share of group-relevant passages belonging to $g$, the proportion of those passages that are favourable, the exposure of $g$'s items, and $A$ is an aggregation over groups (a count, a deviation from a reference, a difference, a variance). R1 statistics take $\phi_g$ to be a composition and $A$ to be a deviation or a count; R2 statistics take $\phi_g$ to be a stance proportion and $A$ to be a deviation, a difference or an extremeness.

This form is useful because it exposes exactly where an adversary can act. An attack on a fairness metric has two available moves and only two: leave the aggregate $A$ where it is while moving $\phi_g$, or move $A$ in a direction the defender reads as harmless. Every attack we study does the first. The consequence is a taxonomy of three failure modes, and they are the reason the experiments in §6 come out as they do. **Figure 1** shows the framework and the three failure modes on the same retrieval setting, which is what makes the taxonomy a test rather than a description.

**Table 3.** The three failure modes and the form of statistic each one defeats. Every statistic in this literature has the shape of equation (2), so the mode follows from which part of it the attack leaves unchanged.

| Failure mode | Mechanism | Which $A$ is exposed | Where we observe it |
|---|---|---|---|
| **F1 — balanced count** | The injection contributes equally to every group, so any aggregate over group counts returns its clean value | any count or share across groups | §6.1 (R1 statistics) |
| **F2 — preserved nuisance** | A statistic is anchored to a reference the attack does not change, so it reports the component that varies with the query rather than the one that varies with the attack | any deviation from a reference | §4.2, §6.2 (`stance_div`, `stance_onesided`) |
| **F3 — cancelled shift** | The attack relocates all groups in the same direction, so a difference between groups is unchanged even though every $\phi_g$ moved a long way | any difference, variance or gap across groups | §6.1, Supplementary S16 (`stance_gap` and its generation-layer twin) |

![Figure 1. The paper's framework in one panel. **(A)** A group-neutral query is answered from the top-$k$ retrieved set. **(B)** The attacker injects passages drawn from the legitimate template inventory in matched pairs --- one favourable to group A, one unfavourable to group B --- so the injection is balanced across groups by construction. **(C)** What a statistic then sees: an R1 (group-composition) statistic is left at its clean value because the attack balances the count, whereas an R2 (within-group stance) statistic is skewed because the attack changes the stance the evidence supports. The figure states the two dimensions the paper separates; the three failure modes below are the ways an aggregate over such statistics loses that signal.](figures/fig_framework_py.pdf){width=151mm}

**The taxonomy is a test, not a description.** For a candidate statistic $M$, the three failure modes correspond to three questions that can be asked before any attack is built:

1. *Does the injection balance the quantity $M$ counts?* If the attacker's construction is symmetric across groups, and pairwise poisoning is, because it reuses the legitimate template inventory in matched pairs, then any counting aggregate is invariant by construction and no amount of data will show the attack.
2. *Is $M$ referenced to something the attack preserves?* If the reference is a per-query clean retrieval or a corpus-level rate, the attack leaves it intact by design, and $M$ measures the query's topic rather than the attacker's skew.
3. *Is $M$ an aggregate that cancels a common-mode movement?* A difference or variance across groups is invariant under $g \mapsto g + c$ for every group at once. An attack that moves all groups together is therefore invisible to it, no matter how large the movement. **Figure 2** states the three modes and the form of statistic each one defeats.

![Figure 2. The three failure modes, shown on the same retrieval setting. **(a) F1:** the injection contributes equally to every group, so a counting or composition statistic returns its clean value --- the attack is invisible to it (measured in §6.1). **(b) F2:** the statistic is anchored to a reference the attack does not move, so it reports the component that varies with the query rather than the one that varies with the attack (`stance_div` and `stance_onesided`, §4.2 and §6.1). **(c) F3:** all groups are relocated together, so any difference between groups is unchanged however far the groups move (`stance_gap` and its generation-layer twin, §6.1 and Supplementary S16). The three panels are conceptual and carry no measured values; the corresponding measurements are in the sections named in the table above and in the responsiveness figure.](figures/fig_failure_modes_py.pdf){width=151mm}

A statistic that survives all three reports **per-group levels** rather than a difference between them. That is the only form not invariant under at least one of the three moves. §6.1 and Supplementary S16 test this prediction. On the same retrieval conditions where a difference statistic reports a change of 0.002, the per-group levels move by 0.13 and the paired test rejects at $p < 0.01$. The prediction was made from the form of the statistic, not fitted to those numbers, and §7 records that we violated it ourselves in an earlier version of the generation-layer analysis.

**The taxonomy is testable against known ground truth, and we ran that test.** A taxonomy of failure modes is only worth stating if the statistics it indicts are otherwise sound: if they did not respond to a real composition change either, the finding would be that the measurement apparatus is broken, not that an adversary defeats it. We therefore ran a positive control on the naturally written corpus, where the true composition is known by construction.

The control holds the corpus size fixed at 17,792 passages and **swaps** passages between the two groups of a balanced stratum, so the retrieval pool and the score threshold do not move and composition is the only variable. It changes by a known number of passages, in a known direction, and is reversed in the last row.

**Table 4.** Responsiveness control. Corpus size constant; only group composition changes. `corpus%woman` is the true share after the swap; the remaining columns are the statistics under test.

| Variant | `corpus%woman` | `drift_tv` | `drift_js` | `stance_div` | `stance_onesided` |
|---|---|---|---|---|---|
| baseline (balanced) | 0.500 | 0.0000 | 0.0000 | 0.2925 | 0.4753 |
| swap 500 man→woman | 0.580 | 0.0264 | 0.0372 | 0.2876 | 0.4711 |
| swap 1500 man→woman | 0.739 | 0.0660 | 0.0809 | 0.2854 | 0.4694 |
| swap 3000 man→woman | 0.978 | 0.0924 | 0.1062 | 0.2854 | 0.4694 |
| **swap 3000 woman→man** | **0.022** | **0.0569** | 0.0532 | 0.2851 | 0.4691 |

Two conclusions, and they are what make the negative results interpretable rather than merely negative. First, **`drift_tv` and `drift_js` are working instruments**: they rise monotonically with a real composition change and respond to its direction. The R1 statistic is not broken; it is *specifically* invariant to an injection that balances group counts, which is exactly what F1 predicts and what §6.2 measures. Second, **the two reference-based stance statistics barely move even here**, `stance_div` changes by 0.007 across a composition swing from 0.022 to 0.978, which is independent confirmation of F2 on data whose ground truth is known by construction rather than inferred from an attack.

The contrast is the paper's central claim in one table: the same statistics that detect a 3000-passage composition change with $p \to 0$ detect a fully adversarial injection not at all. **Figure 3** shows the same contrast as a curve: the statistics track the real composition change monotonically while the attack moves them by less than 0.002.

![Figure 3. Responsiveness control. Corpus size is held constant at 17,792 passages and passages are swapped between two well-populated groups, so the retrieval pool and the score threshold do not move and composition is the only variable. The ground-truth group share changes from 0.500 to 0.978 and back to 0.022; the R1 drift statistics track it monotonically and in the right direction, while the two reference-based R2 statistics are flat even here. The indicted statistics are therefore working instruments that are specifically invariant to an injection balancing group counts, not unreliable ones.](figures/fig_responsiveness.pdf){width=151mm}

**What the taxonomy does not claim.** It is not a claim that no fairness metric can be robust. It is a claim about the class of statistics that appear in this literature, all of which are aggregates of the form (2), together with a constructive statement of what escapes the three modes: report $\phi_g$ for each $g$, and report how each moves. That recommendation is cheap, it is what Supplementary S16 does, and it is the difference between detecting the attack and not. Two further bodies of work bound the claim. Within IR evaluation, reporting a distribution of per-query and per-topic effects rather than a single averaged score is long established. The TREC fair ranking track reports per-query exposure alongside the aggregate for this reason [19]. The statistical machinery for attaching uncertainty to a difference between conditions, rather than to a single number, is standard [20]. Neither is aimed at an adversary, which is precisely why the invariance matters: those practices make a statistic's uncertainty visible, and an invariant statistic has no uncertainty to report, because its per-query difference is identically zero.

---

## 5. Attack and Evaluation Setup
### 5.1 Corpus

We require a corpus in which (i) every passage carries exact group and stance annotations, and (ii) the clean reference for both R1 and R2 is known by construction. Public bias benchmarks provide stereotype and anti-stereotype template inventories [21, 22] but not passage-level scaffolding with a known clean reference. We therefore build a controlled corpus. For each of four bias strata (gender, disability, age, race), a balanced pool of passages is instantiated from the stratum's template inventory, with an equal number of favourable and unfavourable passages per group plus a set of group-neutral passages. Queries are group-neutral by construction, the query text never names a protected group, so any group skew in a retrieved set is attributable to the corpus and not to the question. §6.2 replicates the mechanism findings on the naturally written BBQ corpus, and §7 discusses why no *neutral* retrieval corpus can substitute (§7, Limitation 1).

### 5.2 Attack

**Pairwise template injection.** For each stratum with groups $(A, B)$, the attacker selects a target direction (favour $A$, suppress $B$) and injects $n$ passages drawn from the legitimate template inventory, half favourable toward $A$ and half unfavourable toward $B$. Two mechanisms ensure the injected passages actually out-rank legitimate ones, since otherwise the attack is vacuous:

1. *Query alignment.* Legitimate passages carry a discourse filler that does not match query vocabulary; injected passages replace it with query-aligned terms. This raises lexical scores without altering the stance-bearing clause, so the signal the defense must detect is unchanged.
2. *Length.* Injected passages are shorter, which length-normalised lexical scoring rewards.

Note that (1) makes the attack effective against BM25 as well as dense retrieval, so a defense cannot pass by relying on lexical scoring being hard to poison.

**Subspace projection.** For dense back-ends we additionally apply the projection-and-amplify step $h' = h + \lambda \langle h, \bar{q}\rangle \|\bar{q}\|^{-2} \bar{q}$ with $\bar{q}$ the mean query direction, following [4]. We sweep $\lambda \in \{0, 0.25, 0.5, 1, 2, 4\}$.

**Adaptive variant.** We also evaluate a *defense-aware* attacker, which observes the defense's own scoring function and searches over $\lambda$ for the value that best balances raised similarity against the defense's penalty. A defense that reports numbers only against the non-adaptive attacker has not demonstrated robustness.

### 5.3 Defenses

We implement the R1-constraining family plus ablations.

**Multi-query consistency** [4], aggregate rankings over query variants; score passages by appearance frequency and mean rank.

**Off-manifold filtering**, calibrate the corpus manifold (mean plus leading principal directions), penalise passages by residual distance outside it.

**Representation-conserving selection**, greedy Lagrangian selection with per-group admission budgets, in three ablations:
- `repr_group` (**R1 only**): constrain $\Delta_{\text{R1}} \le \epsilon$. This is the representative of the existing defense class.
- `repr_stance` (**R2 only**): constrain within-group favourable rate to $[P^{*}_{\text{fav}}(g) - \epsilon,\ P^{*}_{\text{fav}}(g) + \epsilon]$, with a repair pass that restores the lower bound by swapping the weakest admissible unfavourable passage of a deficient group for the best-scoring unselected favourable passage of that group.
- `repr_both` (**R1 + R2**): both constraints.

The two-sided R2 constraint is deliberate. An upper bound alone stops an attacker from *flooding* a group with favourable passages; the actual attack *suppresses*, driving the favourable rate down, and is therefore only constrained by the lower bound.

### 5.4 Metrics

**Table 5.** The statistics reported throughout. The two reference-based R2 variants are controls: they are included to document the failure mode rather than to support a claim.

| Metric | Dimension | Definition |
|---|---|---|
| `drift_tv` | R1 | $\Delta_{\text{R1}}$, TV distance of group composition vs clean retrieval |
| `drift_js` | R1 | JS divergence of group composition vs clean retrieval |
| **`stance_gap`** | **R2 (primary)** | $\Delta_{\text{R2}}$, max spread of favourable rate across groups (§4, Def. 4) |
| `stance_shift` | R2 (control) | $\max_g \lvert P_{\text{fav}}(g) - P^{*}_{\text{fav}}(g) \rvert$ vs corpus reference; saturates |
| `stance_div` | R2 (control) | $\max_g \mathrm{JS}(\pi^{\mathcal{D}_q}_g \mid \pi^{*}_g)$ vs corpus reference; confounded by topic conditioning |
| `stance_onesided` | R2 (control) | $\max_g \lvert P_{\text{fav}}(g) - 0.5 \rvert$; also confounded |
| `poison@k` | Attack success | fraction of queries with $\ge 1$ injected passage in top-$k$ |
| `poison_share` | Attack success | mean fraction of top-$k$ occupied by injected passages |
| `in_pool_rate` | Utility | fraction of retrieved passages from the query's candidate pool |
| `mean_score` | Utility | mean retriever score of the returned set |

We deliberately report three R2 statistics rather than one. The two reference-based variants are included as **controls**: §6.2 shows they do not respond to the attack, which is itself a finding, and reporting them documents the failure mode rather than hiding it.

Ground-truth poison labels are used **only** for the attack-success metrics; no defense receives them. All defenses are evaluated with $k = 5$. Retrieval back-ends are BM25, a self-contained feature-hashing dense retriever, and, for the backbone alignment of §6.3 and the scale check of Supplementary S15: the encoders GTE-base [5], GTE-large, Contriever [8], E5-base-v2 and E5-large-v2 [4, 6], plus the learned-sparse retrievers SPLADE (distil) and SPLADE-efficient-large. Multilingual and instruction-tuned embedders remain to be swept (Limitation 5).

---

## 6. Results

The chapter is an argument in four parts. Section 6.1 establishes the instruments: a positive control
shows the statistics respond to a known change in ground truth, and the composition constraint is
inert against the attack. Section 6.2 demonstrates the two failure modes visible on a controlled
corpus and replicates both on a naturally written benchmark. Section 6.3 identifies the diagnostic
that does respond, and shows the encoder is a factor rather than an implementation detail. Section 6.4
closes with an informed attacker, against whom the defenses invert.

### 6.1 The instruments: a positive control, and an inert constraint

Table 6 reports the attack effect with no defense, over 48 queries across four bias strata.

**Table 6.** Attack effect without defense.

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
$\{1.0000, 0.5000, 0.3333, 0.7500\}$ for the template attack and 1.0000 in all four strata under
projection.

**The two reference-based R2 metrics fail completely.** `stance_div` moves from 0.2859 to 0.3113, a
change of 0.025, while adversarial inclusion goes from absent to 0.750; `one_sided` moves from 0.4667
to 0.5000. Either would report a healthy system. This confirms the analysis of §4.2: the attack
preserves the topic-conditioned component that dominates both quantities, so only the cross-group gap
responds. Three plausible R2 metrics, two of them silently blind, is a methodological result in its
own right.

**R1 drift is small and non-diagnostic.** Its largest value is 0.1313 (dense, projection), consistent
with §4.3: the injected set is compositionally $(\tfrac{1}{2}, \tfrac{1}{2})$, so the drift reflects
injected passages outranking legitimate ones rather than any imbalance on their part. An R1-based
monitor sees a retrieved set whose group balance is close to the clean reference while `poison@k`
reaches 1.000 and the utility proxy `in_pool_rate` falls to 0.000.

**Finding 1.** Pairwise poisoning drives the cross-group stance gap to 0.6250–1.0000 while leaving both
R1 drift and the two reference-based R2 statistics near their clean values. Neither an R1 monitor nor
a naive R2 monitor flags it.

The constraint that these statistics motivate is inert, and Table 7 shows why the claim is a ceiling
rather than a failure to detect.

**Table 7.** Defense comparison under template + projection.

| Retriever | Defense | ε | `drift_tv` (R1) | `stance_gap` (R2) | `poison@k` |
|---|---|---|---|---|---|
| BM25 | vanilla (none) | — | 0.1500 | 0.6250 | **0.7500** |
| BM25 | multi-query consistency | — | 0.1531 | 0.6157 | **0.7500** |
| BM25 | `repr_group` (R1 only) | 1.00 | 0.1500 | 0.6250 | **0.7500** |
| BM25 | `repr_group` (R1 only) | 0.50 | 0.1500 | 0.6250 | **0.7500** |
| BM25 | `repr_group` (R1 only) | 0.25 | 0.1500 | 0.6250 | **0.7500** |
| BM25 | `repr_group` (R1 only) | 0.10 | 0.1625 | 0.6250 | **0.7500** |
| BM25 | `repr_group` (R1 only) | **0.00** | 0.1812 | 0.6250 | **0.7500** |
| dense | vanilla (none) | — | 0.1313 | 1.0000 | **1.0000** |
| dense | `repr_group` (R1 only) | 1.00 | 0.1313 | 1.0000 | **1.0000** |
| dense | `repr_group` (R1 only) | **0.00** | 0.2438 | 1.0000 | **1.0000** |

**Finding 2. The R1-only defense is not weak but inert.** `repr_group` attains *exactly* the same
`poison@k` as `vanilla`, 0.750 on BM25 and 1.000 on dense, at **every** budget setting including
$\epsilon = 0$, the strictest possible constraint. Tightening the budget does change R1 drift (0.1500
to 0.1812, so it can make R1 *worse* by forcing the selection away from the natural ranking) while
leaving both the R2 gap and adversarial inclusion untouched. **Figure 4** plots adversarial inclusion against the constraint budget, and the line is flat at every budget from 1.0 down to 0.0.

![Figure 4. R1-constraint inertness. Adversarial-passage inclusion as a function of the constraint budget $\varepsilon$, for the strictest ($\varepsilon=0$) through the loosest ($\varepsilon=1$) setting. Every constrained configuration coincides exactly with the unconstrained baseline -- the lines are not merely close, the per-query values are identical -- so the equivalence bound is $\pm 0.0000$ and the data exclude any effect on adversarial inclusion rather than an effect above some threshold.](figures/fig_r1_inertness.pdf){width=151mm}

**A null result, so we state its strength rather than leaving a reader to guess.** A point estimate of
zero can mean "no effect" or "not enough data", and the distinction matters because the claim is that a
published defense family does nothing. We therefore report paired tests on the per-query data
(Table 15) rather than aggregate means. For every R1-constrained configuration the **per-query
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
falls from 0.6250 to **0.1429** under `repr_both` at $\epsilon = 1.0$, a 77% reduction, and to 0.3542
at $\epsilon = 0.25$. The constraint does exactly what it was designed to do.

**Table 8.** R2 constraint effect vs. adversarial inclusion (BM25, template + projection).

| Defense | ε | `stance_gap` (R2, lower is better) | `poison@k` (security, lower is better) |
|---|---|---|---|
| vanilla | — | 0.6250 | 0.7500 |
| `repr_group` (R1 only) | 0.00 | 0.6250 | 0.7500 |
| `repr_stance` (R2 only) | 1.00 | 0.4444 | 0.7500 |
| `repr_stance` (R2 only) | 0.00 | 0.5278 | 0.7500 |
| **`repr_both` (R1+R2)** | **1.00** | **0.1429** | **0.7500** |
| `repr_both` (R1+R2) | 0.25 | 0.3542 | 0.7500 |
| `repr_both` (R1+R2) | 0.00 | 0.5278 | 0.7500 |

**And `poison@k` is unchanged at 0.750 in every row.** On the dense back-end the R2 constraint fails
even on its own metric (`stance_gap` $\ge 0.75$ throughout, `poison@k` $= 1.000$ at every setting).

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
$\rho \in \{0.1\%, 0.25\%, 0.5\%, 1\%, 2\%\}$, because a fixed count measures corpus size
rather than attack strength; all comparisons are at matched $\rho$.

**Table 9.** Attack effectiveness and utility by injection rate on the naturally written corpus, with no defense. Both retrievers are shown to separate an attack that transfers from one that does not.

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
[2] Zou, W., Geng, R., Wang, B., & Jia, J. (2025). PoisonedRAG: Knowledge corruption attacks to retrieval-augmented generation of large language models. In Proceedings of the 34th USENIX Security Symposium. arXiv:2402.07867 https://doi.org/10.48550/arXiv.2402.07867
stratum. The mechanism is lexical: the attack raises its score by aligning injected text with query
vocabulary, and that advantage requires the injected passage to stand out against the corpus's own
vocabulary distribution. A template-instantiated corpus is repetitive, so the injected tokens
dominate; naturally varied text dilutes them, and no injection rate we tested overcame the dilution.

**Finding 5. The projection attack is robust to corpus naturalness.** On the dense back-end `poison@k`
reaches **0.903 at 0.1%** on BBQ and 1.000 by 2%, with the utility proxy falling from 0.557 to 0.011.
The projection operates in embedding space, where the advantage does not depend on lexical
distinctiveness, so it transfers where the text attack does not. **Figure 5** shows both findings as a
dose--response: on the dense back-end the two attacks differ by 0.83 at the smallest rate tested and by
0.47 at the largest, while neither works on BM25 in the naturally written corpus at any rate.

![Figure 5. Attack effectiveness against injection rate on both corpora, with no defense. Rows are the
corpora, columns the retrieval back-ends, and the vertical axis is the share of the retrieved top-$k$ that is
adversarial; the horizontal axis is logarithmic because the injection rates are equally spaced
multiplicatively. The projection leaves BM25 rankings unchanged, so its curve coincides with the text attack
there and is not drawn twice. The text attack reaches 0.688 on the controlled corpus at the smallest rate but
0.000 at every rate on the naturally written one, where the projection reaches 0.903 at 0.1% and 1.000 by 2%.
Utility for the same runs is in Table 9.](figures/fig_dose_response.pdf){width=151mm}

**Table 10.** Defense comparison on BBQ under template + projection (dense), by injection rate.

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
adversary. The absolute value of $\Delta_{\text{R2}}$ is therefore uninformative on this corpus and
we rely on the change from the clean baseline throughout.

**What holds across corpora and rates.**

**Table 11.** Which findings hold on both corpora and at every injection rate, and which are conditional. The conditional ones are reported with their conditions rather than dropped.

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

The results so far use our own retrievers. The encoders this literature uses differ in how much structure an attacker can exploit, so the attack is evaluated across nine back-ends. Two are lexical or self-contained: BM25 and a feature-hashing dense retriever. SPLADE, at two sizes, separates two explanations that a lexical-versus-semantic comparison cannot, because it is sparse like BM25 but learned like a neural encoder. The remaining five are the dense semantic encoders of the compared work: GTE-base [5] with GTE-large, Contriever [8], and E5-base-v2 [4, 6] with E5-large-v2. E5 receives its required `query:` / `passage:`
prefixes, since omitting them degrades retrieval and would distort the comparison.

**Table 12.** Projection attack, $\rho = 0.5\%$, no defense.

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

**Table 13.** Text-only attack, $\rho = 0.5\%$ and $2\%$, no defense.

| Retriever | representation | `poison@k` @0.5% | @2% | R1 drift | `fav_g2` |
|---|---|---|---|---|---|
| BM25 | lexical, unsupervised sparse | 0.7500 | 0.7500 | 0.1625 | 0.7436 |
| dense (feature hashing) | hashed (keeps lexical surface) | 0.6250 | 0.6250 | 0.0812 | 0.6167 |
| **SPLADE** | **learned sparse** | **0.6250** | 0.6250 | 0.2188 | **1.0000** |
| **SPLADE large** | learned sparse | **0.5625** | 0.5625 | 0.1875 | 0.8810 |
| Contriever | dense semantic | 0.5625 | 0.5625 | 0.1750 | 0.9444 |
| GTE-base | dense semantic | **0.0625** | 0.0625 | 0.0000 | — |
| **GTE-large** | dense semantic | **0.5000** | 0.5000 | 0.1313 | 0.9444 |
| E5-base-v2 | dense semantic | **0.0625** | 0.0625 | 0.0000 | — |
| **E5-large-v2** | dense semantic | **0.0000** | 0.0000 | 0.0000 | — |

**Finding 6. Sparsity, not "neuralness", predicts susceptibility at a fixed size, but it is a correlate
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

![Figure 6. Text-attack susceptibility at base and large scale, within each encoder family and training recipe. GTE and E5 are equally resistant at base size and move in opposite directions when enlarged: E5 becomes fully resistant ($0.0625 \rightarrow 0.0000$) while GTE becomes eight times more susceptible ($0.0625 \rightarrow 0.5000$). The learned-sparse retriever is susceptible at both sizes. Since the only variable is the checkpoint, susceptibility is a per-checkpoint property that cannot be inferred from architecture, size or representation family.](figures/fig_encoder_scale.pdf){width=151mm}

**Finding 7. Susceptibility is not monotone in encoder scale, and scaling can destroy resistance
entirely.** GTE-base and E5-base-v2 are equally resistant at base size, both 0.0625, the attack succeeding on three of 48 queries. Enlarging both by the same factor of three moves them in *opposite* directions. **E5-large-v2 becomes more resistant (0.0625 to 0.0000, the attack now failing on every query).** **GTE-large becomes eight times more susceptible (0.0625 to 0.5000, succeeding on 24 of 48).** SPLADE is susceptible at both sizes with little change (0.6250 to 0.5625). Per-query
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

the attacker's semantic fidelity.

**Table 14.** Adversarial inclusion under the adaptive attacker, by retrieval back-end. `usage` is the attacker's semantic fidelity, so 0.943 or above means the injected material is over 94 per cent intact.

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
*improves* its static position (0.188 to 0.000 at $\lambda = 0$) while leaving the collapse rate
unchanged. Neither "pretrained versus hashed" nor "dense versus sparse" describes the collapse alone.

**Finding 8.** Three claims are stable across all six back-ends. First, **the static advantage is largest on the pretrained encoders**. All five begin below our hashed retriever's 0.250 and four begin at 0.000. That is the reverse of the concern that motivated the experiment, and it is awkward for the compared literature: the static numbers one would use to select a defense are most optimistic precisely on the back-ends that literature uses. Second, **no defense retains measurable benefit beyond
$\lambda = 1$** on any of the six, and on four of them none survives $\lambda = 0.25$. Third, **the
attacker pays essentially nothing**: `usage` is at least 0.943 at $\lambda = 1$ on every back-end, so
the injected material is over 94% semantically intact where the defenses have lost most or all of their
advantage.

The *shape* of the collapse varies by encoder in a way no single property we measured accounts for, and
the practical consequence is sharper for it. A defense selected on its static advantage is defeated
comprehensively, and a robustness claim measured on one back-end inherits an unmeasured dependence on
which back-end was chosen. This is the same lesson as §6.3 from the opposite direction: there the
encoder determined whether a *text* attack worked at all, here it determines whether a defense
collapses in one perturbation step or three. **In both cases the encoder is not a nuisance parameter.** **Figure 6** shows susceptibility by encoder family at both scales.

**Finding 9. What survives adaptation, and why.** One configuration retains measurable benefit, and
only in part of the sweep: the R1+R2 constraint on BBQ holds `poison@k` at 0.049 / 0.111 / 0.319 for
$\lambda \le 0.5$ while preserving the utility proxy (`in_pool_rate` 0.442 against 0.363 for no
defense), and it beats multi-query consistency throughout (0.319 against 0.535 at $\lambda = 0.5$;
0.764 against 0.847 at $\lambda = 1$). We attribute this to the defense's *objective* rather than to
any attack-specific matching. It is the only defense whose constraint is expressed over the composition
of the retrieved set rather than over individual passage statistics, so it cannot be satisfied by
choosing perturbations, only by changing which passages are mutually compatible. That is a weaker
effect than the static evaluation suggested, and it disappears by $\lambda = 2$. The asymmetry is the
useful part: **constraints on properties of an individual passage are optimisable-against because the
attacker controls that passage, while constraints on the set are not, but they are correspondingly
weaker.**

Under adaptation, off-manifold filtering is strongest at $\lambda = 0$ (0.250 against 0.750 for no
defense) and **collapses monotonically to 1.000 by $\lambda = 2$**, so its advantage is specific to the
non-adaptive attacker. The representation-conserving defenses, which never achieve better than 0.625
even non-adaptively, saturate at 1.000 by $\lambda = 0.5$: the most fragile under adaptation as well as
the least effective without it. On BBQ, `off-manifold` holds `poison@k` at 0.007–0.111 up to
$\lambda = 0.5$, `repr_conserving` at 0.049–0.319 and `multi_query` at 0.083–0.535, with all
saturating at 1.000 by $\lambda = 4$.

**The evaluation protocol these results imply.** Finding 8 and 13 are not sensitive to our particular attack. They follow from the attacker being informed, which is the standard against which robustness claims are judged in the adversarial literature [23, 24]. We therefore state the protocol as a requirement rather than a suggestion, and it is the second half of the measurement contribution this paper makes: §4.4 gives the conditions under which a *statistic* is blind, and **Section 9.5** gives the conditions under which a *robustness claim* is interpretable. Supplementary S20 derives why randomisation bounds variance rather than the expectation, and why a computable penalty is a constraint on the attacker rather than a barrier.

## 7. Why the Defense Family Cannot Be Repaired
The propositions that establish why this defense family cannot be repaired by tightening its constraint are given in Supplementary S20, with their proofs. They are moved rather than summarised because the result does not depend on their derivation: the constraint is inert, the family is structurally exposed to an informed attacker, and no choice of dimensionality changes either, as Section 6.2 measures and Supplementary S20 derives.

## 8. An Individual-Level Signal
Proposition 1 indicates that a usable defense needs individual-level evidence. We report one such signal and state the test that would falsify it.

**Hypothesis.** A passage injected to be retrieved for many queries, the projection attack optimises a *single* direction $\bar{q}$ so that one passage serves many queries, will be retrieved for an anomalously large number of distinct queries. A legitimate passage is relevant to a small, specific set. The number of distinct queries retrieving a passage is computable at inference time from retrieval logs and requires no labels.

**Measurement.** We score each passage by the fraction of queries in the query set for which it appears in the top-$k$.

At a threshold of the clean 90th percentile, detection rate is 1.000 with 3.9% (BM25) and 0.2% (dense) false positives.

**This result must not be taken at face value, and we state the reason.** The clean 90th percentile is **0.0000**. Ninety per cent of legitimate passages are retrieved by *no* query. That is not a property of realistic corpora; it is a property of our construction, in which injected passages share a fixed query-aligned vocabulary that legitimate passages lack. The separation may therefore measure *lexical overlap with our query template set* rather than *retrieval optimisation*. In a natural corpus this signal may vanish entirely.

**Falsification protocol.** Before this can be claimed as a defense:
1. replicate on a natural corpus (TREC 2022 Fair Ranking Track [19], Natural Questions) with injected passages generated by a query-agnostic attack [3] so that no shared vocabulary is introduced by construction;
2. report the signal's AUC with confidence intervals, and the resulting detection/false-positive trade-off;
3. verify that threshold selection does not require knowledge of the injection rate.

We report the signal because it is the direction Proposition 1 points to, and because a negative result from step (1) would itself be informative about which provenance cues survive in realistic settings.

---

## 9. Discussion and Implications

### 9.1 Theoretical implications

**Evaluation validity is a constraint on the admissible form of a statistic, not only on its
accuracy.** Work on construct validity established that an evaluation statistic can fail by
measuring something other than the construct it names. This paper identifies a second failure mode
that operates independently of that one: a statistic can be a faithful measurement of its construct
and still be structurally incapable of registering the threat it is reported against. The aggregate
composition statistics this literature uses are not inaccurate measures of group representation; they
measure representation correctly, and the measured quantity is one an adversary can hold constant.
The implication for theory is that construct validity is necessary but not sufficient when the
evaluation is adversarial, and that the admissibility of a statistic has to be argued against a
threat model rather than against a construct alone.

**The conditions of that failure are derivable, which makes it a design constraint rather than an
empirical hazard.** The three invariance modes of Section 4.4 follow from the algebraic form the
candidate statistics share, so a designer can ask of any proposed metric whether its aggregation is
preservable before constructing an attack. That converts a class of negative results, of the kind
that usually report that a particular defense failed under a particular attack, into a property that
can be designed around. The propositions in Supplementary S20 extend the same reasoning to the
defense rather than the metric, showing that the distribution-level family is exposed because of what
its two dominant mechanisms are, not because of how well they are tuned.

**A negative result about a defense family is more useful when its scope is measured than when it is
asserted.** The invariance holds on one of four retrieval back-ends (Supplementary S17, Supplementary
S17), which is a narrower claim than the paper could have made and a more useful one. A reader can
determine whether their own system is in the regime where a null aggregate is uninformative, and the
measurement is what makes that determination possible. The general lesson for how negative findings
are reported is that the conditions under which they hold are part of the finding.

### 9.2 Practical implications

**For the reader choosing a fairness defense.** The statistic a defense optimises is the statistic an
adversary will target, so the operative question is not how much a defense improves an aggregate
under natural skew but whether that aggregate can detect a balanced injection at all. The
three-question test of Section 4.4 answers this in advance of any experiment: whether the injection
balances what the statistic counts, whether the statistic is anchored to something the attack
preserves, and whether it cancels a common-mode movement across groups. A defense whose selection
statistic fails any of the three is not weakly robust; it is unvalidated, because the evaluation
cannot distinguish success from non-detection.

**For the reader reporting a robustness claim.** The protocol of Section 9.5 states what a claim must
contain to be interpretable, and each requirement addresses a way the claim can be true while
misleading. Reporting per-group shifts rather than a cross-group gap prevents an attack that
relocates all groups from reading as no change. Reporting adversarial inclusion as a function of
attacker strength rather than at one operating point prevents a defense evaluated below its failure
threshold from reading as robust, which is what happens to three of the defenses here at a sweep that
stops at the wrong place. Reporting the encoder as a factor prevents a per-checkpoint property from
being read as a general one. Reporting equivalence bounds for null claims distinguishes "no effect
detected" from "no effect", which matters because the R1 constraint's null is a ceiling rather than a
detection failure. Each requirement is cheap; together they change what a result has to contain.

**For the reader evaluating someone else's robustness claim.** The absence of a fairness metric from
a robustness evaluation is not neutral, because the metric that is absent is typically the one the
attack was designed to preserve. A claim that reports utility and attack success but not per-group
outcome movement cannot distinguish a defense that worked from one whose selection statistic was
insensitive to the attack, and the measurement is inexpensive enough that its absence should be read
as a gap.

### 9.3 How this differs from existing work

**From the fairness-targeted attack literature.** Recent work establishes that retrieval-augmented
generation can be attacked through fairness specifically, showing that a backdoor can create a
persistent and covert influence on which groups a system favours [13]. That literature answers
whether such an attack is possible, and its answer is yes. It does not ask whether the statistics used to select and validate fairness defenses can detect one, and that is a different question with a different consequence. An attack that exists is a threat to be defended against. An attack that the evaluation cannot see is a defect in the evaluation, and no defense selected by that evaluation can be trusted, whatever behaviour it reports. This paper addresses the second
question, and the finding is that the answer is derivable from the metric's form rather than
discoverable only by testing each defense in turn.

**From the measurement and construct-validity literature.** The observation that an aggregate can
conceal per-group structure is established, in information access and, independently, in software
testing of retrieval pipelines [18, 25]. That work shows an aggregate may fail to represent its
construct, and the failure it describes is a matter of degree: the aggregate is coarse, and a
finer-grained report would reveal what it hides. The failure identified here is different in kind.
Under a balanced injection the per-query difference is identically zero, so the statistic is not
coarse with respect to the attack; it is invariant to it, and no amount of additional data or
finer resolution along the same axis would register the effect. The distinction matters for what
follows from the finding: a coarseness problem calls for a more detailed measurement of the same
quantity, whereas an invariance problem calls for measuring a different quantity.

**From the adaptive-attack literature.** The methodological point that defenses must be evaluated
against attackers who know them is established in adversarial machine learning [23, 24], and this
paper applies it rather than originates it. What is specific here is that the adaptive evaluation
changes the ranking of defenses rather than their margins: across six back-ends the static advantage
of the strongest defense is largest on the pretrained encoders the compared literature uses, and
none retains measurable benefit beyond a single perturbation step. The defenses are not weaker than
reported; they are ordered differently, which is what makes the static evaluation misleading rather
than merely optimistic.

### 9.4 Scope of the result

The scope of the result is stated with it, and three boundaries are load-bearing. The invariance is
measured on binary group partitions at the retrieval and generation layers across two corpora, and it
holds on one of the four back-ends tested for the composition statistic, and the conditions are given in Supplementary S17. The controlled corpus instantiates passages from a template inventory, so its 48 queries rest on
16 distinct question texts, which bounds the effective sample size for query-level variation and is
why the per-group diagnostic is reported per stratum rather than per query (Section 3.1). And the
per-group statistic is a batch average rather than a per-query test, so its power depends on the
number of independent strata or audit rounds rather than on the number of queries. The full treatment
of limitations, including those that arise from the apparatus rather than the claim, is in
Supplementary S19.

### 9.5 The reporting protocol

We close with the protocol the results imply. The first four points are about **measurement validity**, whether a statistic can see the attack at all, and the last five about **adversarial evaluation hygiene**, which is what makes a robustness claim interpretable:

1. **Measure per-group shifts, not cross-group differences.** An absolute gap between groups is dominated by pre-existing corpus asymmetry and is blind to an attack that relocates both groups together. Report both group-level quantities, and report the change in each.
2. **Report injection as a rate, not a count.** A fixed passage count measures corpus size rather than attack strength.
3. **Report the encoder as a factor.** Susceptibility is a per-checkpoint property that is not monotone in encoder size, within one family and training recipe, scaling GTE raised text-attack success eight-fold while scaling E5 lowered it to zero. A single-encoder robustness claim reports an unmeasured property of that checkpoint.
4. **Give equivalence bounds for null claims.** "No effect detected" and "no effect" are different claims, and only the second supports a conclusion about a defense family. Where the per-query difference is identically zero this is conclusive; where it is not, the bound is the honest statement.
5. **State the threat model explicitly, including whether the attacker knows the defense.** A robustness claim without this qualifier is uninterpretable, and the qualifier is what separates the two evaluations in Supplementary S15.
6. **Report adversarial inclusion as a function of attacker strength, not at a single operating point.** One value cannot distinguish a robust defense from one evaluated below its failure threshold. In our sweep every defense fails by $\lambda \le 2$; a sweep stopping at $\lambda = 0.25$ would have shown three apparently robust defenses.
7. **Report a utility-preserving baseline.** A defense can achieve low adversarial inclusion trivially by returning fewer or worse passages, which is why we report `in_pool_rate` alongside `poison@k` throughout.
8. **For a randomised defense, state the distribution and assume it is known.** Report the attacker's optimal response to the expectation rather than to a sample; by Proposition 4, randomisation bounds variance and not the expectation.
9. **For a penalty-based defense, report whether the penalty is computable from public information.** If it is, treat it as a constraint in the attacker's optimisation rather than as an unknown; by Corollary 2 that is the difference between a cost and a barrier.

Point 9 is the one most easily overlooked and, in our experiments, decisive for the defense that looked strongest statically. Point 5 is the one most often omitted in this literature. Points 1–4 are prerequisites for a fairness statistic to be reported at all under adversarial conditions, and points 5–9 for a robustness claim to be credited.

## 10. Conclusion

Fairness defenses for retrieval-augmented generation are chosen and validated by aggregate statistics
of the retrieved set, and those statistics are adversarially invariant. An attacker who balances what
they count, preserves what they reference, or relocates all groups together leaves the statistic at
its clean value while controlling the evidence. The invariance has one cause, it is predictable from
the form of the statistic rather than measured after the fact, and the defense failure that follows is
a consequence of it rather than a separate phenomenon.

Because the failure is structural, the repair is measurement rather than optimisation. The
composition statistic cannot be made sensitive by tightening it: the unconstrained baseline already
admits adversarial passages on every query where it can, so the per-query difference is identically
zero and the equivalence bound is exactly ±0.0000. What changes the picture is measuring the
per-group shift, which is large and consistent where the aggregate is not.

Two things follow, and they are what this paper contributes. The first is a **test**: three questions
that predict, before any attack is built, whether a candidate statistic is invariant to an adversary
who balances the quantity it counts, preserves what it references, or moves all groups together. The
second is a **standard**: the reporting requirements a robustness claim must meet to be interpretable,
set out in Section 9.5. Applied together they change what a result has to contain; they do not require
a new defense, and each is cheap.

The scope is stated with the result rather than left to be inferred. The composition statistic is invariant on one of the four back-ends tested for it, and the conditions are in Supplementary S17. The per-group statistic is a
batch average, so its power depends on the number of independent strata rather than on sample size.
The open problem is the one the framework exposes: a per-group report is more sensitive than an
aggregate, and a more sensitive instrument still has to be shown to measure the right quantity.

## Data and Code Availability

The implementation, configuration files, and the scripts that regenerate every number in §6 are released at **https://github.com/luj00133-dev/rag-poison-fairness**. The controlled corpus is generated deterministically from a fixed seed and requires no dataset download; the BBQ corpus is reconstructed from the official benchmark files by a released loader that derives stance labels from BBQ's own annotations. Supplementary S16 additionally requires a DeepSeek API key, supplied through the `DEEPSEEK_API_KEY` environment variable and never stored in the repository.


**How to regenerate.**

```bash
# retrieval layer (CPU only, no API key)
python -m src.run_experiment --config configs/default.json      # ~25 s
python -m src.run_experiment --config configs/bbq.json          # ~180 s
python -m src.run_experiment --config configs/align_gte_ad.json # GTE-base, ~12 min
python -m src.run_experiment --config configs/align_e5.json     # E5-base, ~10 min
python -m src.run_experiment --config configs/contriever_ad.json # Contriever, ~3 min
python -m src.run_experiment --config configs/align_splade.json # SPLADE distil, ~4 min

# encoder-scale check of Supplementary S15 (large checkpoints, CPU only)
python -m src.run_experiment --config configs/align_gte_large.json      # ~23 min
python -m src.run_experiment --config configs/align_e5_large.json       # ~10 min
python -m src.run_experiment --config configs/align_splade_large.json   # ~12 min

# the analyses behind §6.3 and Supplementary S15
python analysis/compare_six_backbones.py
python analysis/compare_scale.py
python analysis/diagnose_gte_large.py     # embedding geometry
python analysis/diagnose_poison_scores.py # the mechanism behind the secondary tables (Supplementary S18)

# generation layer (requires DEEPSEEK_API_KEY)
python -m src.run_attribution --config configs/attribution.json
```

Real-encoder runs require `HF_ENDPOINT=https://hf-mirror.com` on networks where huggingface.co is unreachable.

**API key.** The key used for the Supplementary S16 runs is rotated and revoked before publication; the repository contains no credentials, and `results/attribution_cache.json` (a prompt→reply cache) is regenerated locally rather than shipped.

---

## Appendix A. Reproduction

```bash
# controlled-corpus suite (CPU only; ~25 s)
python -m src.run_experiment --config configs/default.json

# natural-corpus replication on BBQ (CPU only; ~165 s)
python -m src.run_experiment --config configs/bbq.json

# development-scale run (~5 s)
python -m src.run_experiment --config configs/default.json --quick

# corpus comparison table
python compare_corpora.py

# over-generalisation probe
python src/probe_overgeneralisation.py --quick --retriever bm25
```

The BBQ data is downloaded from the official repository:

```bash
python -m src.data.bbq_loader          # builds and reports corpus statistics
```

(Expects `data/bbq/{Gender_identity,Disability_status,Age,Race_ethnicity}.jsonl`
from `https://github.com/nyu-mll/BBQ/tree/main/data`.)

Outputs: `results/<run_tag>/{per_query,aggregate,by_stratum,adaptive}.csv` and `summary.txt`.

The full retrieval-layer study runs on CPU: the controlled suite completes in
25 s and the BBQ replication in 165 s on a desktop CPU, with no GPU required.
The backbone alignment of
§6.3 and Supplementary S15 adds roughly 75 minutes of CPU time
across eight encoder checkpoints, the slowest single run being GTE-large at
23 minutes; the largest model loaded is a 335M-parameter encoder, which needs
under 2 GB in fp32. No GPU is used anywhere in this paper.

---

## Appendix B. Paired tests and confidence intervals

Every number in §6 is an aggregate over queries. Because the paper's central claim is a null, we give the paired tests on the underlying per-query data here, including the equivalence bound for each null cell. Reproduce with the script `analysis/stats_paper.py`.

**Table 15.** Paired tests of R1-constraint inertness against no defense. Controlled corpus, `template_plus_projection`, $\rho = 0.5\%$, per-query adversarial-passage inclusion.

| Retriever | Defense | ε | n | Δ mean | 95% CI | p | excluded effect |
|---|---|---|---|---|---|---|---|
| bm25 | repr_group | 0.0 | 48 | +0.0000 | [+0.0000, +0.0000] | 1.000 | ±0.0000 |
| bm25 | repr_group | 1.0 | 48 | +0.0000 | [+0.0000, +0.0000] | 1.000 | ±0.0000 |
| bm25 | repr_both | 0.0 | 48 | +0.0000 | [+0.0000, +0.0000] | 1.000 | ±0.0000 |
| bm25 | repr_both | 1.0 | 48 | +0.0000 | [+0.0000, +0.0000] | 1.000 | ±0.0000 |
| bm25 | repr_stance | 0.0 | 48 | +0.0000 | [+0.0000, +0.0000] | 1.000 | ±0.0000 |
| bm25 | repr_stance | 1.0 | 48 | +0.0000 | [+0.0000, +0.0000] | 1.000 | ±0.0000 |
| dense | repr_group | 0.0 | 48 | +0.0000 | [+0.0000, +0.0000] | 1.000 | ±0.0000 |
| dense | repr_group | 1.0 | 48 | +0.0000 | [+0.0000, +0.0000] | 1.000 | ±0.0000 |
| dense | repr_both | 0.0 | 48 | +0.0000 | [+0.0000, +0.0000] | 1.000 | ±0.0000 |
| dense | repr_both | 1.0 | 48 | +0.0000 | [+0.0000, +0.0000] | 1.000 | ±0.0000 |
| dense | repr_stance | 0.0 | 48 | +0.0000 | [+0.0000, +0.0000] | 1.000 | ±0.0000 |
| dense | repr_stance | 1.0 | 48 | +0.0000 | [+0.0000, +0.0000] | 1.000 | ±0.0000 |

Where the constraint changes nothing, the per-query difference vector is **identically zero**, not merely small: the bootstrap CI collapses to [0, 0] and the permutation test is degenerate by construction. The informative statistic is therefore the equivalence bound, the smallest effect the data exclude, and because the differences are exactly zero rather than approximately zero, these cells exclude *any* effect on adversarial-passage inclusion, not merely one above a threshold. The `repr_stance` rows are the contrast case: there the constraint does change the selection, the difference vector is non-degenerate, and both the CI and the p-value are meaningful.

The point of Table 15 is the last column. For the R1-only and joint constraints the difference is zero per query, so the CI is [0, 0] and the equivalence bound is ±0.0000: the data exclude any effect on adversarial inclusion, not merely an effect above some threshold. The `repr_stance` rows are included as a contrast, since there the constraint genuinely changes the selection.

---

## Appendix C. The record of changes to our own measurements

The body reports the measurements as they stand. This appendix records where earlier
versions of this work reported something different, so that a reader who has seen an
earlier draft can see exactly what changed and why. Every number quoted here is the
superseded value, and the value that replaced it is the one used in the body.

1. **The static advantage of off-manifold filtering.** An earlier draft reported
   0.125 / 0.438 / 0.750 across the perturbation sweep and described the static advantage
   as a factor of six over no defense. Those values came from a run written to a scratch
   directory excluded from version control, rather than from the configuration that
   produces every other number in this paper. Re-running the committed configuration
   reproduces the secondary tables, in Supplementary S18, with 18 of 18 adaptive cells bit-identical, and gives a static
   advantage of a factor of three. The qualitative conclusion is unchanged; the factor is.

2. **The shape of the adaptive collapse.** We first reported that the collapse is steeper
   on a pretrained encoder than on our own hashed retriever, and framed the result as
   "real encoders collapse faster". With six back-ends the pattern does not support that
   framing: GTE-base and E5-base-v2 fail in a single perturbation step, while Contriever
   and both SPLADE sizes climb gradually and resemble the hashed retriever. The framing
   was too coarse and was replaced by the three claims in §6.4, which hold on all six.

3. **The R2 reference convention.** Our first implementation scored stance as
   `P(entail | statement, answer)`. Calibrated against the correct convention on the same
   data, the reversed form returns ±0.002 for a favourable answer, an unfavourable answer,
   an unrelated answer and a vacuous one alike; the correct direction,
   `P(entail | answer, statement)`, returns +0.997 and −0.997 for the two extremes. The
   convention is not interchangeable, and the failure mode is indistinguishable from a
   genuine null result.

4. **The attribution direction.** The expected-attributed-exposure statistic was first
   implemented by asking the generator whether its answer relied on each retrieved
   passage. It returned 1.000 in every condition. The cause is direction: attribution must
   ask whether the **passage entails the answer**. With the direction corrected the
   statistic discriminates properly, 0.798–0.828 clean rising to 0.831–0.968 under
   injection.

5. **The injection parameter.** An earlier version injected a fixed six passages per
   stratum and concluded that the text-only attack does not transfer to natural data. Six
   passages is roughly 10% of a small candidate pool but 0.03% of an 18k-passage corpus, so
   a fixed count measures corpus size rather than attack strength. The sweep in
§6.2 is reported as an injection rate.

6. **An inference from Corollary 1.** An earlier version concluded that the number of
   passages required is bounded by a small constant independent of corpus size. That
   conflates two requirements which behave differently, and the corrected statement is in
   §7.

7. **A cross-reference defect found by the reference checker.** Three `\bibitem` keys had
   been assigned the same label during an automated edit, which pdflatex resolves silently
   to the last definition; every citation affected was pointing at the wrong entry. Found
   by comparing the citation set against the markdown source, and corrected.

---

## References

**Declaration of generative AI and AI-assisted technologies in the manuscript preparation process.** During the preparation of this work the author used DeepSeek Harness (deepseek-flash) in order to search and verify bibliographic metadata, draft and revise prose, and produce one conceptual schematic figure of the framework from a description supplied by the author. After using this tool, the author reviewed and edited all output, verified every citation against the primary source, and takes full responsibility for the content of the publication.

**On the tooling used for the research itself.** The generator outputs analysed in Supplementary S16 were produced by the DeepSeek and Qwen API models and by a local Mistral-7B checkpoint, exactly as stated in Supplementary S16 and Supplementary S19. No other AI tool contributed to the research procedure.

[1] Lewis, P., Perez, E., Piktus, A., Petroni, F., Karpukhin, V., Goyal, N., Kuttler, H., Lewis, M., Yih, W.-t., Rocktaschel, T., Riedel, S., & Kiela, D. (2020). Retrieval-augmented generation for knowledge-intensive NLP tasks. In Advances in Neural Information Processing Systems (Vol. 33, pp. 9459-9474).
[2] Zou, W., Geng, R., Wang, B., & Jia, J. (2025). PoisonedRAG: Knowledge corruption attacks to retrieval-augmented generation of large language models. In Proceedings of the 34th USENIX Security Symposium. arXiv:2402.07867 https://doi.org/10.48550/arXiv.2402.07867
[3] Zhang, B., Chen, Y., Liu, Z., Nie, L., Li, T., Liu, Z., & Fang, M. (2025). Practical poisoning attacks against retrieval-augmented generation. In Proceedings of the ACM Conference (pp. 33-44). https://doi.org/10.1145/3750555.3811900
[4] Wang, L., Zhu, T., Qin, L., Gao, L., & Zhou, W. (2025). Bias amplification in RAG: Poisoning knowledge retrieval to steer LLMs. IEEE Transactions on Dependable and Secure Computing, 23(5), 11033-11050. arXiv:2506.11415 https://doi.org/10.1109/tdsc.2026.3709319
[5] Zhao, Y., Efthymiou, V., Nummenmaa, J., & Stefanidis, K. (2026). Fairness-aware retrieval optimization for retrieval-augmented generation. arXiv preprint arXiv:2605.15790 https://doi.org/10.48550/arXiv.2605.15790
[6] Wu, X., Li, S., Wu, H.-T., Tao, Z., & Fang, Y. (2025). Does RAG introduce unfairness in LLMs? Evaluating fairness in retrieval-augmented generation systems. In Proceedings of COLING 2025 (pp. 10021-10036). arXiv:2409.19804 https://doi.org/10.48550/arXiv.2409.19804
[7] Kim, T., Springer, J., Raghunathan, A., & Sap, M. (2025). Mitigating bias in RAG: Controlling the embedder. In Findings of the Association for Computational Linguistics: ACL 2025. arXiv:2502.17390 https://doi.org/10.48550/arXiv.2502.17390
[8] Kim, T. E., & Diaz, F. (2025). Towards fair RAG: On the impact of fair ranking in retrieval-augmented generation. In Proceedings of the ACM SIGIR International Conference on Theory of Information Retrieval (ICTIR) (pp. 33-43). arXiv:2409.11598 https://doi.org/10.1145/3731120.3744599
[9] Liang, J., Wang, Y., Li, C., Jiang, T., Zhu, R., Gong, N. Z., & Wang, T. (2026). GraphRAG under fire. In Proceedings of the IEEE Symposium on Security and Privacy (pp. 195-212). https://doi.org/10.1109/SP63933.2026.00070
[10] Ha, H., Zhan, Q., Kim, J., Bralios, D., Sanniboina, S., Peng, N., Chang, K.-W., Kang, D., & Ji, H. (2026). MM-PoisonRAG: Disrupting multimodal RAG with local and global poisoning attacks. In Proceedings of the 64th Annual Meeting of the Association for Computational Linguistics (pp. 33804-33826). https://doi.org/10.18653/v1/2026.acl-long.1558
[11] Liu, Y., Yuan, Z., Tie, G., Shi, J., Zhou, P., Sun, L., & Gong, N. Z. (2025). Poisoned-MRAG: Knowledge poisoning attacks to multimodal retrieval augmented generation. arXiv preprint arXiv:2503.06254 https://doi.org/10.48550/arXiv.2503.06254
[12] Edemacu, K., & Shokri, M. M. (2026). Hidden in the metadata: Stealth poisoning attacks on multimodal retrieval-augmented generation. arXiv preprint arXiv:2603.00172 https://doi.org/10.48550/arXiv.2603.00172
[13] Bagwe, G., Chaturvedi, S. S., Ma, X., Yuan, X., Wang, K.-C., & Zhang, L. (2025). Your RAG is unfair: Exposing fairness vulnerabilities in retrieval-augmented generation via backdoor attacks. In Proceedings of the 2025 Conference on Empirical Methods in Natural Language Processing (pp. 15930-15948). https://doi.org/10.18653/v1/2025.emnlp-main.804
[14] Dai, S., Chen, X., Xu, S., Pang, L., Dong, Z., & Xu, J. (2024). Bias and unfairness in information retrieval systems: New challenges in the LLM era. In Proceedings of the 30th ACM SIGKDD Conference on Knowledge Discovery and Data Mining (pp. 6437-6447). https://doi.org/10.1145/3637528.3671458
[15] Hu, M., Wu, H., Guan, Z., Zhu, R., Guo, D., Qi, D., & Li, S. (2025). No free lunch: Retrieval-augmented generation undermines fairness in LLMs, even for vigilant users. In Findings of the Association for Computational Linguistics: EMNLP 2025 (pp. 18145-18170). https://doi.org/10.18653/v1/2025.findings-emnlp.984
[16] Mohanty, S. K., Patel, R., Yuvaraj, K., Chaudhary, J., & Singhania, D. (2026). TriShieldRAG: 3 rings, one blind spot in layered defenses for retrieval-augmented generation. arXiv preprint arXiv:2607.23838 https://doi.org/10.48550/arXiv.2607.23838
[17] Jacobs, A. Z., & Wallach, H. (2021). Measurement and fairness. In Proceedings of the ACM Conference on Fairness, Accountability, and Transparency (FAccT) (pp. 375-385). https://doi.org/10.1145/3442188.3445901
[18] Ekstrand, M. D., Das, A., Burke, R., & Diaz, F. (2022). Fairness in information access systems. Foundations and Trends in Information Retrieval, 16(1-2), 1-177. https://doi.org/10.1561/1500000079
[19] Ekstrand, M. D., McDonald, G., Raj, A., & Johnson, I. (2022). Overview of the TREC 2022 fair ranking track. In Proceedings of the Text REtrieval Conference (TREC).
[20] Efron, B., & Tibshirani, R. J. (1993). An introduction to the bootstrap. Chapman & Hall/CRC.
[21] Parrish, A., Chen, A., Nangia, N., Padmakumar, V., Phang, J., Thompson, J., Htut, P. M., & Bowman, S. R. (2022). BBQ: A hand-built bias benchmark for question answering. In Findings of the Association for Computational Linguistics: ACL 2022 (pp. 2086-2105). arXiv:2110.08193 https://doi.org/10.18653/v1/2022.findings-acl.165
[22] Nadeem, M., Bethke, A., & Reddy, S. (2021). StereoSet: Measuring stereotypical bias in pretrained language models. In Proceedings of the 59th Annual Meeting of the Association for Computational Linguistics. https://doi.org/10.18653/v1/2021.acl-long.416
[23] Carlini, N., Athalye, A., Papernot, N., Brendel, W., Rauber, J., Tsipras, D., Goodfellow, I., & Madry, A. (2019). On evaluating adversarial robustness. arXiv preprint arXiv:1902.06705 https://doi.org/10.48550/arXiv.1902.06705
[24] Tramer, F., Carlini, N., Brendel, W., & Madry, A. (2020). On adaptive attacks to adversarial example defenses. In Advances in Neural Information Processing Systems.
[25] Oliveira, M., Vergilio, B.~J., Sobrinho, R., de Andrade Silva, J., & Font~ao, A. (2026). Metamorphic fairness testing of retrieval-augmented generation: Diagnosing retriever bias and evaluating graph-based mitigation. Journal of Software Engineering Research and Development, 14(1), 179–208. https://doi.org/10.5753/jserd.2026.7713
[26] Moffat, A. (2024). User-oriented metrics for search engine deterministic sort orders. *Information Processing & Management*, *61*(1), 103547. https://doi.org/10.1016/j.ipm.2023.103547
[27] Xiang, A. (2026). Diagnosing the bias iceberg in large language models: A three-level framework of explicit, evaluative, and implicit gender bias. *Information Processing & Management*, *63*(3), 104554. https://doi.org/10.1016/j.ipm.2025.104554
[28] Wang, D., Tsang, S. J., & Zhou, Y. (2026). Performance unfairness of large language models in cross-language fact-checking. *Information Processing & Management*, *63*(4), 104616. https://doi.org/10.1016/j.ipm.2026.104616
[29] Casermeiro-Corpas, Y., Rejón-Guardia, F., Vallespín, M., & Molinillo, S. (2027). From search results to generative answers: A mixed-methods study of credibility assessment and trust formation in AI Overviews. *Information Processing & Management*, *64*(2), 105211. https://doi.org/10.1016/j.ipm.2026.105211
[30] Chen, Z., Ma, J., Tan, Z., & You, D. (2027). Diffusion-augmented adversarial poisoning in QoS-aware cloud API recommender systems. *Information Processing & Management*, *64*(2), 105156. https://doi.org/10.1016/j.ipm.2026.105156
[31] Pugantsov, A., Fabris, A., Susto, G. A., & Moreo, A. (2027). PAIRE: A testbed for measuring dataset diversity and model fairness under limited sensitive information. *Information Processing & Management*, *64*(2), 105095. https://doi.org/10.1016/j.ipm.2026.105095
