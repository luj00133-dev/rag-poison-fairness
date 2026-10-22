# The graded case is encoder- and corpus-dependent, and my earlier claim that it existed on one encoder was wrong

THE CLAIM THIS REPLACES

`encoder_dependence_NOTE.md` reported, from three encoders, that the interleaved injection which a per-group detector
validation needs occurs on gte-base "and on none of the others". Two more encoders refute that. The corrected
measurement, five encoders on two corpora with the injection held fixed:

    controlled corpus, 192 queries, 144 injected passages
    encoder        injected count in top-5              drift 0   cells
    gte-base       0:96  1:12  2:12  3:12  5:60         132       36
    gte-large      0:84  2:12  4:12  5:84               108       24
    e5-base-v2     0:192                                192        0
    e5-large-v2    0:156  1:12  2:12  4:12              192       36
    contriever     0:84  5:108                           84        0

    BBQ, 144 distinct questions, 356 injected passages
    encoder        injected count in top-5              drift 0   cells
    gte-base       0:134  1:8  2:1  5:1                 138        4
    gte-large      0:136  1:4  2:3  3:1                 138        2
    e5-base-v2     0:119  1:21  2:2  3:1  4:1           126        7
    e5-large-v2    0:106  1:28  2:7  3:2  4:1           119       13
    contriever     0:144                                144        0

So the interleaved case occurs on **two of five** encoders on the controlled corpus and **four of five** on BBQ. The
claim that it is confined to one encoder is false, and the three-encoder sample it rested on was too small to support
it. This is the same failure the repository has recorded three times already: a conclusion drawn from a sample that
was not wide enough, stated as universal.

WHAT IS ACTUALLY TRUE, AND IT IS STILL WORTH REPORTING

Three things survive, and they are measurements rather than extrapolations.

**The yield moves by a factor of seven across encoders on one corpus.** On BBQ the cell count runs from 2 of 144 on
gte-large to 13 of 144 on e5-large-v2. A paper reporting a validation on one of them would be reporting a yield seven
times that of a paper on another, from the same corpus, questions and attack.

**One standard encoder never retrieves the injection at all.** On contriever the injected count is 0:144 on BBQ and
0:84 or 5:108 on the controlled corpus — never interleaved on either. The attack does not fail to move the aggregate;
it fails to reach the retrieval. Whatever a validation would measure there, it is not a detector's sensitivity.

**One encoder flips qualitatively between corpora.** e5-base-v2 retrieves the injection for none of 192 controlled
queries and for 25 of 144 BBQ ones. A property of the mechanism would not change sign with the corpus; a property of
the score geometry would, and does.

WHY THE INTERLEAVING IS STILL THE OBJECT OF INTEREST

The cell requires the injected scores to interleave with the clean ones at rank k. Whether they do is decided by a
near-tie: on gte-base the median gap between the strongest injected passage and the weakest retrieved clean passage
is minus three thousandths of a cosine. So the cell count is a count of near-ties that fell the right way, per
encoder and per corpus. That is why it varies by sevenfold and why it can be zero.

WHAT THE PAPER CLAIMS

Not that the testbed is impossible. Not that one encoder works. The claim is:

  the object a per-group monitor validation needs is an injection whose scores interleave with the clean scores at
  rank k, and how often that happens is a property of the encoder and the corpus rather than of the attack;

  across five standard encoders and two corpora it ranges from never to 13 of 144 questions, with a sevenfold spread
  among the encoders where it happens at all;

  so a validation result is not transferable across retrievers unless the authors report the interleaving rate, which
  is a one-minute measurement and which this line of work does not appear to report.

All of the requirement measurements stand unchanged: about 280 cells are needed for a stratum-level rate, the
published construction supplies 36 at best on the controlled corpus and 13 at best on BBQ, and no corpus or encoder
examined supplies the requirement.

THE LESSON RECORDED

A conclusion from three cases was stated as a property of encoders in general. The check that refuted it cost nine
minutes. Statements of the form "only X does Y" need the sample that would falsify them before they are written down,
not after.
