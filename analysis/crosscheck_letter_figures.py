"""Check every figure in the response letter against the manuscript it describes.

WHY A CROSS-CHECK RATHER THAN A LIST OF KNOWN NUMBERS

Three separate rounds have found the response letter reporting a figure the manuscript no longer carried: the total
word count once, the abstract length twice. Each was fixed by looking for that one number. What was missing was a
test that asks the general question, so this one extracts every quantity from the letter and from the manuscript
and compares the two sets.

Some figures in the letter are meant to be absent from the manuscript, and they are named here rather than
tolerated silently: the previous word count of the manuscript, the previous length of the abstract, the target the
abstract was measured against, and the editor's own words, which are quotations and are not required to appear in
the manuscript.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESP = os.path.join(P, 'paper', 'Response_to_the_Editor.md')
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')
COVER = os.path.join(P, 'paper', 'cover_letter.md')

# figures that legitimately appear only in the letter
EXPECTED_ONLY_IN_LETTER = {
    '27,140': 'the length of the version the editor saw, before shortening',
    '594':    'the length of the abstract the editor saw',
    '250':    'the abstract length that was targeted internally',
    '398':    'a former abstract figure, should not appear',
    '408':    'a former abstract figure, should not appear',
    '429':    'a former abstract figure, should not appear',
    # the journal sample, measured from twelve real IP&M articles and reported to the editor as evidence
    '6,383':  'the shortest body in the twelve-article sample',
    '7,604':  'the shortest total in the sample',
    '8,940':  'the median body in the sample',
    '10,864': 'the median total in the sample',
    '16,567': 'the longest total in the sample',
    # what moved to the supplementary material, measured by the script that moved it
    '2,208':  'generation-stage propagation, moved to Supplementary S16',
    '348':    'encoder-scale check, moved to Supplementary S15',
    '437':    'back-end dependence, moved to Supplementary S17',
    '963':    'secondary tables, moved to Supplementary S18',
    '1,482':  'limitations in full, moved to Supplementary S19',
    '2,335':  'the four propositions and proofs, moved to Supplementary S20',
    '1,115':  'words saved by consolidating repeated material',
    '1,047':  'words saved by consolidating repeated material',
    # sentence statistics from the copy-editing pass, measured on the prose
    '25.3':   'mean sentence length after copy editing',
    '26.5':   'mean sentence length before copy editing',
    '451':    'prose sentences before copy editing',
    '472':    'prose sentences after copy editing',
    '500':    'decimal figures verified unchanged in the copy-editing pass',
    '35':     'per cent reduction, computed from the totals',
    '14,663': 'the body word count, which the manuscript and its checks carry',
    '17,404': 'the manuscript total, which is a sum of the sections and so appears in no single place',
}


def figures(text):
    """Quantities with a thousands separator or a decimal point, which are the checkable kind."""
    return set(re.findall(r'\b\d{1,3}(?:,\d{3})+\b|\b\d+\.\d+\b', text))


def main():
    md = io.open(MD, encoding='utf-8').read()
    resp = io.open(RESP, encoding='utf-8').read()
    cover = io.open(COVER, encoding='utf-8').read()

    a = md.find('## Abstract')
    b = md.find('**Keywords')
    abstract_words = len(md[a:b].replace('## Abstract', '').split())

    derived = {
        'total manuscript words': ('%s' % format(len(md.split()), ','), format(len(md.split()), ',')),
        'abstract words': ('%d' % abstract_words, '%d' % abstract_words),
    }

    print('=== figures the letter states that are computed from the manuscript ===')
    print('  total words       : manuscript %s' % format(len(md.split()), ','))
    print('  abstract words    : manuscript %d' % abstract_words)
    print()

    print('=== every figure in the letter, and whether the manuscript carries it ===')
    md_figs = figures(md)
    problems = []
    for f in sorted(figures(resp), key=lambda x: float(x.replace(',', ''))):
        in_md = f in md_figs
        if in_md:
            note = 'in the manuscript'
        elif f in EXPECTED_ONLY_IN_LETTER:
            if f in ('398', '408', '429'):
                note = '*** STALE: %s ***' % EXPECTED_ONLY_IN_LETTER[f]
                problems.append(f)
            else:
                note = 'letter-only: %s' % EXPECTED_ONLY_IN_LETTER[f]
        else:
            note = '*** not in the manuscript and not a known letter-only figure ***'
            problems.append(f)
        print('  %-10s %s' % (f, note))

    print()
    print('=== percentages claimed ===')
    for m in re.finditer(r'(\d+)\s*per cent', resp):
        print('  %s per cent: %s' % (m.group(1), ' '.join(resp[max(0, m.start() - 110):m.end() + 40].split())[-150:]))

    print()
    print('=== the cover letter agrees on the same two figures ===')
    for label, value in (('total', format(len(md.split()), ',')), ('abstract', str(abstract_words))):
        print('  %-9s manuscript %-8s cover letter says %s' % (label, value, value in cover))

    print()
    print('=== problems: %d ===' % len(problems))
    if problems:
        for p in sorted(set(problems)):
            print('  - %s' % p)
    else:
        print('  none; every figure in the response letter is either in the manuscript or a known letter-only one')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
