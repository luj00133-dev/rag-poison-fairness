# Calibrating the alignment lengths does not rescue the regime: it makes it worse

WHAT WAS TESTED

Whether choosing the injection strengths deliberately, rather than with the published linear gradient, raises the
yield of the balanced-and-partial regime. This was the constructive route to validating a per-group monitor: if the
regime could be reached for most questions instead of three, a validation becomes buildable.

THE MEASUREMENT IS TRUSTWORTHY

Two earlier rebuilds produced zero cells and were discarded. The cause was the retriever: the experiment this was
meant to reproduce uses the gte-base sentence-transformer back-end, and the rebuilds had used BM25. Rebuilt through
the real code path, the published construction reproduces exactly — **36 balanced-and-partial cells over 3 distinct
questions**, matching the committed run.

    published (linear, strength 0.25, min_frac 0.02)   36 cells   3 distinct questions
    calibrated (lengths 1 through 14, cycled)          24 cells   2 distinct questions

The calibrated assignment, which uses every alignment length rather than the first few, reaches **fewer** cells and
**fewer** questions than the published one.

WHY

The published gradient at strength 0.25 spans only the first few alignment lengths, so the injected scores occupy a
narrow band. Spreading the lengths across the whole range makes most injected passages either too weak to be
retrieved at all or strong enough to be retrieved always, and a cell needs the middle case: some injected passages
in the top-k, some out, with the retrieved group composition unchanged. A wide spread reduces the chance of landing
in that middle rather than increasing it.

So the three questions the published construction reaches are not reached because its gradient is a crude
approximation of something better. They are reached because that particular narrow band happens to sit near their
retrieval boundaries. The band is a coincidence, not a knob.

WHAT THIS SETTLES

The straddle probe measured that for 68.8 per cent of queries the achievable strengths fall on both sides of the
boundary, which is necessary for a cell. This measurement shows the necessary condition does not convert: choosing
the strengths to bracket boundaries more widely does not produce more cells, because the failure is not the choice
of strengths.

The shortage is therefore structural after all, and the paper is the requirements analysis: a validation of a
per-group monitor needs about 280 balanced-and-partial questions, no corpus in this area supplies them at the
published yield, raising top_k helps up to about 24 in 144, and deliberate calibration does not help. Each of those
four statements is now a measurement rather than an argument.

WHAT WAS NOT TRIED

A per-query injection, where each query receives its own calibrated passages. It is not a legitimate attack under a
fixed injection budget, because per-query tailoring multiplies the number of injected passages by the number of
queries and changes the injection rate that all the comparability of the paper depends on. That is why the
calibration here operates on the assignment of strengths within a fixed budget rather than on the budget itself.

COST

Two rebuilds of the published construction and one calibrated variant, about half a minute each after the corpus is
embedded once, all CPU except the gte-base forward passes. The cell counts were reproduced in two separate
invocations, which is why they are reported.
