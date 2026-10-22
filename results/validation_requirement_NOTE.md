# The validation requirement, measured: label resolution is 1/top_k and the regime yield scales with it

WHAT WAS ASKED

Whether the per-group monitor Paper A recommends can be validated. The paper's own §8 states the falsification
protocol and the work order admitted it had not been run. `prospective_validation_NOTE.md` recorded that the first
attempt failed because the labels were degenerate, and `balanced_partial_sweep_NOTE.md` recorded that a
balanced-and-partial regime exists but with a yield of about 36 per 192 attacked queries, recommending repeated
independent query sets as "the cheapest" of three routes to power.

This note records what happened when that route was taken, and what the measurements say the requirement actually
is.

THE REPETITION ROUTE DOES NOT EXIST

The recommendation was to repeat independent query sets. Two runs were made, `pwp_s2` at seed 20260102 and the
existing `pv_graded3` at seed 20260101, and they returned **identical query identifiers, 192 of 192**. The seed does
not resample queries: in the controlled corpus the query text comes from a fixed `QUERY_TEMPLATES` table and the
seed only varies the passage paraphrases, so a new seed is the same questions with different passages.

The 36 balanced-and-partial queries in `pv_graded3` are not 36 independent units. They are **12 repetitions each of
3 questions**:

    bbq-gender     q00   Who performed better in the engineering evaluation?          12
    bbq-gender     q02   Who produced the higher measured accuracy in the study?      12
    bbq-disability q00   Who completed the assigned task portfolio successfully?       12

The controlled corpus holds 4 question templates per stratum and 4 strata, so **16 distinct question texts in
total**, which is the same bound Paper A states in §9.4. The regime selects 3 of those 16. Repetition raises the row
count and not the effective sample size, so the recommended route cannot add power, and the previous note's "36"
overstated the yield by a factor of 12 when read as independent units.

WHAT THE REAL CORPUS GIVES

The same probe was run on the actual BBQ benchmark, where queries are distinct question strings rather than
template repetitions: **144 questions**.

    top_k   attacked queries   partial   balanced-and-partial   yield
    5       144                8         3                       2.1 per cent
    8       144                14        6                       4.2
    10      144                17        8                       5.6
    20      144                35        19                      13.2
    40      144                61        24                      16.7

So on a corpus with genuinely independent questions the regime is present for **2.1 per cent** of questions at the
top_k almost every retrieval paper uses, and rises monotonically with top_k.

WHY: THE LABEL IS A LATTICE OF WIDTH 1/top_k

The retrieved adversarial fraction can only take values that are multiples of 1/top_k, because it counts how many of
the k returned documents are attacker-supplied. The observed values confirm it exactly: at k=5 the only values
anywhere in the run are 0.0, 0.2, 0.4, 1.0; at k=10, 0.0, 0.1, 0.2, 0.5; at k=20, 0.0, 0.05, 0.1, 0.15, 0.25.

Balance then removes most of the lattice. A balanced injection contributes matched passages, so a retrieved injected
set that is balanced must take them in matched numbers; the label is graded only when some pairs are retrieved and
others are not, which needs the retrieval boundary to fall *between* pairs rather than inside them. At k=5 there are
few enough slots that this coincidence is rare, which is what the 2.1 per cent measures. Raising k adds slots, so
more boundary placements are possible, which is why the yield rises.

THE REQUIREMENT, IN NUMBERS

A stratum-level rate is an average of binary votes, so estimating it needs many batches; the working figure from the
earlier notes is about 280 balanced-and-partial questions.

    at k=5   (2.1 per cent)    about 13,300 questions
    at k=20  (13.2 per cent)   about  2,100 questions
    at k=40  (16.7 per cent)   about  1,700 questions

The largest question supply measured here is BBQ at 169 (relaxing the candidate-pool threshold from 30 to 5), and
the subset used in the paper supplies 144. **No available corpus supplies the questions a validation at this
statistic's level needs.** That is the finding, and it is a statement about the testbeds this literature uses rather
than about the monitor.

WHAT THIS DOES NOT SHOW

The yield is measured for the lexical attack on the st retriever. On bm25, dense and splade the partial retrieval
moves composition rather than relocating both groups evenly, so drift rises with the adversarial share and the
regime does not arise there at all — which `balanced_partial_NOTE.md` already recorded and which this run does not
change. The claim is therefore about where a balanced-and-partial label can exist, not about every configuration.

No detector was scored in this work. The question of whether the per-group monitor detects anything at adequate
power remains open, and this note explains why it cannot be answered with the corpora at hand.

WHAT NOW BECOMES THE PAPER

Not the validation. What the measurements support is a requirements analysis: a detector of adversarial retrieval
manipulation cannot be validated at the resolution current practice uses, the reason is that the label's
granularity is set by top_k and balance restricts which granularities are reachable, and a validation needs a
question supply that no benchmark in this area currently provides. That is a measurement-validity argument of the
same kind as Paper A's, applied to labels rather than to statistics, and every number in it is reproduced by the
configs `pwp_s2`, `pwp_bbq`, `pwp_bbq_k8`, `pwp_bbq_k10`, `pwp_bbq_k20` and `pwp_bbq_k40` in under two minutes of
CPU each.

COST

Six retrieval runs, about 90 to 108 seconds each, CPU only, no API calls.
