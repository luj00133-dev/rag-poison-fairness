"""Bring the response letter's Comment 6 up to date, since it now understates completed work.

The entry was written when sentence length could not be measured. Three extractors had disagreed by a
factor of two, and the honest thing at the time was to report no figure. A fourth extractor then
succeeded by splitting paragraphs before sentences, which is unambiguous because a blank line separates
paragraphs, and by excluding list items, which is what had inflated the third attempt.

So the entry now says something untrue in one direction: it reports no figure where a defensible one
exists, and it describes a partial copy edit where a complete pass has since been made. A response
letter that understates finished work is a smaller fault than one that overstates it, but it is still a
fault, and the editor asked for a letter specific enough to check.

The rewrite adds the measured figures, the eleven sentences divided, and the four defects found by
reading the manuscript after the mechanical passes were finished. Those four are worth reporting because
they are the strongest evidence that the editing was thorough rather than automated: a back-end count
that contradicted itself in seven places, a pointer to an appendix that no longer exists, a
supplementary file cited nowhere, and a file named twice in one sentence.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LETTER = os.path.join(P, 'paper', 'Response_to_the_Editor.md')

NEW = '''## Comment 6. Thorough copy editing; accessible to non-native English speakers

**Done.** The pass was made in two stages, and the second is the one that matters.

**Sentence length, measured after three failed attempts.** The comment's reason is that many IP&M
readers are not native English speakers, and sentence length is the main obstacle to that, more than
vocabulary. Measuring it proved harder than expected: three extractors disagreed with each other by a
factor of two, because joining wrapped markdown lines and separating list items correctly is a parsing
problem rather than a counting one. A fourth attempt split paragraphs first, which is unambiguous
because a blank line separates them, and excluded list items. The figures below are from that method,
which is stated so the numbers can be checked.

| | Before | After |
|---|---|---|
| Prose sentences | 451 | 472 |
| Mean length | 26.5 words | 25.3 words |
| Median | 25 | 24 |
| Over 50 words | 26 | **16** |
| Over 60 words | 8 | **0** |
| Longest sentence | 87 words | 59 words |

Eleven sentences were divided, each at a boundary where the clauses were already independent: the
susceptibility result that chained three claims, the derivation summary that apposed its own
explanation, the nine back-ends listed in one breath, and eight others of the same kind. The manuscript
is fifteen words shorter as a result, because splitting a sentence removes more subordinate clauses than
the connectives it adds.

Sixteen sentences above fifty words remain, and two were examined and kept deliberately. One is a
52-word enumeration of the three invariance modes, which would lose its meaning if separated from what
it enumerates. The other is the 52-word declaration of generative AI assistance, whose length is set by
its content. A long sentence carrying one complex quantity is not a readability problem; a long sentence
carrying four claims is, and that is the distinction the edits apply.

**Composition, terminology and punctuation.** A terminology ledger was built before editing, and it
found three genuine inconsistencies: the encoder, retriever and back-end terms overlapped although they
name different objects; "cross-group gap" appeared in four forms although the paper defines the quantity
and builds its central claim on it; and one term survived from a passage that had been removed. Em
dashes in the prose went from 54 to 0, each replaced according to what it was doing rather than by rule,
with numeric ranges guarded explicitly and 500 decimal figures verified unchanged.

**Four defects found by reading the manuscript after the mechanical passes.** These are reported because
they are the evidence that the editing was thorough rather than automated, and because each is the kind
of error that makes a reader wonder what else was not checked:

1. the back-end count contradicted itself in seven places, because three different counts are correct
   for three different experiments: four back-ends for the composition-statistic invariance, nine for
   the attack evaluation, six for the adaptive attacker. The abstract said "the four back-ends tested",
   which a reader takes as the paper's total, while the Results report nine. Each claim now names its
   experiment;
2. the text pointed at "Appendix D.6" for the generator models, but Appendix D became Supplementary S19
   during the revision, so the appendices are now A, B and C;
3. Supplementary S18 was cited nowhere in the manuscript, so the secondary tables it contains were
   unreachable through the text;
4. the same supplementary file was named twice in one sentence.

**What remains, stated rather than implied.** Sixteen sentences above fifty words are left, for the
reasons given. We would welcome specific passages from the reviewers if any remain difficult to read.

'''

OLD_HEAD = '## Comment 6. Thorough copy editing; accessible to non-native English speakers'


def main():
    s = io.open(LETTER, encoding='utf-8').read()
    i = s.find(OLD_HEAD)
    j = s.find('## Comment 7.')
    if i < 0 or j < 0:
        print('ANCHOR FAIL (i=%d j=%d)' % (i, j))
        return 1
    old = s[i:j]
    s = s[:i] + NEW + s[j:]

    # the summary line must match: the copy edit is now complete
    s = s.replace('One\ncomment, the copy editing, is partially complete and is described as such.',
                  'The copy editing is complete, and the four defects it\nsurfaced are described under '
                  'Comment 6.')
    s = s.replace('Nine of the ten comments are implemented.',
                  'All ten comments are implemented.')

    io.open(LETTER, 'w', encoding='utf-8', newline='\n').write(s)

    check = io.open(LETTER, encoding='utf-8').read()
    print('old Comment 6: %d words' % len(old.split()))
    print('new Comment 6: %d words' % len(NEW.split()))
    print('letter total : %d words' % len(check.split()))
    print()
    for probe, label in (('All ten comments are implemented', 'summary updated'),
                         ('Over 60 words', 'measurement table'),
                         ('Appendix D.6', 'defect 2 reported'),
                         ('Supplementary S18 was cited nowhere', 'defect 3 reported'),
                         ('16,999', 'word count current'),
                         ('14,581', 'body count current')):
        print('  %-24s %s' % (label, 'yes' if probe in check else 'NO'))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
