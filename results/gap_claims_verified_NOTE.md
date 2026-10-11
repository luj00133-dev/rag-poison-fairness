# The three claims in the Section 2.3 gap sentence, verified against their sources

The sentence:

> Second, the limitations the fairness defenses report are of the same kind rather than different ones: each of
> these works concludes that its defense needs further development before it can be relied on, and each states
> that as a direction for future work rather than as a result [4, 16, 6].

It replaced three direct quotations, so it now asserts the claim in the manuscript's own voice. Each source was
read for this claim alone.

## [4] Wang, Zhu, Qin, Gao, Zhou. Bias amplification in RAG. arXiv:2506.11415, 2025

Proposes a bias-amplification attack, then states that it explores "a dual stage defense mechanism to effectively
mitigate the impacts of the attack". A defence offered as an exploration inside a paper about the attack.

## [16] Mohanty, Patel, Yuvaraj, Chaudhary, Singhania. TriShieldRAG. arXiv:2607.23838, 2026

Says it twice. The abstract cites PoisonedRAG for the finding that "single-stage defenses give limited
robustness", which is the phrase the manuscript previously quoted. Having then proposed a three-layered defence,
it reports that an adaptive attacker defeats it and that "a closed form we proposed for these failed a
pre-registered prediction and is retracted".

## [6] Wu, Li, Wu, Tao, Fang. Does RAG introduce unfairness in LLMs? COLING 2025, arXiv:2409.19804

Reports that "fairness issues persist in both the retrieval and generation stages" and concludes that the findings
"underscore the need for targeted interventions to address fairness concerns throughout the RAG pipeline". A call
for intervention rather than a claim of a fix.

## Verdict

Accurate for all three. Two state it in their abstracts and the third in the sentence the manuscript had quoted.
