"""Check whether the mathematics renders in the PDF, since the Word defect may have a twin there.

The Word document was converting every formula to its own source text, and nothing noticed because a
formula written as source text is still text. The PDF is produced by a different route, through pandoc
to LaTeX and then through pdflatex, so it may or may not share the defect. Reading the rendered text is
the only way to tell: if a formula has failed, its markup appears in the extracted text where the
formula should be.
"""
import io
import os
import re
import subprocess

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PDF = os.path.join(P, 'paper', 'latex', 'paperA_R1R2.pdf')
TXT = os.path.join(P, 'paper', 'latex', 'paperA_R1R2.txt')
TEX = os.path.join(P, 'paper', 'latex', 'paperA_R1R2.tex')


def main():
    subprocess.run(['pdftotext', PDF, TXT], capture_output=True)
    t = io.open(TXT, encoding='utf-8', errors='ignore').read()
    s = io.open(TEX, encoding='utf-8').read()

    print('=== the tex source ===')
    for pat, label in ((r'\\\(', 'inline math delimiters'), (r'\$\$', 'display delimiters'),
                       (r'\\begin\{equation', 'equation environments'),
                       (r'\\begin\{align', 'align environments'),
                       (r'\\text\{', 'text macros'), (r'\\frac', 'fractions')):
        print('  %-24s %d' % (label, len(re.findall(pat, s))))

    print()
    print('=== the rendered PDF text ===')
    for pat, label in ((r'\$', 'literal dollar signs'), (r'\\text\{', 'text macros'),
                       (r'\\frac', 'fractions'), (r'\\mid', 'mid macro'),
                       (r'\\mathcal', 'mathcal')):
        print('  %-24s %d' % (label, len(re.findall(pat, t))))

    print()
    print('--- the definitions passage, as rendered in the PDF ---')
    i = t.find('group-relevant passages that concern')
    if i > 0:
        print('  %s' % ' '.join(t[i:i + 320].split()))
    else:
        j = t.find('group composition')
        print('  %s' % (' '.join(t[j:j + 360].split()) if j > 0 else 'not found'))

    print()
    print('--- a display formula, as rendered ---')
    for probe in ('P', 'drift'):
        pass
    k = t.find('R1 drift')
    if k > 0:
        print('  %s' % ' '.join(t[k:k + 260].split()))

    print()
    verdict = []
    if t.count('$') == 0:
        verdict.append('no literal dollar signs in the PDF')
    else:
        verdict.append('LITERAL DOLLARS PRESENT: %d' % t.count('$'))
    if t.count('\\text{') == 0 and t.count('\\frac') == 0:
        verdict.append('no LaTeX markup in the PDF')
    else:
        verdict.append('LATEX MARKUP PRESENT')
    for v in verdict:
        print('  %s' % v)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
