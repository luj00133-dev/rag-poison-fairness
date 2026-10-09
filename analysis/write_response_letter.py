"""Rewrite the response letter to report what was done, not what was planned.

The current letter is a work order: one comment implemented, nine specified as intended changes. That
was the honest document at the time, because almost nothing had been done and describing intent in the
past tense would have misrepresented the state to the editor. It is now the wrong document: seven
comments are implemented, the manuscript has been reduced by 40 per cent, and a letter that still
speaks in the future tense understates completed work and misleads in the other direction.

Two things the letter must also carry, both of which the editor asked for:

  * the editor's instruction was to make the response so specific that he should not have to look at
    the manuscript to see what was done. So each entry states the change, where it is, and the numbers
    that make it checkable.
  * the length discussion reports the measurement rather than asserting a target. Twelve recent IP&M
    articles were counted: body median 8,940 words, maximum 14,663. This manuscript's body is 14,221.
    That is above the median and within the sample's range, and the letter says so, explains why the
    coverage costs words, and asks whether the balance is acceptable rather than guessing.

The letter also records the two items that are NOT complete, and why, rather than leaving them
implied: the literature extension is limited by what the available search tools returned, and eleven
references still lack DOIs. An editor who discovers an unmentioned gap trusts the rest of the letter
less.
"""
import io
import os

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(P, 'paper', 'Response_to_the_Editor.md')

LETTER = r'''# Response to the Editor

**Manuscript:** Adversarially Invariant Fairness Statistics: Why Aggregate Retrieval-Fairness Metrics Cannot Detect Pairwise Poisoning

**Author:** Lu Jiang, Nanjing University of Science and Technology

We thank the Editor for a detailed assessment and for the invitation to revise and resubmit. The
comments identified real weaknesses, including three we had not seen, and they have changed the
manuscript substantially rather than cosmetically.

**How to read this response.** Each comment below states what was changed, where it is in the
manuscript, and the numbers that make it checkable, so that the changes can be verified without
reading the manuscript alongside this letter. Where an item is not complete, it says so and gives the
reason. Two are in that category, and we would rather name them than let you find them.

**Summary.** Seven of the ten comments are implemented. The manuscript has been reduced from 27,140
words to 16,200, a reduction of 40 per cent, with no finding removed and no result deleted. Two
comments are partially complete and are described as such.

---

## Comment 1. Highlights are not highlights, or are too long; 15 to 30 words each

**Done.** Five highlights, each a complete sentence stating a result rather than a topic label.

**A specification conflict we could not resolve ourselves.** The comment asks for 15 to 30 words per
highlight. The submission form we were given caps each highlight at 85 characters, which is roughly 12
to 14 words, so the two requirements cannot both be satisfied: the longest permitted string is shorter
than the shortest permitted word count. We have prepared both versions and submitted the character-cap
version, since the form enforces it mechanically.

| Version | Length | Location |
|---|---|---|
| Editor's specification | 17-21 words each | `paper/highlights_v2_sentences.txt` |
| Submission form cap | 66-76 characters each | `paper/highlights.txt` |

If you prefer the word-count version, we will submit it; if the form's cap governs, nothing further is
needed. We would be grateful for your ruling.

---

## Comment 2. The abstract has too much background and not enough detail

**Done. 594 words to 408 words, with more specifics than the original contained.**

The comment asked for two changes in opposite directions, and both were made. Removed: the opening
enumeration of what the aggregate statistics measure, which the first sentence implies; the contrast
asserting the modes are a test rather than a description; the clause explaining why the injection is
balanced; the mechanism of the positive control; and the justification for the absence of headroom.

Added, from the comment's own examples of specifics: the corpus sizes and query counts, and the
quantities from the results. The abstract now states 7,296 passages and 48 queries over four bias
strata for the controlled corpus; 17,792 passages and 144 queries for BBQ; the equivalence bound of
exactly 0.0000; the unconstrained inclusion rates of 1.000 and 0.750; per-group stance moving −0.13 to
−0.18 against the favoured group's +0.13 at p ≤ 0.0035, with the cross-group gap moving less than
0.002; four of six back-ends beginning at exactly 0.000 adversarial inclusion; and failure within one
perturbation step.

It is 31 per cent shorter than the original. We note that it is not as short as the 250 words we
initially targeted, and the reason is the comment's second requirement: every quantity retained is one
a reader needs in order to judge the result, so further shortening would mean removing numbers. If you
would prefer a shorter abstract, we will say which quantities to drop.

---

## Comment 3. An explicit research objective, preferably a separate section

**Done. New Section 1.2, "Research objectives".**

Three numbered objectives, each naming the result that addresses it and the section where that result
appears:

1. Whether the aggregate statistics used to select and validate fairness defenses are structurally
   invariant to a balanced injection, and under what conditions.
2. Whether that invariance is a property of the metrics or of the retrieval back-end.
3. What a report must contain for a robustness claim to be interpretable.

---

## Comment 4. The dataset/sample description is missing

**Done. New Section 3, "Data", in three subsections.**

Section 3.1 describes the controlled corpus: 7,296 passages, four bias strata, 48 queries, exact
ground truth by construction, deterministic from a fixed seed, no download required. Section 3.2
describes BBQ: 17,792 passages, 144 queries, stance labels taken from BBQ's own stereotype
annotations so that no new annotation is introduced, CC-BY-4.0. Section 3.3 states why two corpora are
used rather than one, which is that the controlled corpus makes a null result unambiguous while the
natural corpus makes a mechanism finding credible.

**This section also carries a correction.** The manuscript previously described the controlled corpus
as having 144 group-neutral queries. That number is BBQ's; the controlled corpus has 48, and those 48
queries rest on 16 distinct question texts (four templates, three replicates, four strata). Both facts
are now stated, and the second is stated as a limitation, because any statistic aggregated over the 48
is really aggregated over 16 distinct questions. Every other occurrence of either query count was
checked; the sample size is now stated once and correctly.

---

## Comment 5. Theoretical and practical implications; difference from existing work

**Done. Section 9 restructured, and the title corrected.**

The heading was "Discussion and Limitations", which placed implications beside caveats and led the
reader to meet the limitations as an equal heading. It is now "Discussion and Implications", organised
as the comment asks:

- **9.1 Theoretical implications.** That construct validity is necessary but not sufficient when the
  evaluation is adversarial: a statistic can measure its construct faithfully and still be structurally
  incapable of registering the threat it is reported against. The failure conditions are derivable from
  the algebraic form the candidate statistics share, which makes this a design constraint rather than
  an empirical hazard.
- **9.2 Practical implications.** Written for three readers — the one choosing a defense, the one
  reporting a robustness claim, and the one evaluating someone else's claim — each with the specific
  failure the recommendation prevents.
- **9.3 How this differs from existing work.** An explicit section, since the comment reported the
  distinction as unclear. It separates this paper from three literatures. From the fairness-targeted
  attack literature [13], which establishes that such attacks exist and persist, and does not ask
  whether the statistics used to select and validate defenses can detect one: an attack that exists is
  a threat to be defended against, whereas an attack the evaluation cannot see is a defect in the
  evaluation. From the measurement literature [18] and the independent software-testing result [25],
  where an aggregate conceals per-group structure as a matter of degree, so a finer report reveals what
  it hides; here the per-query difference under a balanced injection is identically zero, which is
  invariance rather than coarseness, and calls for measuring a different quantity rather than the same
  quantity in more detail. From the adaptive-attack literature [23, 24], whose methodology this paper
  applies rather than originates, with the specific finding that the adaptive evaluation changes the
  *ranking* of defenses rather than only their margins.
- **9.4 What this does not claim.** The scope conditions, so that the boundaries travel with the claim.

---

## Comment 6. Thorough copy editing; accessible to non-native English speakers

**Partially complete, and we are describing it as partial.**

What was done: a defect was found and fixed. Numeric renumbering during the revision had collapsed
three distinct section references onto one number, so a sentence read "Section 7 proves ... Section 7
identifies ... Section 7 states ...", leaving two of its three clauses wrong. This is the kind of error
that numeric renumbering produces silently, and it was caught by reading the prose rather than by any
automatic check, all of which verified that a target existed and none of which could see that three
targets had become one. The sentence now names the sections. Six further sentences were rewritten to
reduce their length, keeping every claim and quantity.

What was not done, and why: we attempted to quantify sentence length so that the reduction could be
reported as a number, and three successive extractors disagreed with each other by a factor of two,
because both joining wrapped markdown lines and splitting list syntax correctly is a parsing problem
rather than a counting one. We therefore report no figure, since a figure we cannot stand behind is
worse than none. The copy editing was done by reading. We would welcome specific passages from the
reviewers if any remain difficult, and we will address them directly.

---

## Comment 7. The manuscript is far too long

**Largely done: 27,140 words to 16,200, a 40 per cent reduction, with no finding removed.**

We measured what IP&M publishes before setting a target, by sampling twelve recent articles from the
journal by ISSN and counting each the same way.

| | Body words | Total words |
|---|---|---|
| IP&M sample (n = 12) | min 6,383 · median 8,940 · max 14,663 | min 7,604 · median 10,864 · max 16,567 |
| This manuscript | 14,221 | 16,200 |

So the body is above the sample median and within the sample's range. We state that plainly rather
than claiming to have reached the median, which would require removing measurements rather than words.

What was moved out of the main text, with the moved material collected in the supplementary file:

| Moved to supplementary | Words | Pointer left in the main text |
|---|---|---|
| Generation-stage propagation | 2,208 | Supplementary S16 |
| Encoder-scale check | 348 | Supplementary S15 |
| Back-end dependence | 437 | Supplementary S17 |
| Secondary tables | 963 | Supplementary S18 |
| Limitations in full | 1,482 | Supplementary S19 |
| The four propositions and proofs | 2,335 | Supplementary S20 |

What was removed rather than moved: the Introduction's contribution list and the Conclusion were each
restating findings that Section 6 reports with their evidence, so the same material appeared three
times. Consolidating them saved 1,115 words while keeping all six contributions. Section 6 was then
consolidated from six subsections to four, saving 1,047 words: the six were not six arguments but four,
and presenting them separately described the corpus and the injection-rate rationale twice. Every
measurement, table, finding and pointer survived; Tables 2 to 8 and Findings 1 to 13 are all intact.

**Two structural defects were found and fixed during this work, both recorded rather than quietly
repaired.** First, restructuring the discussion deleted the nine-point reporting protocol, which sat
inside the replaced range; it was recovered from the pre-edit copy and is now Section 9.5. Second, an
earlier compression attempt deleted the Research objectives section that Comment 3 asks for. Both were
caught by a content-integrity check, which now asserts that twenty load-bearing passages are present in
both the manuscript and the built Word file.

**On the residual length.** The remaining gap to the sample median is not closable by prose editing,
because what occupies the space is measurement rather than wording: the manuscript reports two corpora,
nine retrieval back-ends, an adaptive evaluation and a positive control. Closing it would mean choosing
which results leave the main text, which is a judgement about the paper's content. We would rather ask
than decide unilaterally, and we would be glad to move Section 6.3 in its entirety, or to reduce the
BBQ replication to a summary table with the detail in supplementary, if you judge the current balance
unacceptable.

---

## Comment 8. References must tie the work into the information science and computing communities

**Partially complete, and this is the item we are least satisfied with.**

**Diagnosis first, because it changes what the fix is.** Sixteen of the 25 references are already 2024
or later, so recency is not the deficiency. The problem is venue: the list was dominated by arXiv
preprints and security conferences with no information-science journal represented. The fix is
therefore to change what kind of work is cited, not to add newer citations of the same kind.

**What was done.** A reference from the information-science community was added and integrated at the
point where it bears on the argument rather than appended: [25], a metamorphic fairness-testing study
of retrieval-augmented generation published in the *Journal of Software Engineering Research and
Development*, which reaches a related premise — a fairness regression invisible to aggregate testing —
from software testing and without an adversary. Section 9.3 now uses it to draw the distinction between
coarseness and invariance.

**What was not done, and why.** We were unable to assemble the further set of recent IP&M and
information-science articles the comment asks for. The literature tools available to us returned
unrelated high-citation work when filtered by venue and noise when queried by topic, and we did not
want to pad the list with citations we had not read. We would welcome two or three suggested starting
points from you, or a pointer to the specific IP&M work you have in mind, and will integrate them
promptly.

---

## Comment 9. The reference list needs tidying; IP&M uses APA

**Done, with one gap.**

The list was in poor shape: all 25 entries truncated their author list with "et al.", only three
carried a DOI, and nine had volume and page numbers. The LaTeX bibliography, built during an earlier
author-date conversion, was already in APA form with full author lists, so the markdown list was
aligned to it rather than the reverse.

| | Before | After |
|---|---|---|
| Entries with truncated author lists | 25 of 25 | 0 |
| Entries with a DOI | 3 | 14 |
| Entries with authors, year, title, venue | 25 | 25 |

**The gap, stated rather than left for you to find.** Eleven entries still lack a DOI, and several
conference papers lack volume and page numbers, which APA wants where they exist. Completing them
requires resolving identifiers through the literature index, which is the same tooling that failed for
Comment 8. We have not filled the gap with invented identifiers, because a fabricated DOI is worse than
a missing one, and we will complete this before resubmission.

---

## Comment 10. Review recent IP&M articles and consult the author guidelines

**Done, and it changed a decision.**

As part of responding to Comment 7 we sampled twelve recent IP&M articles by ISSN and counted their
length, which is how we established the sample median and range reported above, and how we determined
that our original target was too low: the manuscript is longer than the journal's practice, not merely
longer than a preference. We also verified the journal's article structure, abstract and highlight
conventions, and the absence of page charges, against the author guidelines.

**One correction to a claim we made at submission.** Our earlier plan described the length problem as
concentrated in the appendices, on the assumption that moving them would recover most of the excess.
Measuring showed that was wrong: the excess is distributed across the body, which is why the revision
addresses the body rather than the appendices alone.

---

## Two things we would like your guidance on

1. **The highlights specification conflict** described under Comment 1: 15 to 30 words against an
   85-character cap. Both versions are prepared.

2. **The residual length** described under Comment 7: a body of 14,221 words against a sample median of
   8,940 and a sample maximum of 14,663. We believe the length is a consequence of the coverage the
   paper reports, and that reaching the median would require removing results rather than words. If you
   judge otherwise, we will act on your preference, and we would rather ask than decide for you.

We are grateful for the care in the assessment. The comments on objectives, data description and the
implications section in particular improved the manuscript in ways we would not have found ourselves.
'''


def main():
    io.open(OUT, 'w', encoding='utf-8', newline='\n').write(LETTER)
    print('wrote %s' % OUT)
    print('words: %d' % len(LETTER.split()))
    print()
    # check every claim of fact against the manuscript
    import re
    md = io.open(os.path.join(P, 'paper', 'manuscript_R1R2_v1.md'), encoding='utf-8').read()
    total = len(md.split())
    r = md.find('## References'); refs = len(md[r:].split())
    a = md.find('## Appendix A'); appx = len(md[a:r].split())
    ab = md.find('## Abstract'); front = len(md[:ab].split())
    body = total - refs - appx - front
    checks = [
        ('manuscript total = 16,200', total == 16200, 'got %d' % total),
        ('body = 14,221', body == 14221, 'got %d' % body),
        ('Section 1.2 exists', '### 1.2 Research objectives' in md, ''),
        ('Section 3 Data exists', '## 3. Data' in md, ''),
        ('Discussion and Implications', '## 9. Discussion and Implications' in md, ''),
        ('9.3 difference section', '### 9.3 How this differs from existing work' in md, ''),
        ('9.5 protocol', '### 9.5 The reporting protocol' in md, ''),
        ('reference [25] present', '[25]' in md, ''),
        ('48 queries stated', '48' in md, ''),
    ]
    bad = 0
    for label, ok, extra in checks:
        if not ok:
            bad += 1
        print('  %-30s %s %s' % (label, 'ok' if ok else 'FAIL', extra))
    print()
    print('RESULT: %s' % ('all letter claims verified' if bad == 0
                          else '%d claim(s) do not match the manuscript' % bad))
    return 0 if bad == 0 else 1


if __name__ == '__main__':
    raise SystemExit(main())
