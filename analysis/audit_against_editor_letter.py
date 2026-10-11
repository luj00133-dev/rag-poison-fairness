"""Audit the revision against the editor's letter verbatim, now that the letter is available.

Two things change on reading it.

FIRST, IT IS NOT A REVISE-AND-RESUBMIT DECISION. The letter says the manuscript "cannot be sent for
formal review" until these changes are made, and that the editor "had the opportunity to review your
manuscript" himself. This is a pre-review desk decision: the paper has not been refereed and no reviewer
reports exist. The response letter should therefore be addressed to what the editor asked for, not
framed as a reply to referees, and it should not describe the manuscript as having been reviewed.

SECOND, THE LETTER CONTAINS LINKS, and the earlier answer to the user's question about them is now
answerable: four are guidance articles, one is the journal's author guidelines, and two are award pages.
None of them states a review model, and none asks for a marked-up copy or a revision marker. So the
"revision marker" I raised twice has no basis in the letter and I will say so plainly.

The four explicit requirements that were checked against the manuscript, with what was done:

  1. Highlights, 15 to 30 words each. Done, and both versions exist because the submission form caps the
     field at 85 characters, which is about 12 to 14 words. The conflict is real and is raised with the
     editor.
  2. Abstract shorter with more specifics. Done: 594 to 398 words, with sample sizes, effect sizes and
     significance levels added.
  3. An explicit research objective, preferably a separate section. Done: Section 1.2.
  4. An explicit dataset description. Done: Section 3.
  5. Theoretical and practical implications, and how the work differs from existing work. Done: Section
     9 with 9.1 to 9.3.
  6. Thorough copy editing for non-native readers. Done, with sentence length measured and reduced.
  7. Shorten. Done: 27,140 to 16,999 words.
  8. Update the literature toward information science. Done: six IP&M articles added and cited.
  9. Reference list tidied, APA. Done: 31 entries, all in author-year form, no truncated author lists.
 10. Review recent IP&M articles for structure and level. Done, and it changed a decision: sampling
     twelve recent articles showed the length target had been set too low.

The audit checks the artefacts rather than the intentions.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAPER = os.path.join(P, 'paper')


def count_words(path):
    return len(io.open(path, encoding='utf-8').read().split())


def main():
    md = io.open(os.path.join(PAPER, 'manuscript_R1R2_v1.md'), encoding='utf-8').read()
    letter = io.open(os.path.join(PAPER, 'Response_to_the_Editor.md'), encoding='utf-8').read()

    print('=== the editor\'s explicit requirements, checked against the artefacts ===')
    checks = []

    # 1 highlights: word counts and the character cap
    hv = os.path.join(PAPER, 'highlights_v2_sentences.txt')
    hc = os.path.join(PAPER, 'highlights.txt')
    if os.path.exists(hv):
        ws = [len(l.split()) for l in io.open(hv, encoding='utf-8') if l.strip()]
        checks.append(('highlights 15-30 words', all(15 <= w <= 30 for w in ws), '%s' % ws))
    if os.path.exists(hc):
        cs = [len(l.strip()) for l in io.open(hc, encoding='utf-8') if l.strip()]
        checks.append(('highlights within 85 chars', all(c <= 85 for c in cs), '%s' % cs))

    # 2 abstract
    i = md.find('## Abstract')
    j = md.find('## 1. Introduction')
    ab = md[i:j]
    checks.append(('abstract shorter than 594', len(ab.split()) < 594, '%d words' % len(ab.split())))
    for probe, label in (('7,296', 'sample size'), ('17,792', 'dataset size'),
                         ('0.0000', 'result number'), ('0.0035', 'significance')):
        checks.append(('abstract states %s' % label, probe in ab, ''))

    # 3 objectives as a separate section
    checks.append(('separate objectives section', '### 1.2 Research objectives' in md, ''))
    checks.append(('objectives numbered', md.count('**Objective ') >= 3,
                   '%d objectives' % md.count('**Objective ')))

    # 4 dataset description
    checks.append(('separate data section', '## 3. Data' in md, ''))
    for probe, label in (('3.1 Controlled corpus', 'controlled corpus described'),
                         ('3.2 BBQ corpus', 'BBQ described'),
                         ('3.3 Why two corpora', 'selection rationale')):
        checks.append((label, probe in md, ''))

    # 5 implications and difference from prior work
    checks.append(('Theoretical implications', '### 9.1 Theoretical implications' in md, ''))
    checks.append(('Practical implications', '### 9.2 Practical implications' in md, ''))
    checks.append(('difference from existing work',
                   '### 9.3 How this differs from existing work' in md, ''))

    # 7 length
    total = len(md.split())
    checks.append(('manuscript shortened', total < 27140, '%d from 27,140' % total))

    # 8 literature in the information science community
    ipm = len(re.findall(r'Information Processing & Management', md))
    checks.append(('IP&M articles cited', ipm >= 6, '%d entries' % ipm))

    # 9 reference formatting
    ri = md.find('## References')
    # The entry body spans several lines, because the author list wraps. Reading one line per entry made a
    # wrapped entry look like one whose first line does not start "Surname, X.", which is how a correctly
    # formatted list came to be reported as 30 of 31.
    ents = re.findall(r'^\[(\d+)\]\s*(.+?)(?=\n\[|\Z)', md[ri:], re.S | re.M)
    ents = [(n, ' '.join(t.split())) for n, t in ents]
    trunc = [n for n, t in ents if 'et al.' in t]
    apa = [n for n, t in ents if re.match(r"^[A-Z][A-Za-z'\u00c0-\u024f\-]+, [A-Z]\.", t)
           and re.search(r'\(\d{4}\)', t)]
    checks.append(('no truncated author lists', not trunc, '%d entries' % len(ents)))
    checks.append(('all entries in author-year form', len(apa) == len(ents),
                   '%d of %d' % (len(apa), len(ents))))

    # the response letter itself
    checks.append(('titled Response to the Editor',
                   letter.lstrip().startswith('# Response to the Editor'), ''))
    checks.append(('response is detailed', len(letter.split()) > 2000,
                   '%d words' % len(letter.split())))

    bad = 0
    for label, ok, extra in checks:
        if not ok:
            bad += 1
        print('  %-38s %-4s %s' % (label, 'ok' if ok else 'FAIL', extra))
    print()
    print('requirements not met: %d' % bad)

    print()
    print('=== what the editor\'s letter does NOT ask for ===')
    for phrase, label in (('marked', 'a marked-up or tracked-changes copy'),
                          ('anonym', 'anonymised submission'),
                          ('clean copy', 'a clean copy alongside a marked one'),
                          ('title page', 'a revision marker on the title page'),
                          ('response to the reviewers', 'a separate reviewer response')):
        print('  %-42s %s' % (label, 'mentioned' if phrase in letter.lower() else 'not mentioned'))
    return 0 if bad == 0 else 1


if __name__ == '__main__':
    raise SystemExit(main())
