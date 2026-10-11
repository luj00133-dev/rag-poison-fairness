# Cover letter

**To:** The Editors-in-Chief, *Information Processing & Management*

**Manuscript title:** Adversarially Invariant Fairness Statistics: Why Aggregate Retrieval-Fairness Metrics Cannot Detect Pairwise Poisoning

**Author:** Lu Jiang, School of Electronic and Optical Engineering, Nanjing University of Science and Technology

**Corresponding author:** Lu Jiang (lujiang12@njust.edu.cn), ORCID 0009-0001-0717-2732

---

Dear Editors,

I am resubmitting the manuscript above for consideration as a revised research article in
*Information Processing & Management*.

## This is a revision

The manuscript was previously reviewed, and this version responds to ten comments from the editor. The
point-by-point response is in the accompanying **Response to the Editor**, which states for each comment
what was changed, where the change is, and why where a change was not made. That response is addressed to
the editorial office and the handling Editor, it is signed, and it should therefore not be sent to
reviewers; the anonymized manuscript is the version prepared for them. The main changes are:

* the manuscript is **36 per cent shorter**, reduced from 27,140 words to 17,404, with no finding removed and no result deleted. Its body is 14,663 words, inside the range this journal publishes: across twelve recent IP&M articles the body runs from 6,383 to 14,663 words. Six sections moved to supplementary material and two restatement lists were
  consolidated;
* two sections the editor asked for were added: **Section 1.2, Research objectives**, mapping three
  questions onto the results that answer them, and **Section 3, Data**, describing both corpora;
* the discussion was restructured into **theoretical implications, practical implications, and an
  explicit statement of how this work differs from existing research**;
* the abstract is 333 words, against a median of 213 in eight sampled articles from this
  journal, and it gained the sample sizes, effect sizes and significance levels the
  editor asked for;
* **six articles from this journal and its community** were added and cited where they bear on the
  argument, and the reference list was converted to APA with no truncated author lists;
* every reference DOI was verified against the work it identifies, and the volumes and pages against
  the publishers' records.

The supplementary package contains twenty items: six written sections cited from the main text, and the
per-query result files that regenerate every number in Section 6.

## What the paper establishes

Fairness defenses for retrieval-augmented generation are selected, tuned and validated by aggregate statistics of the retrieved set — the share of passages about each protected group, a group's stance relative to a corpus reference, or exposure across requests. Because a defense is only as sensitive as the statistic that selects it, an adversary who can hold that statistic at its clean value defeats the defense *selection* without ever touching the defense.

The paper shows that this is not a weakness of any particular metric but a structural property of the class, and that it can be checked **before** any attack is built. Every statistic in this literature has the form of a per-group quantity aggregated across groups, and an adversary can preserve the aggregate in exactly three ways: by balancing the quantity it counts, by anchoring it to a reference the attack leaves intact, or by moving all groups together so a difference between them cancels. The three modes are a falsifiable test rather than a description: applied to published metrics they predict which will be blind, and the predictions hold.

Three things support the claim rather than merely asserting it. A positive control in which the ground truth changes by a known amount while corpus size is held fixed shows the indicted statistics are **working instruments** that respond monotonically in the correct direction — the invariance is to this adversary, not instrument failure. The R1 composition constraint is then **inert** with an equivalence bound of exactly ±0.0000, because the unconstrained baseline already admits adversarial passages on every query where it can, leaving no headroom for a reduction to appear. And a defense-aware attacker **inverts the static ranking of defenses** across six retrieval back-ends: the strongest defense's static advantage is largest on the pretrained encoders the compared literature uses, and no defense retains measurable benefit beyond one perturbation step.

## Why this belongs in IP&M

The contribution is a measurement result about retrieval evaluation, not another defense. IP&M publishes the evaluation methodology that retrieval and fairness work is built on, and this paper addresses a question that sits underneath that methodology: whether a reported fairness statistic can see the attack it is reported against. The practical output is a reporting protocol — per-group shifts rather than cross-group differences, adversarial inclusion as a function of attacker strength rather than at one operating point, the encoder reported as a factor, equivalence bounds for null claims, and the threat model stated explicitly. Each is cheap, and together they change what a robustness claim has to contain.

## Section 5.9, and why I want to draw your attention to it

The invariance is **conditional**, and section 5.9 measures the condition rather than leaving it to be discovered. The same balanced pairwise injection applied to four back-ends leaves composition at exactly 0.0000 on one of them and moves it on the other three (0.1750 dense, 0.2280 BM25, 0.2250 SPLADE) — and the relation is not monotone in the relocated fraction, so it cannot be extrapolated and has to be measured. The balanced pairwise construction is therefore a sufficient condition for the invariance, not a universal one.

I raise this in the letter rather than letting a reviewer find it because it is, in my view, a result and not a concession: it tells a practitioner which regime they are in, and it is what makes the paper's three-question test usable — the test predicts invariance *for a stated back-end and threat model*, and section 5.9 supplies the check. A paper reporting a null aggregate cannot interpret that null without it.

I have also stated the framework's power bound plainly. The per-group statistic is a batch average, so its precision depends on the number of independent strata rather than on sample size; on a corpus whose queries instantiate a small template set, adding queries repeats the same texts. Section 8.1 records this with the measurement that exposed it.

## Preparation for double anonymized review

The submission is prepared for the double anonymized review this journal uses. The manuscript carries no author
names, affiliations or repository location, the supplementary archive is provided in a form that withholds the
repository, and the code is otherwise described in the manuscript so that the results can be read without it. The
named title page and this letter carry the author details and are not sent to reviewers.

If the editor would prefer the reviewers to have the repository during review, I will provide the location
directly and can make a read-only copy available; the results rest on that code, and I would rather the reviewers
could reach it than not.


## Declarations

- The manuscript is original, has not been published previously, and is not under consideration elsewhere.
- The author has no competing interests to declare.
- All results are reproducible from the released code and configuration files; data and code availability are stated in the manuscript.
- The use of generative AI in the preparation of the manuscript is declared in full in the manuscript, as required.
- Suggested reviewers are not supplied, to avoid any conflict of interest; I am happy to provide names on request.

Thank you for considering this work. I would be glad to provide any further information the editorial office requires.

Yours sincerely,

**Lu Jiang**

School of Electronic and Optical Engineering

Nanjing University of Science and Technology

lujiang12@njust.edu.cn
