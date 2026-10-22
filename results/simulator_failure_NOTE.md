# The simulator does not reproduce the published construction, so it decides nothing

WHAT WAS TRIED

The question is whether a per-query calibrated injection would raise the yield of the balanced-and-partial regime
above the 3-of-16 questions the published construction reaches. Re-architecting the attack from one poison set per
stratum to one per query is a substantial change, so a simulator was written to measure the yield first: rebuild both
retrievals, take each query's top-k, and test the cell.

IT FAILED, TWICE, AND THE FAILURE IS THE FINDING

    attempt                        injected   cells   the experiment reports
    first (pool-only merge)        108        0       36
    second (full corpus, rate)     144        0       36

The first attempt took the clean top-k from the query's candidate pool instead of from the retriever over the whole
corpus, and merged injected passages against a pool-only ranking. Fixing that, and setting the injection count to the
rate the configuration implies rather than a hard-coded 27, did not help: the rebuild still produces no cell where
the experiment produces 36.

So the rebuild is not reconstructing the same configuration. Candidate causes, none confirmed:

  the clean reference the experiment compares against may be built once per corpus rather than as a fresh clean
  search per query, which would change what "drift exactly zero" means;
  the poison set may be indexed into a retriever that also carries the defense state, so `vanilla` is not the plain
  retriever this rebuild uses;
  the stratum pool passed to the constructor may be the whole corpus rather than the stratum's documents.

A SIMULATOR THAT CANNOT REPRODUCE A KNOWN RESULT IS NOT EVIDENCE

The first simulated yield was 10.4 per cent, which is below the 19 per cent the experiment achieves on the same
corpus. That number would have been reported as a finding about the calibrated construction if the simulator had not
been checked first. It was checked, it failed, and nothing is concluded from it.

WHAT ACTUALLY STANDS

Two measurements do stand, because each is self-contained and reproduces:

  the requirement. At the published yield the validation needs about 280 cells and no corpus supplies them; the
  yield on BBQ is 3 of 144 at top_k=5 and rises with top_k to 24 of 144 at k=40
  (`validation_requirement_NOTE.md`).

  the reachability. For 33 of 48 queries the achievable alignment strengths fall on both sides of the retrieval
  boundary, 68.8 per cent, so the boundary can be straddled for most queries (`straddle_probe_NOTE.md`).

Reachability is necessary and not sufficient, and this file is the record that the sufficient half was attempted and
could not be settled without implementing the injection for real.

WHAT WOULD SETTLE IT

Implement per-query injection in the experiment itself rather than rebuilding it alongside: one poison set per query,
built after the query's boundary is measured, with the retrieved set produced by the same code path that produced the
committed numbers. That is the only way to know, and it is a change to the attack architecture rather than an
analysis.

A CORRECTION TO AN EARLIER CLAIM IN THIS PROJECT

`straddle_probe_NOTE.md` originally derived that a zero-drift cell requires a query whose clean top-k is exactly
balanced, from the arithmetic of adding a matched pair to a retrieved set. That assumed the injection is appended.
It is not: the retrieved set is a fixed top-k, so an injected passage displaces a clean one, and composition
survives whenever the displaced passage is of the same group. The committed shares confirm displacement, since they
correspond to 1, 2, 3 and 4 injected passages of 5, and odd counts cannot be whole pairs.
