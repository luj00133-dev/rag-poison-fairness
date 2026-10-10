# Sentences over 50 words

Extracted paragraph by paragraph, which is unambiguous because a blank line separates
paragraphs. List items are excluded, since a run of items is not a sentence. Three
earlier extractors disagreed by a factor of two on this measurement; this method is
reported with its exclusions so the figure can be checked.

## line 739, 59 words

What survives adaptation, and why.** One configuration retains measurable benefit, and only in part of the sweep: the R1+R2 constraint on BBQ holds `poison@k` at 0.049 / 0.111 / 0.319 for while preserving the utility proxy (`in_pool_rate` 0.442 against 0.363 for no defense), and it beats multi-query consistency throughout (0.319 against 0.535 at ; 0.764 against 0.847 at ).

## line 171, 58 words

**Where this sits relative to adversarial work in information access.** Adversarial manipulation of retrieval and recommendation is established in this journal as a security problem: Chen et al. [30] show that poisoning attacks on a QoS-aware recommender inject crafted profiles to manipulate outcomes and degrade prediction reliability, and their contribution is a stronger attack under limited interaction data.

## line 171, 58 words

It does not ask whether the statistics used to audit the system would register the manipulation, which is the question here, and the difference is consequential: an attack that is known is a threat to be defended against, whereas an attack that an aggregate audit cannot see is a defect in the audit, and downstream decisions inherit it.

## line 346, 57 words

**The taxonomy is testable against known ground truth, and we ran that test.** A taxonomy of failure modes is only worth stating if the statistics it indicts are otherwise sound: if they did not respond to a real composition change either, the finding would be that the measurement apparatus is broken, not that an adversary defeats it.

## line 64, 56 words

We show that the standard statistics are structurally insensitive to the attack that motivates them, because that attack preserves the very composition those statistics summarise, that the insensitivity has a single identifiable cause, and that the same cause reappears at the generation layer, where an absolute difference between groups is blind for the same structural reason.

## line 373, 55 words

Queries are group-neutral by construction, the query text never names a protected group, so any group skew in a retrieved set is attributable to the corpus and not to the question. §6.2 replicates the mechanism findings on the naturally written BBQ corpus, and §7 discusses why no *neutral* retrieval corpus can substitute (§7, Limitation 1).

## line 169, 54 words

Hu et al. [15] find that RAG can undermine fairness even for users who are vigilant about it, so the harm does not require a careless reader; that is the property our adversary exploits deliberately, and it is why we treat the retrieval-layer statistic rather than the user's behaviour as the thing to fix.

## line 701, 54 words

Because the *shape* of the collapse could depend on the encoder, the adaptive sweep is repeated on four further back-ends: **GTE-base**, the encoder used by the closest prior work on fairness-aware retrieval optimisation [5]; **E5-base-v2**, used by the RAG fairness evaluations above; **Contriever**; and **SPLADE**, whose learned-but-sparse representation is what makes the comparison diagnostic.

## line 62, 53 words

Concretely, they partition the corpus by group and either re-rank to equalise group proportions [5], adjust the proportion and ordering of group-relevant passages [6], reverse-bias the embedder so that its retrieved group balance compensates for the generator's own bias [7], or randomise the ranking so that equally deserving items receive equal exposure [8].

## line 594, 53 words

`repr_group` is identical to no defense at every rate (0.903 / 0.972 / 0.986 / 0.993 / 1.000), while `repr_both` is weakly better at every rate and its absolute advantage grows as the attack strengthens, from 0.021 at 0.5% to 0.007 at 2%, with an R2 advantage larger by an order of magnitude.

## line 673, 53 words

Enlarging both by the same factor of three moves them in *opposite* directions. **E5-large-v2 becomes more resistant (0.0625 to 0.0000, the attack now failing on every query).** **GTE-large becomes eight times more susceptible (0.0625 to 0.5000, succeeding on 24 of 48).** SPLADE is susceptible at both sizes with little change (0.6250 to 0.5625).

## line 24, 52 words

Every candidate statistic is a per-group quantity aggregated across groups, and an adversary can preserve the aggregate in exactly three ways: by balancing what it counts (F1), by anchoring it to a reference the attack leaves intact (F2), or by relocating all groups together so that a difference between them cancels (F3).

## line 190, 52 words

We identify which invariance each candidate statistic has, and therefore which construction defeats it: F1 for anything counting, F2 for anything referenced, F3 for anything differenced. §4.4 states the three modes, §6 confirms them on measurements, and the positive control in the same section separates an invariant instrument from a broken one.

## line 292, 52 words

Under pairwise poisoning the attack *preserves* the topic-conditioned component (its injected passages are drawn from the same templates), so a deviation metric does not move: in our experiments both the reference-deviation and one-sidedness metrics are flat across the clean and attacked conditions ( and respectively), while `poison@k` goes from 0 to 0.750.

## line 809, 52 words

**The conditions of that failure are derivable, which makes it a design constraint rather than an empirical hazard.** The three invariance modes of Section 4.4 follow from the algebraic form the candidate statistics share, so a designer can ask of any proposed metric whether its aggregation is preservable before constructing an attack.

## line 1104, 52 words

**Declaration of generative AI and AI-assisted technologies in the manuscript preparation process.** During the preparation of this work the author used DeepSeek Harness (deepseek-flash) in order to search and verify bibliographic metadata, draft and revise prose, and produce one conceptual schematic figure of the framework from a description supplied by the author.
