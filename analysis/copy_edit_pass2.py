"""Apply the two copy edits that failed, by matching across line wrapping.

The first pass matched exact strings and two failed because the markdown is hard-wrapped: the sentence
the scan reported was reassembled from several lines, so it exists as prose but not as a contiguous
string in the file.

Rather than reformat the file, the match is made whitespace-insensitive: both the pattern and the
document are collapsed to single spaces before searching, and the replacement is written into the
original at the position the collapsed match maps back to. The leading indentation of the first line
is preserved because the replacement is inserted in place.

THE MORE IMPORTANT OF THE TWO IS A DEFECT, NOT A STYLE ISSUE

Shifting section references numerically earlier collapsed three distinct targets onto one number:
"Section 7 proves ... Section 7 identifies ... Section 7 states ...". Two of the three clauses are
therefore wrong. With three sections asserting the same number, a reader cannot tell which is meant,
and this is exactly the ambiguity that numeric renumbering can produce silently. The replacement names
the sections, which also removes the possibility of the same collision recurring.

The section identities were verified against the headings before writing the replacement: 7 is the
defense-family section, 8 is the individual-level signal, and 9.5 is the reporting protocol.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')

EDITS = [
    ('Section 7 proves why a distribution-level defense family cannot close the gap, Section 7 '
     'identifies the individual-level evidence a working defense would need, and Section 7 states '
     'the reporting requirements:',
     'Section 7 shows why a distribution-level defense family cannot close the gap. Section 8 '
     'identifies the individual-level evidence a working defense would need. Section 9.5 states '
     'the reporting requirements:'),

    ('It does not ask whether the statistics used to select and validate fairness defenses can '
     'detect one, which is a different question with a different consequence: an attack that '
     'exists is a threat to be defended against, whereas an attack that the evaluation cannot see '
     'is a defect in the evaluation, and no defense selected by that evaluation can be trusted '
     'regardless of its reported behaviour.',
     'It does not ask whether the statistics used to select and validate fairness defenses can '
     'detect one, and that is a different question with a different consequence. An attack that '
     'exists is a threat to be defended against. An attack that the evaluation cannot see is a '
     'defect in the evaluation, and no defense selected by that evaluation can be trusted, '
     'whatever behaviour it reports.'),
]


def squash(s):
    """Collapse all whitespace runs to single spaces, keeping a map back to the original."""
    out, idx = [], []
    prev_space = False
    for i, ch in enumerate(s):
        if ch.isspace():
            if not prev_space:
                out.append(' ')
                idx.append(i)
            prev_space = True
        else:
            out.append(ch)
            idx.append(i)
            prev_space = False
    return ''.join(out), idx


def main():
    md = io.open(MD, encoding='utf-8').read()
    applied = 0
    for old, new in EDITS:
        sq_md, idx = squash(md)
        pos = sq_md.find(old)
        if pos < 0:
            print('  STILL NOT FOUND: %s...' % old[:60])
            continue
        if sq_md.find(old, pos + 1) >= 0:
            print('  AMBIGUOUS (multiple matches), skipped: %s...' % old[:50])
            continue
        start = idx[pos]
        end = idx[pos + len(old) - 1] + 1
        md = md[:start] + new + md[end:]
        applied += 1
        print('  applied: %s...' % old[:60])

    io.open(MD, 'w', encoding='utf-8', newline='\n').write(md)

    md2 = io.open(MD, encoding='utf-8').read()
    print()
    print('edits applied: %d of %d' % (applied, len(EDITS)))
    print('three-clause defect gone :', 'Section 7 identifies' not in md2)
    print('sections named correctly :',
          all(s in md2 for s in ('Section 7 shows', 'Section 8 identifies', 'Section 9.5 states')))
    print('words: %d' % len(md2.split()))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
