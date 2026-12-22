# Cover letter — IEEE Transactions on Dependable and Secure Computing

**To:** The Editor-in-Chief, *IEEE Transactions on Dependable and Secure Computing*

**Re:** Submission of a regular paper

**Manuscript title:** Two Ways Retrieval-Fairness Defenses Fail Under a Defense-Aware Attacker: Off-Manifold Bypass and Reference Poisoning

**Author and corresponding author:** Lu Jiang, School of Electronic and Optical Engineering, Nanjing University of Science and Technology, Nanjing, China

**E-mail:** lujiang12@njust.edu.cn; luj00133@gmail.com

**ORCID:** 0009-0001-0717-2732

**Date:** 2026-12-21

---

Dear Editor-in-Chief,

I am pleased to submit the manuscript above for consideration as a regular paper in *IEEE Transactions on Dependable and Secure Computing*.

The manuscript reports a defense-aware security evaluation of retrieval-fairness defenses in retrieval-augmented generation (RAG) and identifies two ways they fail. On the leading off-manifold filter, our verbatim-copy poison raises adversarial inclusion (`poison@k`) from 0.562 to 1.000 at perturbation strength 0.25; the standard attack requires strength 2. The same construction also slightly raises inclusion on the other two evaluated defenses. We further show that the representation-conserving selector takes its group reference from the attacker-controlled candidate pool, and that the stance-gap outcome is defined on a shrinking subset of queries. The unifying observation is that, in both cases, the quantity that determines the defense's decision is computed from an object the attacker can shape, not from the property the defense nominally constrains. Together these results give the community a concrete reporting protocol for testing the next generation of retrieval-fairness defenses.

The security motivation is direct. RAG makes the retrieval index a security boundary: a small number of injected passages can change not only factual accuracy but also the representation of protected groups. A fast-growing literature therefore proposes to defend the retrieval step by penalizing off-manifold passages, by constraining group composition, or by randomizing and aggregating queries. These defenses are normally evaluated against attackers that do not model the defense. This manuscript asks what remains of them when the attacker does.

The manuscript makes four contributions.

1. **A defense-aware attack on off-manifold filtering.** We show that the filter's penalty is computed on re-encoded passage text rather than on the perturbed index vectors. Replacing the token-aligned poison with a verbatim copy of a legitimate passage plus a small subspace shift raises adversarial inclusion on the filter from 0.562 to 1.000 at perturbation strength 0.25; the standard attack requires strength 2. The gain replicates on Contriever and both SPLADE sizes, and the same construction also slightly raises inclusion on the other two defenses. The mechanism analysis explains why: the defense never reads the vector that carries the attack.

2. **Reference poisoning of representation-conserving selection.** The selector derives its group reference from the candidate pool, and the attacker controls that pool. On the controlled corpus at perturbation strength 0.25 the candidate pool has 4.19 distinct group labels per query, only 1.88 of which are the query's two protected groups; 1.81 of the five returned documents are about groups from other strata. A same-budget own-stratum ablation raises both-group coverage from 15/48 to 45/48 on hash-dense, and the manuscript reports the effect on other back-ends.

3. **A fairness-outcome measurement result.** The stance-gap metric is undefined whenever one protected group is absent. For `repr_conserving`, the number of queries on which it is defined falls from 24/48 at perturbation strength 0 to 3/48 at strength 1. A missing group cannot be read as a defense success.

4. **A shared diagnosis and a reporting protocol.** In both cases the defense's decision reads a proxy that the attacker can shape: re-encoded text for the manifold filter, and the candidate-pool group reference for the selector. Building on this diagnosis, the manuscript proposes a six-point reporting protocol that requires attack success as a function of attacker strength, the fairness outcome, and its coverage.

**Why this work belongs in TDSC.** The contribution is a security evaluation of mechanisms that are proposed as deployable controls for AI-based information systems. It identifies which object a defense actually constrains, constructs an attacker that exploits the mismatch, and measures the consequence for both inclusion and fairness. The same question is central to dependable and secure computing: a protection mechanism can be well calibrated against a static benchmark and still disappear when the adversary is allowed to know its implementation. The manuscript is written for the security community, uses a six-back-end evaluation, and includes four figures and full source-data and code pointers for reproduction.

**Relationship to the companion manuscript.** A companion measurement paper by the same author, cited as reference [19] and under review separately, reports the strength-swept inclusion curves and the aggregate fairness statistics that serve as this manuscript's baseline. The present manuscript is a distinct study. Its contributions are the two defense-aware analyses, the shared constraint-object diagnosis, the stance-gap coverage analysis, and the reporting protocol. The baseline sweep is presented as a baseline and is attributed to the companion manuscript; the two papers have different research questions and different primary results.

This manuscript has not been published and is not under consideration for publication elsewhere; the companion study described above is a separate paper under review. It is prepared in the IEEEtran two-column format and is 11 pages including four figures and all references, within the journal's 12-page regular-paper length. The reproduction appendix is provided as a separate supplementary file. Code, source data, and result files are available at https://github.com/luj00133-dev/rag-poison-fairness. This research received no external funding, the author has no acknowledgment to declare, and the author declares no competing interests. A declaration on the use of generative AI in manuscript preparation is included in the manuscript.

I hope the manuscript will be found suitable for external review, and I would be glad to provide any further information.

Sincerely,

Lu Jiang

School of Electronic and Optical Engineering

Nanjing University of Science and Technology

Nanjing, China

lujiang12@njust.edu.cn; luj00133@gmail.com
