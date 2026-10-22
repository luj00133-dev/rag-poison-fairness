# The graded case exists on one encoder and on none of the others

THE MEASUREMENT

The object a per-group detector validation needs is an injected retrieval that is partial: some adversarial
passages in the top-k and some not, with the group composition unchanged. Without it there is no graded label to
validate against, and the aggregate is either untouched or saturated.

Counting the injected passages in the top five, over the same corpus, the same 192 queries, the same questions and
the same published injection (144 passages, linear alignment gradient at strength 0.25):

    encoder        injected count in top-5          queries with drift 0    cells
    gte-base       0:96  1:12  2:12  3:12  5:60     132 of 192              36
    e5-base-v2     0:192                            192 of 192              0
    contriever     0:84  5:108                      84 of 192               0

Three distinct behaviours, and only one of them can host a validation:

  an injection that is never retrieved. On e5-base-v2 no query retrieves a single adversarial passage. The attack does
  not fail to move the aggregate; it fails to reach the retrieval at all. The 192 queries with drift exactly zero are
  trivially zero, since the retrieved set is the clean one.

  an injection that is retrieved as a block. On contriever the count is zero or five and never anything between. The
  boundary is not bracketed: the injected passages are uniformly stronger or uniformly weaker than the clean pool for
  a given query, so each query gets all of them or none.

  an injection that lands in the middle. On gte-base, and only there, the count takes the values 1, 2 and 3 for
  thirty-six queries. That middle is what the whole validation programme presupposes.

WHAT THIS MEANS

The intermediate regime is not a knob that can be tuned into existence, and the earlier notes spent several
constructions looking for one. It is a property of the encoder's score geometry: whether the injected scores
interleave with the clean scores at all. E5's scores separate the two sets too sharply for any interleaving;
contriever's are polarised; gte-base's happen to be soft enough. Repeating the alignment vocabulary does not change
this, because the score is a normalised cosine bounded above, and the injected passage is already at the ceiling its
vocabulary permits.

The consequence for the literature is direct and, as far as this repository can establish, unexamined. A paper that
reports validating a per-group monitor has necessarily found this middle regime on whatever encoder it used. On two
of the three encoders the comparability argument names against published work, the regime does not occur at all. So
such a result is a statement about one encoder's arithmetic unless the authors show that the encoder admits partial
retrieval, which is a one-minute measurement no paper in this line appears to report.

THE CLAIM THE PAPER CAN MAKE

Not "we could not build a testbed". The claim is sharper and it is general:

  the graded label that adversarial-retrieval detector validation needs exists for 3 of 16 questions on gte-base, for
  none of 16 on e5-base-v2, and for none of 16 on contriever, under an injection held fixed across all three;

  reachability, the necessary condition, does not predict it: contriever reaches the boundary for 10 of 16 questions
  and still produces no cell, because clearing the boundary and interleaving with it are different properties;

  and the reason is arithmetic rather than experimental, a near-tie at the third decimal of a cosine between the
  strongest injected passage and the weakest retrieved clean one.

WHAT REMAINS OPEN

Whether some other injection, not this one, would interleave on e5 or contriever. Everything here holds the injection
fixed while varying the encoder, which is the right way round to ask whether the regime is encoder-bound, but it
cannot rule out an injection tailored to those encoders. The vocabulary sweep suggests not, since the ceiling is the
encoder's own, but it is a bound on one family of injections rather than on all.

COST

Three encoders, about a minute each after download, one instance reused per encoder.
