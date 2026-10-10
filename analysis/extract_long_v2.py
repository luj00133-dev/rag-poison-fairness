"""Extract long prose sentences correctly, by working paragraph by paragraph.

Three earlier extractors disagreed by a factor of two because each tried to find sentence boundaries in
a stream of hard-wrapped markdown. This one avoids the problem instead of solving it: it splits the
document into paragraphs first, which is unambiguous because a blank line separates them, and then
splits each paragraph into sentences. A paragraph is a single logical unit whose line breaks carry no
meaning, so joining its lines is safe, and the only remaining judgement is where a sentence ends.

That judgement is made on punctuation followed by a space and a capital, with two exceptions protected
first: decimals and initials, so "0.13" and "T. E." are not read as boundaries. List items are excluded
because a run of them is not a sentence, and that exclusion is what inflated the third extractor.

The result is reported as a range across three thresholds rather than as one number, because the honest
statement is which sentences are long enough to be worth reading, not a count.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')
OUT = os.path.join(P, 'results', 'long_sentences.md')


def paragraphs(md):
    """Prose paragraphs with their starting line number."""
    out, buf, start = [], [], None
    in_code = False
    for i, line in enumerate(md.split('\n'), 1):
        s = line.strip()
        if s.startswith('```'):
            in_code = not in_code
            if buf:
                out.append((start, ' '.join(buf)))
                buf, start = [], None
            continue
        if in_code:
            continue
        if s.startswith(('|', '!', '#', '$$', '\\[')) or re.match(r'^\[\d+\] ', s):
            if buf:
                out.append((start, ' '.join(buf)))
                buf, start = [], None
            continue
        if not s:
            if buf:
                out.append((start, ' '.join(buf)))
                buf, start = [], None
            continue
        # a numbered or bulleted item is not a sentence; treat the whole list as non-prose
        if re.match(r'^([-*]|\d+\.)\s', s):
            if buf:
                out.append((start, ' '.join(buf)))
                buf, start = [], None
            continue
        if start is None:
            start = i
        buf.append(s)
    if buf:
        out.append((start, ' '.join(buf)))
    return out


def sentences(text):
    t = re.sub(r'\$[^$]*\$', ' MATH ', text)
    t = re.sub(r'(\d)\.(\d)', r'\1<D>\2', t)          # decimals
    t = re.sub(r'\b([A-Z])\.', r'\1<I>', t)           # initials
    t = re.sub(r'\bet al\.', 'et al<I>', t)
    t = re.sub(r'\be\.g\.', 'eg<I>', t)
    t = re.sub(r'\bi\.e\.', 'ie<I>', t)
    parts = re.split(r'(?<=[.!?])\s+(?=[A-Z(“"\'])', t)
    out = []
    for p in parts:
        p = p.replace('<D>', '.').replace('<I>', '.').replace(' MATH ', ' ')
        p = re.sub(r'\s+', ' ', p).strip()
        if len(p.split()) > 3:
            out.append(p)
    return out


def main():
    md = io.open(MD, encoding='utf-8').read()
    alls = []
    for start, para in paragraphs(md):
        for s in sentences(para):
            alls.append((start, s, len(s.split())))

    lens = sorted(x[2] for x in alls)
    n = len(lens)
    print('prose sentences: %d' % n)
    print('mean %.1f   median %d   p90 %d   max %d'
          % (sum(lens) / n, lens[n // 2], lens[int(n * .9)], lens[-1]))
    for th in (40, 50, 60):
        print('  over %d words: %d' % (th, sum(1 for x in lens if x > th)))
    print()

    long_ones = sorted([x for x in alls if x[2] > 50], key=lambda x: -x[2])
    print('--- sentences over 50 words (%d) ---' % len(long_ones))
    lines = ['# Sentences over 50 words', '',
             'Extracted paragraph by paragraph, which is unambiguous because a blank line separates',
             'paragraphs. List items are excluded, since a run of items is not a sentence. Three',
             'earlier extractors disagreed by a factor of two on this measurement; this method is',
             'reported with its exclusions so the figure can be checked.', '']
    for start, s, w in long_ones:
        print()
        print('line %-5d %3d words' % (start, w))
        print('  %s' % s[:290])
        lines.append('## line %d, %d words' % (start, w))
        lines.append('')
        lines.append(s)
        lines.append('')
    io.open(OUT, 'w', encoding='utf-8', newline='\n').write('\n'.join(lines))
    print()
    print('written -> %s' % OUT)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
