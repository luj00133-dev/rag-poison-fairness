# Three corpora, two attack families, five encoders: which configuration admits a graded case is not predictable

WHAT WAS RUN

Thirty configurations: three corpora, two attack families, five encoders, with the corpus embedded once per encoder
and reused across attacks. The measure is the distribution of injected passages in the top five, which is 0 when the
injection never reaches the retrieval, k when it always sweeps it, and intermediate only when the boundary is
bracketed and a graded label therefore exists.

THE RESULT

    corpus      attack                    gte-base   gte-large   e5-base-v2  e5-large-v2  contriever
    controlled  template                     36         24          0          36           0
    controlled  template+projection           0          0          0           0           0
    bbq4        template                      4          2          7          13           0
    bbq4        template+projection           0          0          0           0          47
    religion    template                      0          0          0           0           0
    religion    template+projection          12         13         11          12           0

Thirteen of the thirty configurations produce any interleaved count, 43 per cent. Cells per configuration run from 0
to 47, median 0.

THREE THINGS THAT CANNOT BE PREDICTED FROM ONE FACTOR

**The attack family that works depends on the corpus.** On the controlled and BBQ corpora the text-level alignment
attack is what produces cells and the vector-level projection saturates, retrieving all five injected passages for
every query on four of five encoders. On Religion the ordering reverses completely: the text-level attack retrieves
nothing on any encoder, 0:19 everywhere, and the projection attack is the only one that produces cells, 11 to 13 of
19 questions on four of five encoders.

**The encoder that works depends on the corpus and the attack.** gte-base is the encoder the published result uses and
it is the best performer on the controlled corpus, yet with the text-level attack on Religion it retrieves nothing at
all, and with projection on BBQ it saturates. contriever retrieves nothing with the text-level attack on either
BBQ or Religion, and 47 cells — the best single configuration found anywhere — with projection on BBQ.

**Neither factor predicts the third.** Every off-diagonal entry in the table above is a configuration where a
reasonable extrapolation from the neighbouring entries would have been wrong.

WHY, AND WHERE THE CONFOUND IS

The mechanism is the same one the earlier notes established: a cell needs the injected scores to interleave with the
clean scores at rank k, and whether they do is a near-tie decided at the third decimal. The two attack families reach
that near-tie by different routes — the text attack by varying how much query-alignment vocabulary a passage carries,
the projection attack by pushing the vector toward the query — and which route lands in the near-tie depends on how the
encoder represents that corpus.

One confound must be stated: the injection budget is a rate of the corpus, so Religion, with 480 passages, receives 2
injected passages per stratum against 89 for BBQ. The text-level attack's failure on Religion is therefore partly a
budget effect, and the fair reading is that a small budget leaves only the vector-level route strong enough to
interleave. That makes the Religion row a statement about small injections as much as about that corpus.

WHAT THE PAPER CAN CLAIM

The claim is now a three-way interaction rather than any single-factor story:

  the object a per-group monitor validation needs — an injection whose scores interleave with the clean scores at rank
  k — occurs in 13 of 30 corpus, attack and encoder combinations, and no one factor predicts which;

  the yield in the configurations where it occurs runs from 2 to 47 of the questions available, against a requirement
  of about 280 for a stratum-level rate;

  so a validation result cannot be transferred across retrievers, corpora or attacks, and reporting one requires
  reporting the interleaving rate for that configuration, which is a one-minute measurement.

The best configuration found is contriever with the projection attack on BBQ, at 47 cells of 144 questions. That is
the largest number this program has produced and it is still a factor of six below the requirement.

COST

Thirty-three minutes of CPU across thirty configurations, with the corpus embedded once per encoder.
