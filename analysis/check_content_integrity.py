"""Guard against silent content loss when a whole section is replaced.

The discussion restructure replaced everything between two headings with new text, which deleted a
451-word block that happened to sit inside that span: the nine-point reporting protocol, one of the
paper's two stated contributions. Nothing failed. The edit succeeded, the file was valid, the word
count went down, and the loss was invisible until a reference pointed at a section that did not
exist.

That is the failure mode worth guarding: a successful edit that removes content. This script checks
that a fixed list of load-bearing passages is present in the manuscript AND in the built Word file,
so a loss is reported at the point it happens rather than discovered later through a dangling
reference.

Each entry is a short distinctive phrase from a passage the paper cannot do without.
"""
import io
import os

import docx

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAPER = os.path.join(P, 'paper')
MD = os.path.join(PAPER, 'manuscript_R1R2_v1.md')
DOCX = os.path.join(PAPER, 'manuscript_R1R2_v1.docx')

REQUIRED = [
    ('three invariance modes', 'invariances an adversary can impose'),
    ('research objectives', 'Research objectives'),
    ('controlled corpus size', '7,296'),
    ('controlled corpus query count', '48, being 4 question templates'),
    ('distinct question texts', 'Distinct question texts'),
    ('BBQ corpus size', '17,792'),
    ('equivalence bound', '0.0000'),
    ('per-group diagnostic claim', 'per-group shift'),
    ('protocol item: shifts', 'Measure per-group shifts'),
    ('protocol item: rate', 'Report injection as a rate'),
    ('protocol item: encoder', 'Report the encoder as a factor'),
    ('protocol item: bounds', 'Give equivalence bounds'),
    ('protocol item: last', 'computable from public information'),
    ('theoretical implications', 'Theoretical implications'),
    ('practical implications', 'Practical implications'),
    ('difference from existing work', 'How this differs from existing work'),
    ('back-end dependence pointer', 'Supplementary S17'),
    ('propositions pointer', 'Supplementary S20'),
    ('data availability', 'Data and Code Availability'),
    ('AI declaration', 'Declaration of generative AI'),
]


def main():
    md = io.open(MD, encoding='utf-8').read()
    d = docx.Document(DOCX)
    # table content lives in d.tables, not in paragraphs: a checker that reads only
    # paragraphs reports every table value as missing, which is what happened first.
    parts = [p.text for p in d.paragraphs]
    for t in d.tables:
        for row in t.rows:
            for c in row.cells:
                parts.append(c.text)
    dx = '\\n'.join(parts)

    print('%-34s %-8s %s' % ('required passage', 'source', 'word'))
    print('-' * 56)
    bad = 0
    for label, probe in REQUIRED:
        in_md = probe in md
        in_dx = probe in dx
        if not (in_md and in_dx):
            bad += 1
        print('  %-32s %-8s %s' % (label, 'ok' if in_md else 'MISSING',
                                   'ok' if in_dx else 'MISSING'))
    print()
    print('words: source %d' % len(md.split()))
    print('RESULT: %s' % ('all required passages present in both files'
                          if bad == 0 else '%d passage(s) missing -- content loss' % bad))
    return 0 if bad == 0 else 1


if __name__ == '__main__':
    raise SystemExit(main())
