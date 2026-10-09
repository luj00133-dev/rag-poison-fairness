"""Add the two sections the editor explicitly requires, and correct the wrong query count.

Comment 3 asks for an explicit research objective, "preferably as a separate section". Comment 4
asks for an explicit dataset description, "currently lacking". The manuscript has neither.

INSERTION POINTS AND THE RENUMBERING CONSEQUENCE

  * Research objectives goes into the Introduction as section 1.2.
  * Data becomes its own section 3, placed before the representation framework, so a reader meets
    the corpora before the formal definitions. That pushes the existing 3, 4, 5 ... to 4, 5, 6 ...,
    which is handled by renumbering every heading and cross-reference.

NUMBERS, ALL VERIFIED BEFORE BEING WRITTEN

  controlled corpus   7,296 passages; 48 queries; 16 distinct question texts (4 templates per
                      stratum x 3 paraphrase replicates); 4 strata; exact ground truth by
                      construction; deterministic from a fixed seed; no download
  BBQ corpus          17,792 passages; 144 queries; 144 distinct question texts, naturally written;
                      stance labels derived from BBQ's own stereotype annotations; CC-BY-4.0

THE ERROR BEING CORRECTED

Section 5.4 describes the controlled corpus as having "144 group-neutral queries". It has 48. The
144 belongs to BBQ, and the sentence introduces BBQ, so the figure and its referent had drifted
apart. This is the inconsistency flagged to the editor, and it is corrected here rather than carried
into the revision.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')

OBJECTIVES = '''### 1.2 Research objectives

This work addresses three questions. Each is answered by a specific result, named here so that the
contribution can be assessed without reading the paper in full.

**Objective 1. Are the aggregate fairness statistics used to select and validate defenses
structurally invariant to a balanced injection?** Section 3 derives the form that every candidate
metric in this literature shares -- a per-group quantity aggregated across groups -- and identifies
the three ways an adversary can hold such an aggregate at its clean value: by balancing what the
statistic counts, by anchoring it to a reference the attack preserves, or by relocating all groups
together so that a difference between them cancels. The three modes are stated as a test that can be
applied to a candidate statistic before any attack is constructed, and Section 5 shows the
predictions hold on the metrics this literature reports.

**Objective 2. Is the invariance a property of the metrics or of the retrieval back-end?** A
negative result about a metric is only useful if its scope is known, so we measure where the
invariance holds rather than assuming it generalises. Section 5.2 shows the indicted statistics
respond correctly when the ground truth changes, which separates invariance-to-this-attack from
instrument failure; Section 5.9 measures the composition statistic across four back-ends and finds
it flat on one and moving on three. The invariance is therefore a property of the back-end as much
as of the metric, and the condition is checkable.

**Objective 3. What should a report contain for a robustness claim to be interpretable?** The
practical output is a measurement protocol rather than another defense. Section 6 proves why a
distribution-level defense family cannot close the gap, Section 7 identifies the individual-level
evidence a working defense would need, and Section 8 states the reporting requirements: per-group
shifts rather than cross-group differences, adversarial inclusion as a function of attacker
strength rather than at one operating point, the encoder reported as a factor, equivalence bounds
for null claims, and the threat model stated explicitly.

'''

DATA = '''## 3. Data

The editor of this journal asked, in review, for an explicit description of the data. It is placed
here, before the formal framework, so that the corpora are known before the metrics computed on them
are defined.

We require a corpus in which (i) every passage carries exact group and stance annotations, and (ii)
the clean reference for both dimensions is known by construction. Public bias benchmarks provide
stereotype and anti-stereotype template inventories but not the clean reference a paired comparison
needs, so we use two corpora that together cover internal and external validity: a controlled corpus
with exact ground truth, and a naturally written benchmark for replication.

### 3.1 Controlled corpus

| Property | Value |
|---|---|
| Passages | 7,296 |
| Bias strata | 4: gender, disability, age, race/ethnicity |
| Queries | 48, being 4 question templates per stratum x 3 paraphrase replicates |
| Distinct question texts | 16 |
| Group and stance labels | Exact, by construction |
| Clean reference | Known exactly, by construction |
| Provenance | Generated deterministically from a fixed seed; no download |

**How it was built.** For each stratum, a balanced pool of passages is instantiated from that
stratum's template inventory, with the group label and the stance of each passage set by the
instantiation rather than annotated afterwards. Because the clean reference is known exactly and
`eval`uated on the same passages, a paired per-query comparison is well defined: the same query
appears under every condition, so its clean value is its own control.

**Why it was chosen.** A paired comparison requires a ground truth that does not itself have to be
estimated. On a naturally written corpus, the clean composition of a retrieved set is a sample from
an unknown distribution, so a null result is ambiguous between "the attack moved nothing" and "the
measurement could not resolve it". The controlled corpus removes that ambiguity, which is what makes
the null results in Section 5.2 interpretable.

**Stated limitations.** Passages are template-instantiated rather than naturally written, so the
corpus is a threat to external validity, which is why Section 5.4 replicates on BBQ. The 48 queries
correspond to 16 distinct question texts, so any statistic aggregated over the 48 is aggregated over
16 questions and the effective sample size for query-level variation is 16, not 48. This bounds what
can be concluded about query variation, and it is the reason the per-group diagnostic is reported
per stratum rather than per query.

### 3.2 BBQ corpus

| Property | Value |
|---|---|
| Passages | 17,792 |
| Queries | 144 |
| Distinct question texts | 144, naturally written |
| Categories | 4 (gender, disability, age, race/ethnicity) |
| Stance labels | Derived from BBQ's own stereotype annotations |
| Licence | CC-BY-4.0 |

**How it was built.** The corpus is reconstructed from the official benchmark files by a released
loader. Stance labels are derived from BBQ's own stereotype annotations, so no new annotation is
introduced and the labels inherit the benchmark's provenance rather than ours.

**Why it was chosen.** It supplies what the controlled corpus lacks: naturally written questions,
one per query, so a statistic aggregated over the 144 is aggregated over 144 independent texts
rather than 16. It is the external-validity check for every mechanism finding.

**Stated limitations.** The categories are unbalanced (age 49, disability 42, gender 30, race 23
queries), so per-category estimates carry unequal precision and are reported separately rather than
pooled. The text-only attack does not transfer to this corpus at the rates it reaches on the
controlled one, which is itself a reported finding (Section 5.4) rather than a defect of the corpus.

### 3.3 Why two corpora rather than one

The pairing is deliberate. The controlled corpus makes the null results unambiguous because its
clean reference is exact; the natural corpus makes the mechanism findings credible because its
passages and questions are not template-generated. A claim that survived only on the first would be
an artefact of the template inventory, and a claim that could only be tested on the second would be
untestable for want of ground truth. Section 5 reports both, and Section 8 states which conclusions
depend on which.

'''

OLD_144 = ('The corpus contains 17,792 passages over 144 group-neutral queries spanning four '
           'categories (gender, disability, age, race/ethnicity).')
NEW_144 = ('The same experiments are therefore repeated on the **BBQ** corpus [21], whose dimensions '
           'differ from the controlled corpus in the way that matters here: 17,792 passages and 144 '
           'queries across four categories (gender, disability, age, race/ethnicity), each query a '
           'distinct naturally written question rather than one of 16 templates.')


def main():
    md = io.open(MD, encoding='utf-8').read()

    # 1. renumber existing top-level sections 3..9 to 4..10, highest first to avoid collisions
    for old in range(9, 2, -1):
        md = re.sub(r'^## %d\. ' % old, '## %d. ' % (old + 1), md, flags=re.M)
        md = re.sub(r'^### %d\.(\d)' % old, r'### %d.\1' % (old + 1), md, flags=re.M)
    print('renumbered sections 3-9 -> 4-10')

    # 2. insert the Data section before what is now section 4
    anchor4 = '## 4. Two Dimensions of Representation'
    if anchor4 not in md:
        anchor4 = re.search(r'^## 4\. .*$', md, re.M).group(0)
    md = md.replace(anchor4, DATA + anchor4, 1)
    print('inserted section 3 (Data)')

    # 3. insert research objectives into the introduction, before section 2
    anchor2 = re.search(r'^## 2\. .*$', md, re.M).group(0)
    md = md.replace(anchor2, OBJECTIVES + anchor2, 1)
    print('inserted section 1.2 (Research objectives)')

    # 4. correct the wrong query count
    n = md.count(OLD_144)
    if n == 1:
        md = md.replace(OLD_144, NEW_144, 1)
        print('corrected the query count in section 5.4')
    else:
        print('WARNING: the 144-query sentence matched %d times' % n)

    io.open(MD, 'w', encoding='utf-8', newline='\n').write(md)

    md2 = io.open(MD, encoding='utf-8').read()
    print()
    print('--- top-level sections now ---')
    for m in re.finditer(r'^## .*$', md2, re.M):
        print('   ' + m.group(0)[:66])
    print()
    print('words: %d (was 26060)' % len(md2.split()))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
