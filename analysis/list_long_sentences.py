"""List the remaining long prose sentences as they appear in the source, with their location.

The previous pass failed on three of five edits because the scanner reassembles sentences across the
markdown's hard line breaks, so a sentence it reports does not exist as a contiguous string in the
file. This extracts each one in a form that can be acted on: the reconstructed sentence for reading,
plus the line range it occupies so a replacement can be applied by position rather than by literal
match.

Ordered longest first, and grouped by section so the pass can be done in batches that each end at a
verifiable point.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')


def prose_lines(md):
    """Index and text of lines that carry prose, skipping tables, code, maths and references."""
    keep = []
    in_code = False
    for i, line in enumerate(md.split('\n')):
        s = line.strip()
        if s.startswith('```'):
            in_code = not in_code
            continue
        if in_code or s.startswith(('|', '$$', '\\[')) or re.match(r'^\[\d+\] ', s):
            continue
        if s.startswith('#') or not s:
            continue
        keep.append((i, line))
    return keep


def sentences_with_lines(md):
    """Rebuild sentences from wrapped lines, tracking the line span each occupies."""
    keep = prose_lines(md)
    out = []
    cur, start, _end = [], None, None
    for idx, line in keep:
        if start is None:
            start = idx
        cur.append(line.strip())
        text = ' '.join(cur)
        if re.search(r'[.!?]["\')\]]?$', text):
            out.append((text, start, idx))
            cur, start = [], None
    if cur:
        out.append((' '.join(cur), start, keep[-1][0]))
    return out


def main():
    md = io.open(MD, encoding='utf-8').read()
    sents = sentences_with_lines(md)
    long_ones = [(s, a, b) for s, a, b in sents if len(s.split()) > 50]
    long_ones.sort(key=lambda x: -len(x[0].split()))
    print('prose sentences >50 words: %d' % len(long_ones))
    print()
    for n, (s, a, b) in enumerate(long_ones, 1):
        clean = re.sub(r'\$[^$]*\$', '<math>', s)
        clean = re.sub(r'\[[^\]]*\]\([^)]*\)', '<link>', clean)
        print('%2d. lines %4d-%-4d  %3d words' % (n, a + 1, b + 1, len(s.split())))
        print('    %s' % ' '.join(clean.split())[:300])
        print()
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
