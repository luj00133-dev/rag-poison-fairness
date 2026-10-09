"""Extract long prose sentences correctly, splitting on sentence boundaries within lines.

The previous extractor reported "sentences" of 353 and 280 words, which are paragraphs rather than
sentences. The flaw: it closed a sentence only when a physical LINE ended in terminal punctuation, so
a paragraph whose sentences share a line became one unit, and a paragraph rendered across several
lines with punctuation only at the end became another. Both inflate the count and make the list
useless for editing.

This version joins the prose to a continuous stream per paragraph, then splits on sentence boundaries
wherever they fall, including mid-line. It also excludes figure captions, which arrive as image alt
text and are not sentences to be split, and the submission-artefact block.

The measurement this produces is what the accessibility claim rests on, so it is worth getting right:
the earlier figures of "37 over 50 words" and later "32" were computed from the flawed grouping and
are therefore unreliable. Whatever this reports replaces both.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')


def paragraphs(md):
    """Yield (start_line, text) for prose paragraphs, with tables, code, maths and captions removed."""
    lines = md.split('\n')
    out = []
    buf, start = [], None
    in_code = False
    for i, line in enumerate(lines):
        s = line.strip()
        if s.startswith('```'):
            in_code = not in_code
            buf, start = [], None
            continue
        if in_code:
            continue
        # a caption or a figure include: not prose to split
        if s.startswith('![') or re.match(r'^\[\d+\] ', s) or s.startswith('|') \
                or s.startswith(('$$', '\\[', '#')) or s.startswith('*Figure'):
            if buf:
                out.append((start, ' '.join(buf)))
                buf, start = [], None
            continue
        if not s:
            if buf:
                out.append((start, ' '.join(buf)))
                buf, start = [], None
            continue
        if start is None:
            start = i + 1
        # remove image alt text embedded mid-paragraph
        s = re.sub(r'!\[[^\]]*\]\([^)]*\)(\{[^}]*\})?', ' ', s)
        buf.append(s)
    if buf:
        out.append((start, ' '.join(buf)))
    return out


def sentences(text):
    """Split on sentence boundaries wherever they occur, not only at line ends."""
    text = re.sub(r'\$[^$]*\$', ' MATH ', text)
    text = re.sub(r'\((\d+(?:,\s*\d+)*)\)', r'[CITE\1]', text)
    # protect decimals, abbreviations and initials from being treated as boundaries
    text = re.sub(r'(\d)\.(\d)', r'\1DOT\2', text)
    text = re.sub(r'\b([A-Z])\.', r'\1DOT', text)
    text = re.sub(r'\bet al\.', 'et alDOT', text)
    text = re.sub(r'\be\.g\.', 'egDOT', text)
    protected = re.sub(r'(\b[A-Za-z]{2,4})\.(\s)', r'\1DOT\2', text)
    parts = re.split(r'(?<=[.!?])\s+(?=[A-Z(“"\'])', protected)
    out = []
    for p in parts:
        p = p.replace('DOT', '.').replace(' MATH ', ' ')
        p = re.sub(r'\[CITE([^\]]*)\]', r'(\1)', p)
        p = re.sub(r'\s+', ' ', p).strip()
        if p:
            out.append(p)
    return out


def main():
    md = io.open(MD, encoding='utf-8').read()
    all_s = []
    for start, para in paragraphs(md):
        for s in sentences(para):
            if len(s.split()) > 3:
                all_s.append((start, s))
    lens = sorted(len(s.split()) for _, s in all_s)
    n = len(lens)
    long50 = [(a, s) for a, s in all_s if len(s.split()) > 50]
    long70 = [(a, s) for a, s in long50 if len(s.split()) > 70]
    print('prose sentences: %d' % n)
    print('mean %.1f  median %d  p90 %d' % (sum(lens) / n, lens[n // 2], lens[int(n * 0.9)]))
    print('over 50 words: %d   over 70: %d' % (len(long50), len(long70)))
    print()
    print('--- longest 10, with source line ---')
    for a, s in sorted(long50, key=lambda x: -len(x[1].split()))[:10]:
        print()
        print('line %-5d %3d words' % (a, len(s.split())))
        print('  %s' % s[:250])
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
