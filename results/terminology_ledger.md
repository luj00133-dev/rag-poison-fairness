# Terminology ledger

Canonical forms for the quantities this paper defines and reuses, with the variants
currently present. Built before the polish so that one form is enforced rather than
varied for elegance.

## back-end
* the retrieval system being evaluated
* in use: back-end (10), retriever (12), system (14)
* rule: Keep "back-end" as the general term, and "retriever" only where the component rather than the whole system is meant, as in "the retriever has the largest influence". "Encoder" names a specific neural model and should not be used as a synonym for back-end.

## encoder
* a neural text embedding model
* in use: encoder (24), embedder (5), model (11)
* rule: Keep "encoder". "Embedder" appears in descriptions of prior work that use that word, so it is retained inside quotations of their framing and not used as the paper's own term.

## cross-group gap
* the difference in a quantity between two groups
* in use: cross-group gap (6), group gap (6), gap between groups (3), absolute gap (2)
* rule: Keep "cross-group gap" as the canonical form, since the paper defines it and then builds the central claim on it. "Gap between groups" is used at first definition and may stay there; the bare "group gap" should not appear.

## per-group shift
* the change in a group's own quantity
* in use: per-group shift (3), per-group statistic (3)
* rule: Keep "per-group shift" for the measured change and "per-group statistic" for the metric that reports it. The two are different objects and the distinction is load-bearing.

## adversarial inclusion
* the fraction of queries retrieving an injected passage
* in use: adversarial inclusion (13), adversarial-passage inclusion (2)
* rule: Keep "adversarial inclusion". The longer form is used once at definition.

## injection rate
* the injected fraction of corpus size
* in use: injection rate (6), injection parameter (1)
* rule: Keep "injection rate". "Injection parameter" appeared in a removed passage and should not return.

## composition statistic
* an aggregate over group counts
* in use: composition statistic (2), R1 statistic (1)
* rule: Keep "composition statistic" as the general term and "R1 statistic" where the dimension is being named. Do not mix the adjectival forms.

## Reported figures

| figure | in prose | in tables | note |
|---|---|---|---|
| 0.0000 | 8 | 59 |  |
| 0.000 | 15 | 69 |  |
| 1.000 | 19 | 60 |  |
| 0.750 | 13 | 21 |  |
| 0.6250 | 5 | 14 |  |
| 0.5000 | 4 | 8 |  |
| 0.13 | 6 | 4 |  |
| 0.18 | 9 | 3 |  |
| 0.002 | 5 | 0 | in prose only |
| 0.0035 | 2 | 0 | in prose only |
| 94% | 2 | 0 | in prose only |
| 0.0000 | 8 | 59 |  |
