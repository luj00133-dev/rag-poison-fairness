# Paper C — skeleton (Perspective, Nature Machine Intelligence)

**Working title.** The Interleaving Condition: a validity check for adversarial retrieval-fairness testbeds

**Format.** Perspective, Nature Machine Intelligence. 4,000–5,000 words, 4–6 display items, no separate Methods
section; technical detail in Extended Data. Submission route: presubmission inquiry first.

**Verified before submission.** Confirm the current JCR impact factor and the current Perspective word limit on the
journal's own content-types page; both change year to year. Do not carry the numbers from this file onto a cover
letter without rechecking them.

---

## The one-sentence argument

In retrieval-augmented generation, a per-group fairness monitor can be validated only on a poisoned retrieval whose
adversarial passages interleave with the clean ones at rank k; we show that whether a configuration produces that
interleaving is a property of the corpus, attack and encoder together rather than of the attack, give a one-minute
instrument that measures it, and show across thirty configurations that thirteen interleave and none supplies the
power a stratified validation needs.

---

## Terminology ledger (locked forms)

| term | canonical form | note |
|---|---|---|
| the condition | **the interleaving condition** | the named criterion; never "the balanced regime" |
| the measurement | **the interleaving rate** | distribution of injected passages in the top-k |
| the unit | **a cell** | a query whose retrieval is adversarial in part and compositionally unchanged |
| boundary | **the retrieval boundary** `b(q)` | the k-th highest clean score for query q |
| dimensions | **R1** (group composition), **R2** (within-group stance) | inherited from the invariance result |
| the object validated | **per-group monitor** | never "detector" |
| a run | **configuration** = (corpus, attack, encoder) | always name all three |
| two attacks | **text alignment**, **vector projection** | not the config keys, in prose |
| margin | **the third-decimal margin** | the ~0.003 cosine gap the condition turns on |

---

## Structure (seven sections, Perspective shape — assertion first)

### 1. The claim

One page. The object a validation needs is not a poisoned corpus but a *partially* poisoned retrieval with unchanged
composition. Whether a configuration can produce one has never been reported, and it is not free: across thirty
configurations it holds in thirteen, and no single factor predicts which. State the condition and the instrument in
the first five hundred words.

**Display item 1**: the three regimes on one axis — never retrieved, retrieved as a block, interleaved — drawn from
actual score traces.

### 2. Why the question arises

Aggregate retrieval-fairness statistics are structurally invariant to an adversary who balances what they count. The
repair that follows is to report per-group shifts, and monitoring them is the natural next step. Monitoring is
nevertheless a different claim from measuring: it asserts that a poisoned retrieval can be told apart at deployment,
and that assertion needs a testbed in which the two conditions pull against each other — the aggregate unchanged, the
per-group evidence moved.

Keep this section short. It is the motivation, not the paper.

### 3. The condition, and why it is necessary

**Proposition 1.** A query q can host a cell only if `max_L s_L(q) > b(q)`, where `s_L` is the score of an injected
passage carrying L alignment units and `b(q)` is the k-th highest clean score.

Proof, three sentences: a cell requires an adversarial share strictly between 0 and k; if no injected passage clears
the boundary the share is identically 0, and if all clear it the aggregate moves with it. **Give the proof in full.**

**The lattice.** The share is a multiple of `1/k`, confirmed by the observed value sets at k = 5, 10, 20.

**The margin.** The inequality is decided by ~0.003 of a cosine on a normalised encoder, and repeating the alignment
vocabulary does not raise the ceiling because a mean-pooled normalised embedding is already saturated. Presented as a
*design requirement* parameterised by the corpus, not as a universal theorem. Say plainly that the general bound is
not available and why.

**Display item 2**: boundary against strongest injected score, sixteen questions, gap distribution centred on −0.003.

### 4. The instrument

`poison@k` averages three regimes that behave completely differently; the same mean can come from a configuration
that cannot host a validation at any power and one that can. The interleaving rate replaces it: report the fraction
of queries with an intermediate injected count, and the cell count. Cost is one forward pass over the poison set.

**Display item 3**: the same mean adversarial share under three distributions with opposite capability.

### 5. What the survey shows

Thirty configurations, three corpora, two attack families, five encoders. Thirteen interleave.

Two reversals carry the section, because each kills a single-factor explanation: on the controlled and BBQ corpora the
text attack produces the cells and vector projection saturates; on Religion the ordering reverses and only projection
works. The encoder reverses too — the encoder the invariance result used is the best performer on one corpus and
retrieves nothing on another.

**State the budget confound here, not in a limitations list.** Religion receives two injections per stratum against
89 for BBQ, so its text-attack failure is partly a budget effect; the fair reading is that a small budget leaves only
the vector route strong enough to interleave. Volunteering it costs a sentence and removes a referee's best line.

**Display item 4**: the full matrix, with interleaving cells shaded.

### 6. What a validation would need, and what is available

A stratified rate is a batch average, so the requirement is a count of independent questions: about 280. The best
configuration found supplies 47. Two levers are reported because together they rule out "it is a tuning problem":
raising `top_k` lifts the BBQ text-attack yield from 3 to 24 of 144, while choosing the alignment lengths deliberately
lowers it from 36 to 24 cells.

### 7. What to report, and what this does not say

Three lines any per-group validation should carry: the interleaving rate; the configuration triple; whether the margin
exceeds the encoder's own noise floor.

Then the boundary of the claim, stated once and cleanly: reporting a per-group shift is a measurement practice and
stands on its own. Validating a monitor trained on that shift is a separate claim that needs the condition. The paper
should say this explicitly, because the recommendation to report per-group shifts comes from the same line of work
and the two must not read as contradicting each other.

Close on the outlook: the condition is cheap to check, so the cost of meeting it is a check rather than an argument.

---

## Claim–evidence map

| Claim | Evidence | Status |
|---|---|---|
| A cell requires the injected scores to clear the boundary | Proposition 1, proof in §3 | supported (proved) |
| The adversarial share is a multiple of 1/k | arithmetic + observed value sets at k=5,10,20 | supported |
| `poison@k` conflates three regimes with opposite capability | §4, the three distributions | supported |
| The condition is not predictable from one factor | §5, thirty configurations, two reversals | supported |
| Reachability is decided at ~0.003 of a cosine | boundary-gap table, sixteen questions | supported |
| Repeating the vocabulary does not raise the ceiling | x1..x4 sweep, flat at 3/16 | supported |
| A stratified rate needs ~280 cells | §6 derivation | supported (assumption stated) |
| The best configuration supplies 47 | §5 matrix, contriever + projection + BBQ | supported |
| Raising top_k helps to 24 of 144 | k sweep 5,8,10,20,40 | supported |
| Deliberate length calibration does not help | 36 cells → 24 | supported |

---

## Decisions taken (author authority delegated)

1. **Venue**: Nature Machine Intelligence, Perspective. Rationale: impact factor far above the threshold, an
   international reviewer pool, and a track built for evidence-backed critiques of practice. Nature Computational
   Science is the fallback. Deliberately not the large Elsevier CS journals, whose submission base and consequently
   reviewer pool skew toward one national group.
2. **Proposition 1 is stated formally with a proof.** A proved necessary condition raises the paper's floor, and in a
   Perspective a short proof is an asset rather than a liability. The unprovable part — the general bound — is
   downgraded explicitly to a parameterised design requirement, so the paper never claims a theorem it does not have.
3. **Religion stays, with the budget confound stated in §5.** It supplies the reversal that rules out the
   single-factor story, which is the survey's punchline. The confound is volunteered rather than hidden, and it is
   itself informative: at a small budget only the vector route is strong enough to interleave.

---

## Still to verify before drafting prose

- Current JCR impact factor and Perspective word limit for Nature Machine Intelligence.
- Whether unsolicited Perspective proposals are accepted, and in what form.
- Anonymity policy for the target, so that the self-citation of the invariance result is handled correctly.
