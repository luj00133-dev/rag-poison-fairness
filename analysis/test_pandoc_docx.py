"""Test whether pandoc can replace the docx renderer, rather than only supplying the mathematics.

The current renderer produces a document whose formulas are raw LaTeX: 274 literal dollar signs and 29
instances of markup like \\frac and \\text, with zero equation objects. Pandoc converts the same markup
into OMML equations directly, which was confirmed on a test file.

But pandoc is a general converter and the current renderer was written for this manuscript: it resolves
figure paths, sizes images, builds tables, and skips the submission-artefact front matter. So the
question is not whether pandoc handles maths, which it does, but whether it also handles the rest well
enough to justify replacing a renderer that already works everywhere except the maths.

This builds the document both ways and compares what each contains, so the decision rests on counts
rather than on expectation.
"""
import io
import os
import re
import subprocess
import zipfile

import docx

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAPER = os.path.join(P, 'paper')
MD = os.path.join(PAPER, 'manuscript_R1R2_v1.md')
CURRENT = os.path.join(PAPER, 'manuscript_R1R2_v1.docx')
TRIAL = os.path.join(PAPER, '_pandoc_trial.docx')
STAGE = os.path.join(PAPER, '_pandoc_stage')


def omath(path):
    with zipfile.ZipFile(path) as z:
        xml = z.read('word/document.xml').decode('utf-8', 'replace')
    return xml.count('<m:oMath')


def survey(path):
    d = docx.Document(path)
    parts = [p.text for p in d.paragraphs]
    for t in d.tables:
        for row in t.rows:
            for c in row.cells:
                parts.append(c.text)
    txt = '\n'.join(parts)
    return {
        'paragraphs': len(d.paragraphs),
        'figures': len(d.inline_shapes),
        'tables': len(d.tables),
        'omml': omath(path),
        'dollars': txt.count('$'),
        'frac': txt.count(chr(92) + 'frac') + txt.count(chr(92) + 'text'),
        'words': len(txt.split()),
        'bytes': os.path.getsize(path),
    }


def main():
    # stage the markdown beside a figures directory so relative paths resolve
    if os.path.exists(STAGE):
        import shutil
        shutil.rmtree(STAGE)
    os.makedirs(STAGE)
    md = io.open(MD, encoding='utf-8').read()
    io.open(os.path.join(STAGE, 'ms.md'), 'w', encoding='utf-8', newline='\n').write(md)
    figs = os.path.join(PAPER, 'figures')
    if os.path.isdir(figs):
        import shutil
        shutil.copytree(figs, os.path.join(STAGE, 'figures'))

    proc = subprocess.run(['pandoc', os.path.join(STAGE, 'ms.md'), '-o', TRIAL,
                           '--resource-path', STAGE],
                          capture_output=True, text=True, encoding='utf-8', errors='replace')
    print('pandoc returncode: %s' % proc.returncode)
    if proc.stderr.strip():
        print('stderr: %s' % proc.stderr.strip()[:300])
    if not os.path.exists(TRIAL):
        print('ABORT: pandoc produced no file')
        return 1

    a, b = survey(CURRENT), survey(TRIAL)
    print()
    print('%-16s %12s %12s' % ('', 'current', 'pandoc'))
    print('-' * 42)
    for k in ('paragraphs', 'words', 'figures', 'tables', 'omml', 'dollars', 'frac', 'bytes'):
        print('%-16s %12s %12s' % (k, a[k], b[k]))

    print()
    print('--- reading the pandoc trial ---')
    d = docx.Document(TRIAL)
    txt = '\n'.join(p.text for p in d.paragraphs)
    i = txt.find('group-relevant')
    if i > 0:
        print('  definitions passage: %s' % ' '.join(txt[max(0, i - 200):i + 120].split())[:330])
    print()
    print('  headings found in the trial:')
    for p in d.paragraphs[:40]:
        if p.style.name.startswith('Heading') and p.text.strip():
            print('    %-10s %s' % (p.style.name, p.text.strip()[:60]))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
