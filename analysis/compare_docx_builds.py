"""Verify the pandoc-rendered Word file is complete before adopting it.

The comparison showed pandoc fixing the mathematics completely (142 equations against 0) while keeping
all five figures and all fifteen tables. Two things must be checked before replacing a working renderer:

  * whether the paragraph count difference (262 against 738) means content was lost, or only that the
    two renderers split and space paragraphs differently;
  * whether the material the current renderer deliberately excludes is still excluded, namely the
    submission-artefact front matter, which belongs in the submission system rather than the manuscript.

Content is checked by asserting that the same load-bearing passages appear in both.
"""
import io
import os
import re

import docx

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAPER = os.path.join(P, 'paper')
CURRENT = os.path.join(PAPER, 'manuscript_R1R2_v1.docx')
TRIAL = os.path.join(PAPER, '_pandoc_trial.docx')

PROBES = [
    ('abstract opening', 'Fairness defenses for retrieval-augmented generation are selected'),
    ('research objectives', 'Research objectives'),
    ('three objectives', 'Objective 3'),
    ('data section', 'Controlled corpus'),
    ('corpus size', '7,296'),
    ('queries', '48'),
    ('BBQ', '17,792'),
    ('equivalence bound', '0.0000'),
    ('per-group shift', 'per-group shift'),
    ('protocol item', 'Measure per-group shifts'),
    ('implications heading', 'Theoretical implications'),
    ('difference from prior work', 'How this differs from existing work'),
    ('scope heading', 'Scope of the result'),
    ('appendix A', 'Reproduction'),
    ('appendix B', 'Paired tests'),
    ('appendix C', 'record of changes'),
    ('data availability', 'Data and Code Availability'),
    ('AI declaration', 'Declaration of generative AI'),
    ('a reference entry', 'Information Processing & Management'),
    ('a new IP&M citation', 'Moffat'),
    ('a table caption', 'Table 7'),
    ('findings', 'Finding 12'),
    ('nine back-ends', 'nine back-ends'),
    ('supplementary pointer', 'Supplementary S20'),
]


def text_of(path):
    d = docx.Document(path)
    parts = [p.text for p in d.paragraphs]
    for t in d.tables:
        for row in t.rows:
            for c in row.cells:
                parts.append(c.text)
    return '\n'.join(parts)


def main():
    a, b = text_of(CURRENT), text_of(TRIAL)
    print('%-30s %-10s %-10s' % ('passage', 'current', 'pandoc'))
    print('-' * 54)
    bad = 0
    for label, probe in PROBES:
        ina, inb = probe in a, probe in b
        if inb and not ina:
            mark = 'pandoc only'
        elif ina and not inb:
            mark = 'LOST'
            bad += 1
        elif ina and inb:
            mark = 'both'
        else:
            mark = 'NEITHER'
            bad += 1
        print('  %-28s %-10s %-10s %s' % (label[:28], 'yes' if ina else '-',
                                          'yes' if inb else '-', mark))
    print()
    print('passages missing from the pandoc build: %d' % bad)

    print()
    print('--- what the pandoc build contains that the current one does not ---')
    for probe, label in (('SUBMISSION ARTIFACT', 'submission-artefact comment'),
                         ('Highlights (3-5 items', 'highlights block'),
                         ('Target venue', 'venue line'),
                         ('luj00133', 'repository URL'),
                         ('ORCID', 'ORCID')):
        ina, inb = probe in a, probe in b
        print('  %-28s current %-4s pandoc %-4s %s'
              % (label, 'yes' if ina else '-', 'yes' if inb else '-',
                 'pandoc leaks' if (inb and not ina) else ''))

    print()
    print('--- paragraph counts, and why they differ ---')
    for path, name in ((CURRENT, 'current'), (TRIAL, 'pandoc')):
        d = docx.Document(path)
        empty = sum(1 for p in d.paragraphs if not p.text.strip())
        print('  %-8s total %-5d empty %-5d non-empty %d'
              % (name, len(d.paragraphs), empty, len(d.paragraphs) - empty))
    print()
    print('  the counts are therefore comparable on non-empty paragraphs only.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
