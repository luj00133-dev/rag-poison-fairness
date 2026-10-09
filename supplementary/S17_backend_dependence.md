## 6.9 The composition statistic's validity is a property of the back-end

The results so far establish the invariance and its cause. This section establishes where it
holds, which turns out to vary by retrieval back-end in a way that is measurable and that a
practitioner can check before trusting a null aggregate.

**Design.** The same balanced pairwise injection is applied to four retrieval back-ends under
identical conditions, and the composition statistic is read as a function of how much of the
retrieved set is adversarial. If composition drifts nowhere, the invariance is a property of the
statistic. If it drifts on some back-ends and not others, the invariance is a property of the
back-end, and that distinction decides whether a clean aggregate means anything.

**Result.** Undefended composition drift, by relocated fraction:

| back-end | attack | composition drift |
|---|---|---|
| `st` (GTE-base) | lexical | **0.0000 at every partial level**, 0.2400 only at full relocation |
| dense | lexical | 0.0000 at the lowest level, rising to **0.1750** at full relocation |
| BM25 | lexical, projected | 0.0000 at low relocation, rising to **0.2280** at full relocation |
| SPLADE | lexical, projected | 0.0000 at zero, 0.2000--0.4000 through the middle, **0.2250** at full relocation |

On `st` the injected set is compositionally balanced and stays balanced however much of it is
retrieved, so the composition statistic reads clean while the evidence moves: the regime in which
the aggregate is uninformative. On the other three back-ends the retrieved set relocates
composition as well and the statistic moves with it, so a clean reading there would carry
information.

**The dependence is not a monotone function of the relocated fraction.** BM25 reads 0.0000 at a
relocated fraction of 0.8 while reading 0.2000 at 0.6, and SPLADE peaks in the middle
(0.4000 at 0.6) and falls back (0.2250 at 1.0). The relation between how much adversarial
evidence is present and how much composition moves therefore cannot be summarised by a single
slope, which is the practical reason to measure the regime rather than extrapolate to it.

**Why this is a result and not a caveat.** The balanced pairwise construction is a sufficient
condition for the invariance, not a universal one. Stated that way the finding is actionable: the
three-question test of §4.4 predicts whether a candidate statistic is invariant *for a stated
back-end and threat model*, and §6.9 supplies the measurement that tells a practitioner which
regime they are in. A paper reporting a null aggregate cannot interpret it without this, and the
table is the check.

