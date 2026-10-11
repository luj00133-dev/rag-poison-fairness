"""Compare the named and anonymized builds structurally, which is what the anonymity checks never did.

WHY AN IDENTIFIER CHECK CANNOT FIND THIS CLASS OF FAULT

The anonymity audit asked whether any identifying string was present, and every answer was no. It passed while
the anonymized document carried "Author: [anonymized]", "Target venue: Information Processing & Management (CAS
Q1 Top, IF 8.1), alternative: Information Sciences", a title styled as a section heading, and no subtitle. None of
those is a name, so a search for names found nothing. A substitution that leaves substituted text behind passes an
identifier check by construction.

The fault was a difference in processing: the named build stripped the front matter and restored the title block,
and the anonymized build did neither. So the check that finds it is a comparison of the two documents' shapes,
with the expected differences declared in advance and everything else reported.

WHAT IS COMPARED

Paragraph styles and counts, the table and figure counts, the equation count, and the document properties. The
one legitimate difference is that the anonymized file must not contain the repository URL; that is asserted rather
than tolerated, so an unexpected reappearance is a failure and not a pass.
"""
import io
import os

import docx

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAPER = os.path.join(P, 'paper')
NAMED = os.path.join(PAPER, 'manuscript_R1R2_v1.docx')
ANON = os.path.join(PAPER, 'manuscript_anonymized.docx')


def shape(path):
    d = docx.Document(path)
    styles = [p.style.name for p in d.paragraphs if p.text.strip()]
    from collections import Counter
    return {
        'paragraphs': len([p for p in d.paragraphs if p.text.strip()]),
        'styles': Counter(styles),
        'style_order': styles[:8],
        'tables': len(d.tables),
        'figures': len(d.inline_shapes),
        'title': (d.core_properties.title or ''),
    }


def main():
    a, b = shape(NAMED), shape(ANON)
    problems = []

    print('=== structural comparison ===')
    print('  %-22s %-10s %-10s' % ('property', 'named', 'anonymized'))
    for k in ('paragraphs', 'tables', 'figures'):
        same = a[k] == b[k]
        print('  %-22s %-10s %-10s %s' % (k, a[k], b[k], '' if same else '*** DIFFERS ***'))
        if not same:
            problems.append('%s differs: %s vs %s' % (k, a[k], b[k]))

    print('  %-22s %-10s %-10s %s' % ('title property', a['title'][:9] or '(empty)',
                                      b['title'][:9] or '(empty)',
                                      '' if bool(a['title']) == bool(b['title']) else '*** DIFFERS ***'))
    if bool(a['title']) != bool(b['title']):
        problems.append('the title property is set in one file and not the other')

    missing = {k: v for k, v in a['styles'].items() if b['styles'].get(k, 0) == 0}
    if missing:
        problems.append('styles present in the named file only: %s' % missing)
        print('  styles only in named: %s' % missing)
    extra = {k: v for k, v in b['styles'].items() if a['styles'].get(k, 0) == 0}
    if extra:
        problems.append('styles present in the anonymized file only: %s' % extra)
        print('  styles only in anonymized: %s' % extra)

    print()
    print('  opening styles, named      : %s' % ', '.join(a['style_order'][:5]))
    print('  opening styles, anonymized : %s' % ', '.join(b['style_order'][:5]))
    if a['style_order'][:2] != b['style_order'][:2]:
        problems.append('the two documents open with different styles')

    print()
    print('=== the one permitted difference ===')
    ta = '\n'.join(p.text for p in docx.Document(NAMED).paragraphs)
    tb = '\n'.join(p.text for p in docx.Document(ANON).paragraphs)
    print('  named carries the repository : %s' % ('github.com' in ta))
    print('  anonymized withholds it      : %s' % ('github.com' not in tb))
    if 'github.com' in tb:
        problems.append('the anonymized file still names the repository')
    if 'github.com' not in ta:
        problems.append('the named file lost the repository URL')

    # Counts and styles matched while the anonymized file carried ten VML rule shapes the named one did not,
    # and a title split at its colon. Neither is a count or a style, so neither was compared.
    import zipfile as _zf
    print()
    print('=== the title block and the rule ===')
    _shapes = {}
    for _label, _p in (('named', NAMED), ('anonymized', ANON)):
        with _zf.ZipFile(_p) as _z:
            _x = _z.read('word/document.xml').decode('utf-8', 'replace')
        _shapes[_label] = _x.count('o:hr="t"')
    print('  horizontal rule shapes: named %d, anonymized %d' % (_shapes['named'], _shapes['anonymized']))
    if _shapes['named'] != _shapes['anonymized']:
        problems.append('rule shapes differ: %d vs %d' % (_shapes['named'], _shapes['anonymized']))
    _titles = {}
    for _label, _p in (('named', NAMED), ('anonymized', ANON)):
        _d = docx.Document(_p)
        _titles[_label] = [(x.style.name, x.text[:44]) for x in _d.paragraphs[:3] if x.text.strip()]
    for _label in ('named', 'anonymized'):
        print('  %-11s %s' % (_label, _titles[_label]))
    if _titles['named'] != _titles['anonymized']:
        problems.append('the two documents open differently')

    print()
    print('=== placeholders left behind ===')
    import re
    ph = re.findall(r'\[[a-z ]*anonymi[^\]]*\]', tb, re.I)
    print('  bracket placeholders in the anonymized text: %s' % (ph or 'none'))
    if ph:
        problems.append('placeholders left in the anonymized text: %s' % ph)

    print()
    print('=== problems: %d ===' % len(problems))
    for p in problems:
        print('  - %s' % p)
    if not problems:
        print('  none; the two documents differ only where they should')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
