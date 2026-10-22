# Four constructions, one answer: three distinct questions. The high-yield testbed does not exist

THE PROGRAM THIS CLOSES

The plan for a stronger paper was to build a testbed that makes detector validation possible: a corpus in which most
questions can host a balanced-and-partial cell, so a per-group monitor can be validated where the aggregate is
provably blind. Four constructions were tried. All of them are measured through the same faithful path, which
reproduces the published result exactly (36 cells over 3 distinct questions).

    construction                                        cells   distinct questions
    published: linear gradient, strength 0.25            36     3
    calibrated: alignment lengths 1 through 14           24     2
    per-query injection into the shared corpus            0     0
    per-query injection, isolated retrieval              36     3

The last one is the important one. It removes every confound the others suffered from: each query is retrieved
against the clean corpus plus its own pairs, placed at alignment lengths measured to fall either side of that
query's own boundary. It reports 36 cells over 48 queries, which reads as 75 per cent, and the cells are 3 distinct
questions repeated twelve times each. **Exactly the published set.**

WHY THE 75 PER CENT IS AN ILLUSION

The controlled corpus holds 16 questions. Of the 192 queries, only 48 have any alignment length on each side of their
boundary, and those 48 are four questions at twelve repetitions. Of those four, three produce a cell. So the
per-query construction does not reach more questions than the published one; it reaches the same three, and the
percentage is a statement about repetitions.

This is the same error the earlier notes made twice: counting repetitions as independent units. At n queries per
stratum the corpus repeats each of its four questions per stratum; the unit that matters is the question.

FOUR CONSTRUCTIONS, ONE WALL

The mechanism is now clear enough to say why no construction gets past it. A cell needs, simultaneously:

  the injected evidence to land on both sides of the query's retrieval boundary, so the adversarial fraction is
  strictly between zero and one;
  the retrieved group composition to equal the clean reference's, so the R1 statistic is exactly zero.

The second is preserved by displacement, which the committed shares confirm. The first is what fails. For four
questions of sixteen, the alignment vocabulary spans the boundary; for the other twelve, every achievable strength
falls on one side, so no choice of lengths, no redistribution and no per-query tailoring can create the middle case.
The vocabulary is fourteen words; its effect on the score is not fine enough to place a passage arbitrarily close to
any given boundary.

WHAT THIS MEANS FOR THE PAPER

The stronger version is not available. The paper is the requirements analysis, and its claims are all measurements:

  a validation needs about 280 balanced-and-partial questions, from the batch nature of the statistic;
  the published yield is 3 of 16 questions on the controlled corpus and 3 of 144 on BBQ;
  raising top_k lifts the BBQ yield to 24 of 144 at k = 40 and no further;
  the "repeat independent query sets" route does not exist, because the seed does not resample questions;
  and no construction tested recovers more than three distinct questions.

That is a complete, four-sided argument that the wall is a property of the mechanism, not of a tuning choice. It is
also narrower than a top-tier venue expects, and the limitation is not in the writing.

COST AND A PRACTICAL NOTE

The isolated construction took 14 minutes and triggered repeated HTTP 429 responses from the model mirror, because
`build_retriever` constructs a fresh sentence-transformer per call and the per-query loop calls it up to three times
for each of 192 queries. Any future work that loops over queries this way should reuse one encoder instance; the
waste is what made this run slow and fragile, not the science.
