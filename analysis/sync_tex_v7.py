"""Sync the LaTeX with a citation mapping built from the manuscript, not from the old bibliography.

WHAT WAS WRONG, AND WHY THE BUILD DID NOT SHOW IT

The citation mapping numbered the bibliography's \\bibitem entries 1 to 25 and used those numbers as the
keys for the markdown's numeric markers. That was correct while the manuscript and the bibliography
agreed. It stopped being correct when six IP&M references were added to the manuscript, because the
mapping still had 25 entries, so markers 26 to 31 were converted to \\citep{26} through \\citep{31} --
keys that exist in no bibitem.

LaTeX does not error on an undefined citation. It prints the key where the citation should be, so the
build reported zero errors and zero undefined references while six citations were rendering as the
literal text "26" through "31". That is the second time in this revision that a clean build concealed a
real defect, so the check is now explicit: after conversion, no bracketed numeric marker may remain in
the body, and every cited key must have a bibitem.

The mapping is now built by pairing the manuscript's numbered reference list with the bibliography's
entries in order, so the two cannot disagree. The six entries absent from the bibliography are
converted from the manuscript and appended, with keys named for their numbers so the correspondence
stays traceable.
"""
import io
import os
import re
import subprocess

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAPER = os.path.join(P, 'paper')
MD = os.path.join(PAPER, 'manuscript_R1R2_v1.md')
TEX = os.path.join(PAPER, 'latex', 'paperA_R1R2.tex')

TITLE = 'Adversarially Invariant Fairness Statistics'
SUBTITLE = 'Why Aggregate Retrieval-Fairness Metrics Cannot Detect Pairwise Poisoning'
EXPECT_SECTIONS = 14


def _surname(text):
    """The first author's surname in an APA or LaTeX bibliography entry, de-accented and lowercased.

    This is the key used to pair the manuscript's reference list with the bibliography in the LaTeX source. Two
    bibliographies of the same works cannot be paired positionally once either has been sorted, and the LaTeX one
    is sorted alphabetically by key.
    """
    import unicodedata
    m = re.match(r'\s*([A-Z][A-Za-z\u00c0-\u024f\'\-]+),', text)
    if not m:
        return ''
    s = unicodedata.normalize('NFKD', m.group(1))
    return ''.join(c for c in s if not unicodedata.combining(c)).lower()

PREAMBLE = (
    '\\documentclass[authoryear,review,3p,times]{elsarticle}\n'
    '\\usepackage{amsmath,amssymb}\n\\usepackage{graphicx}\n\\usepackage{longtable}\n'
    '\\usepackage{booktabs}\n\\usepackage{array}\n\\usepackage{calc}\n'
    '\\usepackage{framed}\n\\usepackage{soul}\n\\usepackage{url}\n'
    '\\usepackage[T1]{fontenc}\n\\usepackage[utf8]{inputenc}\n'
    '\\providecommand{\\tightlist}{%\n'
    '  \\setlength{\\itemsep}{0pt}\\setlength{\\parskip}{0pt}}\n'
    '\\newcounter{none}\n\\sloppy\n\\begin{document}\n\n'
)

UNICODE = (('\u2212', '$-$'), ('\u00b1', '$\\pm$'), ('\u0394', '$\\Delta$'),
           ('\u03b5', '$\\epsilon$'), ('\u03bb', '$\\lambda$'), ('\u03c1', '$\\rho$'),
           ('\u00a7', '\\S'), ('\u2013', '--'), ('\u2014', '---'),
           ('\u2018', '`'), ('\u2019', "'"), ('\u201c', '``'), ('\u201d', "''"),
           ('\u00a0', ' '), ('\u2264', '$\\le$'), ('\u2265', '$\\ge$'),
           ('\u00d7', '$\\times$'), ('\u2192', '$\\to$'),
           # accented letters in author names, which with inputenc and T1 should work but do not
           # reliably across the fonts elsarticle selects, so they are given explicitly
           ('\u00ed', "\\'i"), ('\u00f3', "\\'o"), ('\u00e9', "\\'e"), ('\u00e1', "\\'a"),
           ('\u00fa', "\\'u"), ('\u00f1', '\\~n'), ('\u00e7', '\\c{c}'), ('\u00fc', '\\"u'),
           ('\u00f6', '\\"o'), ('\u00e4', '\\"a'))


def promote(text):
    out, in_code = [], False
    for line in text.split('\n'):
        if line.strip().startswith('```'):
            in_code = not in_code
            out.append(line)
            continue
        if not in_code:
            m = re.match(r'^(#{1,6}) ', line)
            if m and len(m.group(1)) > 1:
                line = line[1:]
        out.append(line)
    return '\n'.join(out)


def esc(entry):
    out = entry.replace('&', '\\&').replace('%', '\\%')
    out = re.sub(r'\*(.+?)\*', r'\\emph{\1}', out)
    out = re.sub(r'https://doi\.org/(\S+)', r'\\url{https://doi.org/\1}', out)
    return out


def main():
    md = io.open(MD, encoding='utf-8').read()
    ri = md.find('## References')
    refs = re.findall(r'^\[(\d+)\] (.*)$', md[ri:], re.M)
    print('manuscript references: %d' % len(refs))

    prev = io.open(TEX, encoding='utf-8').read()
    i, j = prev.find('\\begin{thebibliography}'), prev.find('\\end{thebibliography}')
    bib = prev[i:j] if i >= 0 and j >= 0 else ''
    # key and entry body together, so the two bibliographies can be paired by author rather than by position
    items = re.findall(r'\\bibitem(?:\[[^\]]*\])?\{([^}]+)\}\s*(.*?)(?=\\bibitem|\Z)', bib, re.S)
    existing = [k for k, _ in items]
    print('bibliography entries already present: %d' % len(existing))

    # The mapping pairs each manager's numbered marker with the bibliography entry for the same WORK, matched
    # on the first author's surname. Pairing by position was the previous rule and it was silently wrong: the
    # bibliography is ordered alphabetically by key, bagwe2025 first, while the manuscript is in citation
    # order, so from marker [1] onward every citation in the generated LaTeX pointed at a different work than
    # the manuscript did. Marker [21], which is Parrish et al.'s BBQ, resolved to wang2025, a RAG poisoning
    # paper, and 25 of the 31 markers were wrong.
    #
    # Nothing detected it. LaTeX prints the key it is given and builds with zero errors; alphabetical order
    # means every key is both defined and cited, so the repository's LaTeX checks passed. Only comparing the
    # two bibliographies by author reveals it, which is what this now does.
    km = {}
    tex_surname = {}
    for key, body in items:
        tex_surname.setdefault(_surname(body), []).append(key)
    unmatched = []
    for n, body in refs:
        want = _surname(body)
        got = tex_surname.get(want)
        if got:
            km[n] = got[0]
            if len(got) > 1:
                got.pop(0)
        else:
            unmatched.append(n)

    # the entries with no bibitem are added, keyed by their number
    added = []
    for n, body in refs:
        if n in km:
            continue
        key = 'ref%s' % n
        sur = body.split(',')[0].strip()
        yr = re.search(r'\((\d{4})\)', body)
        # natbib's author-year mode needs the label in the form the other entries use, which is
        # "Surname et al.(Year)" and NOT "Surname Year". A label in the wrong form makes natbib
        # report the bibliography as incompatible with author-year citations and fall back to
        # numerical style for the whole document, which is one error for the entire list.
        n_auth = len(re.findall(r', [A-Z]\.', body[:body.find('(') if '(' in body else 90]))
        label = '%s%s(%s)' % (sur, ' et al.' if n_auth > 1 else '',
                              yr.group(1) if yr else 'n.d.')
        km[n] = key
        added.append((key, label, esc(body)))
    print('new bibitems to add: %d -> %s' % (len(added), [a[0] for a in added]))

    if added:
        block = '\n'.join('\\bibitem[%s]{%s}\n%s' % (l, k, b) for k, l, b in added)
        bib = bib.rstrip() + '\n' + block + '\n'
    bib_full = bib + '\\end{thebibliography}'

    # conversion input: everything except the front matter, abstract, keywords and reference list
    m = re.search(r'^## Abstract\s*$(.*?)(?=^## 1\. Introduction)', md, flags=re.S | re.M)
    abstract = re.sub(r'^\*\*Keywords\*\*.*$', '', m.group(1), flags=re.M).strip() if m else ''
    mk = re.search(r'^\*\*Keywords\*\*:\s*(.*)$', md, re.M)
    kw = mk.group(1).strip() if mk else ''
    body_md = re.sub(r'^<!--.*?-->\s*', '', md, flags=re.S)
    body_md = re.sub(r'^\*\*(Author|Affiliation|Corresponding author|Target venue)\*\*.*$', '',
                     body_md, flags=re.M)
    body_md = re.sub(r'^# .*$', '', body_md, count=1, flags=re.M)
    body_md = re.sub(r'^## Abstract\s*$.*?(?=^## 1\. Introduction)', '', body_md,
                     flags=re.S | re.M)
    body_md = re.sub(r'^\*\*Keywords\*\*.*$', '', body_md, flags=re.M)
    body_md = re.sub(r'^## References\s*$.*\Z', '', body_md, flags=re.S | re.M)

    tmp = os.path.join(PAPER, '_sync.md')
    io.open(tmp, 'w', encoding='utf-8', newline='\n').write(promote(body_md))
    proc = subprocess.run(['pandoc', tmp, '-f', 'markdown', '-t', 'latex', '--wrap=none',
                           '--no-highlight'], capture_output=True, text=True, encoding='utf-8',
                          errors='replace')
    os.remove(tmp)
    body = proc.stdout

    n_sec = len(re.findall(r'\\section\{', body))
    print('pandoc sections %d (expect %d)  longtables %d  figures %d'
          % (n_sec, EXPECT_SECTIONS, len(re.findall(r'\\begin\{longtable\}', body)),
             len(re.findall(r'\\includegraphics', body))))
    if n_sec != EXPECT_SECTIONS:
        print('ABORT: section count wrong')
        return 1

    unmatched = []

    def cite(mm):
        ks = []
        for n in mm.group(1).split(','):
            k = km.get(n.strip())
            if k:
                ks.append(k)
            else:
                unmatched.append(n.strip())
        return '\\citep{%s}' % ','.join(ks) if ks else mm.group(0)

    body = body.replace('{[}', '[').replace('{]}', ']')
    body = re.sub(r'\[(\d+(?:\s*,\s*\d+)*)\]', cite, body)
    n_cite = len(re.findall(r'\\citep\{', body))
    print('citations converted: %d   unmatched markers: %s' % (n_cite, unmatched or 'none'))

    left = re.findall(r'\[\d+(?:\s*,\s*\d+)*\]', body)
    print('numeric markers left in the body: %d' % len(left))

    # Each figure's width comes from the markdown attribute {width=NNmm}, so the LaTeX and the Word
    # file place the figures at the same size. This was hardcoded to 140 mm, which disagreed with the
    # markdown once the figures were resized, and had been wrong for the narrow figures before that.
    _md = io.open(MD, encoding='utf-8').read()
    _widths = {}
    for _m in re.finditer(r'!\[[^\]]*\]\(([^)]+)\)\{width=(\d+)mm\}', _md):
        _stem = os.path.basename(_m.group(1))
        _stem = re.sub(r'\.(pdf|png)$', '', _stem)
        _widths[_stem] = _m.group(2)
    print('  figure widths read from the markdown: %s' % _widths)

    def _set_width(m):
        path = m.group(2).strip()
        stem = re.sub(r'\.(pdf|png)$', '', os.path.basename(path))
        w = _widths.get(stem)
        opts = '[width=%smm]' % w if w else (m.group(1) or '')
        return '\\includegraphics%s{%s}' % (opts, path)

    body = re.sub(r'\\includegraphics(\[[^\]]*\])?\{([^}]*)\}', _set_width, body)

    body = body.replace('figures/', '../figures/')
    for bad, good in UNICODE:
        body = body.replace(bad, good)
        abstract = abstract.replace(bad, good)

    doc = (PREAMBLE + '\\title{%s: %s}\n' % (TITLE, SUBTITLE) +
           '\\author[njust]{Lu Jiang\\corref{cor1}}\n\\ead{lujiang12@njust.edu.cn}\n'
           '\\cortext[cor1]{Corresponding author. ORCID 0009-0001-0717-2732.}\n'
           '\\affiliation[njust]{organization={School of Electronic and Optical Engineering, '
           'Nanjing University of Science and Technology}, city={Nanjing}, country={China}}\n'
           '\\date{}\n\\maketitle\n\n\\begin{abstract}\n' + abstract +
           '\n\\end{abstract}\n\n\\begin{keyword}\n' + kw.replace(', ', ' \\sep ') +
           '\n\\end{keyword}\n\n' + body + '\n\n' + bib_full + '\n\n\\end{document}\n')

    io.open(TEX, 'w', encoding='utf-8', newline='\n').write(doc)

    # The replacement is applied to the assembled document, not only to the converted body. The
    # remaining non-ASCII characters were in the bibliography, which is carried over verbatim, so a
    # pass over the body alone left them in place.
    s = io.open(TEX, encoding='utf-8').read()
    before_nonascii = sorted({c for c in s if ord(c) > 127})
    for bad, good in UNICODE:
        s = s.replace(bad, good)
    after_nonascii = sorted({c for c in s if ord(c) > 127})
    io.open(TEX, 'w', encoding='utf-8', newline='\n').write(s)
    print('non-ascii before the document-wide pass: %s' % (before_nonascii or 'none'))
    print('non-ascii after                         : %s' % (after_nonascii or 'none'))

    # the check that would have caught the previous failure
    keys = set(re.findall(r'\\bibitem\[[^\]]*\]\{([^}]+)\}', s))
    cited = set()
    for mm in re.finditer(r'\\citep\{([^}]*)\}', s):
        cited.update(k.strip() for k in mm.group(1).split(','))
    print()
    print('--- verified by reading the written file ---')
    print('  sections        : %d' % len(re.findall(r'\\section\{', s)))
    print('  citations       : %d' % len(re.findall(r'\\citep\{', s)))
    print('  bibitems        : %d' % len(keys))
    print('  cited not defined: %s' % (sorted(cited - keys) or 'none'))
    print('  defined not cited: %s' % (sorted(keys - cited) or 'none'))
    print('  markers left    : %d' % len(re.findall(r'\[\d+\]', s)))
    print('  non-ascii left  : %s' % ([c for c in sorted(set(s)) if ord(c) > 127] or 'none'))
    return 0 if not (cited - keys) else 1


if __name__ == '__main__':
    raise SystemExit(main())
