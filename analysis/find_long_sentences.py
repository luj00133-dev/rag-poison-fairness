"""Find the prose sentences that are too long, excluding tables, code and formulae.

Editor comment 6 asks for thorough copy editing with the reason stated: "many of the IP&M audience
members are not native English speakers, so the manuscript must be accessible to them." Sentence
length is the dominant obstacle to accessibility, more than vocabulary, so the polish targets it
first.

The measurement is deliberately narrow. Tables and code blocks are excluded because their line
length says nothing about readability; display mathematics is excluded for the same reason; and
inline formulae are blanked so a sentence is not counted as long merely for containing notation. What
remains is prose a reader has to parse linearly, and that is what the threshold applies to.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')


def prose_only(md):
    lines = []
    in_code = False
    for line in md.split('\n'):
        s = line.strip()
        if s.startswith('```'):
            in_code = not in_code
            continue
        if in_code:
            continue
        if s.startswith('|'):          # table rows
            continue
        if s.startswith('$$') or s.startswith('\\['):
            continue
        if re.match(r'^\[\d+\] ', s):  # reference entries
            continue
        if s.startswith('#'):
            continue
        lines.append(line)
    text = ' '.join(lines)
    text = re.sub(r'\$[^$]*\$', 'X', text)            # inline formulae
    text = re.sub(r'\[[^\]]*\]\([^)]*\)', 'X', text)  # links and images
    return text


def main():
    md = io.open(MD, encoding='utf-8').read()
    text = prose_only(md)
    sentences = [s.strip() for s in re.split(r'(?<=[.!?])\s+', text) if len(s.split()) > 3]
    lens = [len(s.split()) for s in sentences]
    long50 = [(len(s.split()), s) for s in sentences if len(s.split()) > 50]
    long70 = [(n, s) for n, s in long50 if n > 70]

    print('prose sentences: %d   mean %.1f words   median %d'
          % (len(sentences), sum(lens) / len(lens), sorted(lens)[len(lens) // 2]))
    print('over 50 words: %d   over 70: %d' % (len(long50), len(long70)))
    print()
    print('--- the longest 12 prose sentences ---')
    for n, s in sorted(long50, key=lambda x: -x[0])[:12]:
        print()
        print('[%3d] %s' % (n, ' '.join(s.split())))

    # where are they concentrated?
    print()
    print('--- concentration by section ---')
    parts = re.split(r'^(## .*)$', md, flags=re.M)
    cur = '(front)'
    counts = {}
    for chunk in parts:
        if chunk.startswith('## '):
            cur = chunk[3:40]
            continue
        t = prose_only(chunk)
        k = sum(1 for s in re.split(r'(?<=[.!?])\s+', t) if len(s.split()) > 50)
        counts[cur] = counts.get(cur, 0) + k
    for k, v in sorted(counts.items(), key=lambda x: -x[1]):
        if v:
            print('  %-42s %d' % (k, v))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
