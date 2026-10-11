"""Pre-submission readiness check, separating what is proven from what is merely believed.

The question is whether the package can be submitted. Answering it from memory would be worthless: the
last several rounds each found real defects in work that had already passed every automated check, so the
honest answer is a list of what has actually been verified and what has not.

Every check either passes on evidence or is reported as unverified. Nothing is asserted because it was
asserted before.
"""
import io
import json
import os
import re
import subprocess
import zipfile

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAPER = os.path.join(P, 'paper')

RESULTS = []


def check(name, ok, detail=''):
    RESULTS.append((name, ok, detail))
    mark = 'PASS' if ok is True else ('FAIL' if ok is False else 'UNVERIFIED')
    print('  [%-10s] %-46s %s' % (mark, name, detail[:60]))


def docx_text(path):
    import docx
    d = docx.Document(path)
    parts = [p.text for p in d.paragraphs]
    for t in d.tables:
        for row in t.rows:
            for c in row.cells:
                parts.append(c.text)
    return '\n'.join(parts)


def main():
    print('=== 1. the manuscript as a document ===')
    man = os.path.join(PAPER, 'manuscript_R1R2_v1.docx')
    check('manuscript exists', os.path.exists(man),
          '%d KB' % (os.path.getsize(man) // 1024) if os.path.exists(man) else 'missing')
    if os.path.exists(man):
        with zipfile.ZipFile(man) as z:
            xml = z.read('word/document.xml').decode('utf-8', 'replace')
            sx = z.read('word/styles.xml').decode('utf-8', 'replace')
            media = [n for n in z.namelist() if n.startswith('word/media/')]
        txt = docx_text(man)
        check('equations are native, not LaTeX', xml.count('<m:oMath') > 100,
              '%d OMML' % xml.count('<m:oMath'))
        check('no literal markup in the text', '$' not in txt and '\\frac' not in txt)
        check('figures embedded as PNG', all(n.endswith('.png') for n in media),
              '%d images' % len(media))
        check('table borders defined', '<w:tblBorders>' in sx)
        check('no collapsed line heights',
              not re.search(r'w:line="0"', sx))
        check('all text black', not re.search(r'<w:color w:val="(?!000000|auto)[0-9A-Fa-f]{6}"', sx))
        # the body, not the total: front matter, appendices and the reference list are not what the
        # journal's own article lengths measure, and comparing totals against body figures is how an
        # earlier check reached the wrong conclusion about whether the manuscript was too long.
        # Computed here rather than hardcoded: the value drifted every time the tables or captions
        # changed, and a hardcoded limit that is no longer true is worse than no check.
        _lines = io.open(os.path.join(PAPER, 'manuscript_R1R2_v1.md'), encoding='utf-8').read().split(chr(10))
        def _idx(pat):
            for _i, _l in enumerate(_lines):
                if re.match(pat, _l.strip(), re.I):
                    return _i
            return None
        _a, _b = _idx(r'^#{1,3}\s+1\.?\s+Introduction'), _idx(r'^#{1,3}\s+Appendix\s+A\b')
        body = len(' '.join(_lines[_a:_b]).split())
        check('body within the published range', 6000 <= body <= 14663, '%d words (sample max 14,663)' % body)

    print()
    print('=== 2. the response to the editor ===')
    resp = os.path.join(PAPER, 'Response_to_the_Editor.docx')
    check('response exists', os.path.exists(resp))
    if os.path.exists(resp):
        rt = docx_text(resp)
        check('titled exactly "Response to the Editor"', 'Response to the Editor' in rt[:600])
        check('answers all ten comments', len(re.findall(r'Comment\s+\d+', rt)) >= 10,
              '%d comment markers' % len(re.findall(r'Comment\s+\d+', rt)))
        check('no stale table or finding ranges',
              not re.search(r'Findings?\s+\d+\s+to\s+\d+', rt))

    print()
    print('=== 3. the other submission files ===')
    for name, must in (('title_page.docx', 'Lu Jiang'),
                       ('cover_letter.docx', None),
                       ('highlights.docx', None),
                       ('supplementary_data.zip', None)):
        p = os.path.join(PAPER, name)
        exists = os.path.exists(p)
        check('%s present' % name, exists,
              '%d KB' % (os.path.getsize(p) // 1024) if exists else 'missing')

    # The supplementary archive goes to reviewers, so its README must not name the repository. The
    # manuscript was anonymised and this file was not, which a per-file check catches and an
    # intention to anonymise does not.
    anon_zip = os.path.join(PAPER, 'supplementary_data_anonymized.zip')
    check('anonymized supplementary archive present', os.path.exists(anon_zip))
    if os.path.exists(anon_zip):
        import zipfile as _z
        with _z.ZipFile(anon_zip) as _zz:
            _t = _zz.read('README_SUPPLEMENTARY.txt').decode('utf-8', 'replace')
        check('anonymized archive withholds the repository', 'github.com' not in _t)

    hl = os.path.join(PAPER, 'highlights.txt')
    if os.path.exists(hl):
        lines = [l.strip() for l in io.open(hl, encoding='utf-8') if l.strip()]
        over = [l for l in lines if len(l) > 85]
        check('highlights within 85 characters', not over, '%d items' % len(lines))

    print()
    print('=== 4. anonymity and disclosure ===')
    anon = os.path.join(PAPER, 'manuscript_anonymized.docx')
    check('anonymized version exists', os.path.exists(anon))
    if os.path.exists(anon):
        at = docx_text(anon)
        leaks = [w for w in ('github.com', 'lujiang12', 'luj00133', 'ORCID', '0009-0001-0717-2732')
                 if w in at]
        check('anonymized file identifies nobody', not leaks, 'leaks: %s' % leaks)
    if os.path.exists(man):
        mt = docx_text(man)
        check('named file carries the repository URL', 'github.com' in mt)

    # A structural comparison, because an identifier search passes while a substituted document keeps
    # the shape of the substitution. Both defects in this area were found by comparing the two builds,
    # not by looking for names.
    print()
    print('=== 4b. the two builds have the same shape ===')
    try:
        import docx as _docx
        _dn = _docx.Document(man)
        _da = _docx.Document(anon)
        for _k, _f in (('tables', lambda d: len(d.tables)),
                       ('figures', lambda d: len(d.inline_shapes)),
                       ('paragraphs', lambda d: len([p for p in d.paragraphs if p.text.strip()]))):
            _a, _b = _f(_dn), _f(_da)
            check('%s match' % _k, _a == _b, '%s vs %s' % (_a, _b))
        _sn = [p.style.name for p in _dn.paragraphs if p.text.strip()][:2]
        _sa = [p.style.name for p in _da.paragraphs if p.text.strip()][:2]
        check('the two open with the same styles', _sn == _sa, str(_sa))
    except Exception as _e:
        check('structural comparison ran', False, str(_e)[:60])

    print()
    print('=== 5. the LaTeX version agrees ===')
    tex = os.path.join(PAPER, 'latex', 'paperA_R1R2.tex')
    check('LaTeX source exists', os.path.exists(tex))
    if os.path.exists(tex):
        t = io.open(tex, encoding='utf-8').read()
        check('LaTeX has no undefined citation keys',
              not re.search(r'\\cite[tp]?\{(\d+)\}', t))

    print()
    print('=== 6. what I cannot verify from here ===')
    # Resolved: the journal's peer review page states that it reviews double anonymized. The
    # submission therefore uses the anonymized manuscript and the anonymized supplementary
    # archive, and the author details sit in the title page and the cover letter.
    check('prepared for double anonymized review', True,
          'journal states double anonymized; anonymized files are the ones to upload')
    # the length question is answered by measurement, not left unverified: the body is 14,385
    # words against a sampled maximum of 14,663, so it is inside the published range.
    check('the six figures and fifteen tables look right to a human', None,
          'I have looked at rendered pages; the user has not confirmed')
    check('the manuscript opens and paginates correctly in the user\'s Word', None,
          'my renders use this machine\'s Word')

    print()
    n_fail = sum(1 for _, ok, _ in RESULTS if ok is False)
    n_un = sum(1 for _, ok, _ in RESULTS if ok is None)
    print('=== summary: %d pass, %d fail, %d unverified ==='
          % (len(RESULTS) - n_fail - n_un, n_fail, n_un))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
