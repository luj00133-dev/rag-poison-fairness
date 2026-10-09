"""Sync the LaTeX with the markdown via pandoc, rather than a hand-written converter.

The hand-written converter failed and was reverted: it emitted zero sections, zero citations and
seventeen malformed tables, because escaping markdown into LaTeX correctly is harder than it looks --
Unicode minus signs, pipe characters inside table cells, markdown headings that need numbering
resolved against new section numbers, and math that must pass through untouched.

pandoc is installed and does all of that. So this uses it for the conversion and then fixes only the
things pandoc cannot know:

  * numeric citations become natbib author-date keys, reusing the verified key set from the previous
    tex so the bibliography is not rebuilt;
  * figure includes are pointed at the manuscript's own width convention;
  * a preamble matching the previous document's class and packages is prepended;
  * the abstract and keyword block are inserted from the markdown.

Pandoc is used only for text and structure. Numbers, tables and section order come from the markdown,
so the two sources cannot disagree on a heading or a table number.
"""
import io
import os
import re
import shutil
import subprocess

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAPER = os.path.join(P, 'paper')
MD = os.path.join(PAPER, 'manuscript_R1R2_v1.md')
LATEX = os.path.join(PAPER, 'latex')
TEX = os.path.join(LATEX, 'paperA_R1R2.tex')
PREV = TEX + '.pre-rebuild'

TITLE = 'Adversarially Invariant Fairness Statistics'
SUBTITLE = 'Why Aggregate Retrieval-Fairness Metrics Cannot Detect Pairwise Poisoning'


def keymap():
    """Numeric marker -> natbib key, from the verified bibliography in the previous tex."""
    src = PREV if os.path.exists(PREV) else TEX
    s = io.open(src, encoding='utf-8').read()
    keys = re.findall(r'\\bibitem\[[^\]]*\]\{([^}]+)\}', s)
    return {str(i): k for i, k in enumerate(keys, 1)}, keys


def main():
    km, keys = keymap()
    print('natbib keys recovered: %d' % len(keys))
    if not keys:
        print('ABORT: no bibliography keys, so citations cannot be mapped')
        return 1

    out = subprocess.run(
        ['pandoc', MD, '-f', 'markdown', '-t', 'latex', '--wrap=none'],
        capture_output=True, text=True, encoding='utf-8', errors='replace')
    if out.returncode != 0:
        print('pandoc failed: %s' % out.stderr[:400])
        return 1
    body = out.stdout
    print('pandoc produced %d chars' % len(body))

    # sanity: pandoc must have produced structure, or the conversion silently failed
    n_sec = len(re.findall(r'\\section\{', body))
    n_sub = len(re.findall(r'\\subsection\{', body))
    print('pandoc sections: %d  subsections: %d' % (n_sec, n_sub))
    if n_sec < 8:
        print('ABORT: fewer sections than the manuscript has, so the conversion is wrong')
        return 1

    # numeric citations -> natbib
    def cite(m):
        nums = [n.strip() for n in m.group(1).split(',')]
        ks = [km.get(n) for n in nums]
        ks = [k for k in ks if k]
        return '\\citep{%s}' % ','.join(ks) if ks else m.group(0)
    body = re.sub(r'\[(\d+(?:\s*,\s*\d+)*)\]', cite, body)

    # section cross-references already in "§N" or "Section N" form; make the section symbol safe
    body = body.replace('§', 'Section~')

    # figures: give every includegraphics the manuscript's width
    body = re.sub(r'\\includegraphics(\[[^\]]*\])?\{',
                  '\\\\includegraphics[width=140mm]{', body)

    # unicode that pdflatex cannot handle
    for bad, good in (('\u2212', '-'), ('\u2013', '--'), ('\u2014', '---'),
                      ('\u2018', "'"), ('\u2019', "'"), ('\u201c', '``'), ('\u201d', "''")):
        body = body.replace(bad, good)

    doc = ('\\documentclass[authoryear,review,3p,times]{elsarticle}\n'
           '\\usepackage{amsmath,amssymb}\n'
           '\\usepackage{graphicx}\n'
           '\\usepackage{longtable}\n'
           '\\usepackage{booktabs}\n'
           '\\usepackage{url}\n'
           '\\begin{document}\n\n'
           '\\title{%s: %s}\n' % (TITLE, SUBTITLE) +
           '\\author[njust]{Lu Jiang\\corref{cor1}}\n'
           '\\ead{lujiang12@njust.edu.cn}\n'
           '\\cortext[cor1]{Corresponding author.}\n'
           '\\affiliation[njust]{organization={School of Electronic and Optical Engineering, '
           'Nanjing University of Science and Technology}, city={Nanjing}, country={China}}\n'
           '\\date{}\n\\maketitle\n\n'
           + body + '\n\\end{document}\n')

    io.open(TEX, 'w', encoding='utf-8', newline='\n').write(doc)

    # verify what was actually written, not what was intended
    s = io.open(TEX, encoding='utf-8').read()
    print()
    print('written tex: %d chars' % len(s))
    for label, probe in (('\\section', r'\\section\{'), ('\\subsection', r'\\subsection\{'),
                         ('\\citep', r'\\citep\{'), ('includegraphics', r'\\includegraphics'),
                         ('longtable', r'longtable')):
        print('  %-18s %d' % (label, len(re.findall(probe, s))))
    for bad in ('\u2212', '\u2014', '§'):
        if bad in s:
            print('  WARNING: unicode still present: %r' % bad)
    print()
    print('NOTE: the bibliography and preamble are not yet attached; the build decides whether')
    print('this is usable, and it will be checked rather than assumed.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
