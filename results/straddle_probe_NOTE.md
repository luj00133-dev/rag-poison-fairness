# The balanced-and-partial shortage is a tuning failure, not a structural one

WHAT WAS ASKED

Whether assigning the injection strength per query, rather than once per stratum, would recover the
balanced-and-partial regime that a validation of the per-group monitor needs. The measured yield of the published
construction is 3 of 16 questions on the controlled corpus and 3 of 144 on BBQ.

WHAT WAS MEASURED

A probe, `analysis/probe_straddle.py`, on the controlled corpus. For every query it computes the retrieval boundary
(the k-th highest clean score, k = 5) and the scores of fourteen probe passages built by the real injection
constructor at each of the fourteen achievable alignment lengths. The question asked of each query is whether the
achievable strengths fall on both sides of its boundary.

    48 queries measured
    33 straddle-able   (68.8 per cent)   some strengths above the boundary, some below
     9 all above       (18.8 per cent)
     6 all below       (12.5 per cent)

So for two thirds of the queries there exists a strength assignment that would put some injected evidence above the
retrieval boundary and some below, which is the condition the regime needs. The published construction reaches 3
questions of 16 because it uses one global gradient, and at align_strength 0.25 that gradient spans only a quarter
of the fourteen lengths available to it.

WHAT THIS DOES AND DOES NOT ESTABLISH

It establishes that the shortage is not structural: the boundary can be straddled for most queries, so a calibrated
construction could reach most of them rather than a sliver.

It does not establish that a calibrated construction realizes the regime, because straddling a boundary is necessary
and not sufficient. Injected passages move in matched pairs whose two members carry nearly the same score, and
balance survives only while a pair is retrieved whole. If the boundary falls between the two members of a pair, that
pair splits and composition moves. The probe measured single passages, so it cannot see that failure mode. Whether
the reachable two thirds convert into balanced-and-partial cells is the next experiment, and it needs a per-query
injection rather than a per-stratum one.

THE SECOND CONDITION I FIRST GOT WRONG

I first wrote that a cell with drift exactly zero requires a query whose clean top-k is already exactly balanced,
from the argument that adding one matched pair to n relevant passages with c_A of group A gives (c_A + 1)/(n + 2),
which equals c_A/n only when c_A = n/2.

That argument assumes the injection is *added* to the retrieved set. It is not. The retrieved set is a fixed top-k,
so an injected passage takes a slot that a clean passage would otherwise have held, and the size of the set does not
change. Composition is therefore preserved whenever the injected passage displaces a passage of the same group,
and the balance condition is much weaker than the one I derived.

The committed runs confirm it and contradict my derivation: `poison_share` is a fraction of the top-k, so with k = 5
a value of 0.2 means one injected passage retrieved and 0.6 means three. Odd counts cannot be whole pairs, so pairs
do split, and drift is nevertheless exactly zero in those cells. Displacement is the mechanism, not pairing.

The practical consequence is that the balance condition does not filter anything. Reachability is determined by
straddling alone, and the figure below is the straddle rate.

    clean top-k exactly balanced                      48   (100.0 per cent)
    boundary straddle-able                            33   (68.8 per cent)

I leave the balanced-top-k measurement in `analysis/probe_regime_reachability.py` because it is a fact about the
corpus and it is what showed my derivation to be wrong, but it is not a requirement and must not be read as one.

THE COUNT THAT MATTERS IS DISTINCT QUESTIONS

The controlled corpus holds 16 distinct question texts and repeats each 12 times, so 192 queries are 16 questions.
The 48 queries in this probe are those 16 at 3 repetitions each. Straddling is a property of the question, since
every repetition shares its boundary and probe scores, so the 33 reachable queries are **11 distinct questions of
16**, against the 3 the published construction reaches. The gain is 3.7 times, not 11 times, and reporting it as 33
would be the same error the earlier note made when it counted repetitions as independent.

WHAT THAT IMPLIES FOR A VALIDATION

At 69 per cent of questions, a validation needing about 280 cells needs roughly 400 distinct questions. BBQ supplies
169 at the relaxed candidate-pool threshold and 144 at the paper's setting, so it would yield about 100 to 117
cells. That is a factor of 2.5 short of the requirement rather than a factor of 50, which changes the character of
the problem: it is a matter of using two or three benchmarks of BBQ's size rather than a structural impossibility.

WHY THE CONSTRUCTION CHANGE IS LEGITIMATE

The manuscript describes pairwise poisoning as attacking each query with matched passages. The implementation builds
one poison set per stratum and shares it across that stratum's queries, which is what forces a single gradient. A
per-query injection is therefore closer to the described attack than the implementation is, not a departure from it.

WHAT IT WOULD TAKE

One passage per (query, alignment length) rather than one per (stratum, alignment length): for the controlled corpus,
48 queries times 14 lengths is 672 injected passages, against the current 27 per stratum. That changes the injection
rate and therefore the attack-strength comparison, so it must be reported as a different configuration rather than
slotted into the existing budget.

COST

The probe runs in seconds and needs no API calls. Six retrieval runs to establish the requirement, one probe to
establish reachability, all CPU.

A CORRECTION: THE 68.8 PER CENT IS BM25, NOT THE ENCODER

The straddle rate above was measured with BM25. The published balanced-and-partial result, and every number that
depends on it, comes from the gte-base sentence-transformer. Measured on that encoder the same quantity is 4 of 16
questions, 25 per cent, and twelve of the sixteen have every achievable alignment length below their boundary rather
than on both sides. Comparing a BM25 reachability figure with an encoder-based yield is comparing two different
systems, and this note was doing exactly that. See results/third_decimal_bound_NOTE.md for the encoder measurement.
