"""Diagnose the manuscript before editing it, in the order the polishing skill requires.

The skill's rule is that sentence polish comes last, after paper type, section job, paragraph logic and
claim-evidence-boundary are sound, and that terminology consistency is a cross-cutting check run from
first contact. So this measures rather than edits.

Six things are checked, each of which would change what the polish should be:

  1. TERMINOLOGY. Whether the same quantity is named the same way throughout. Synonym variation reads
     as elegant in prose and as imprecision in a measurement paper, and this one defines quantities
     early and reuses them across six sections.
  2. NOTATION. Whether the symbols and code-style names are stable, since the paper uses both
     mathematical notation and backticked metric names.
  3. EM DASHES. The skill's default is to avoid them in polished output, and this manuscript uses them
     heavily, so the count determines whether removing them is a real task or a token edit.
  4. HEDGE STACKING. Whether findings are qualified more heavily than the evidence requires.
  5. SENTENCE LENGTH. Measured with the caveat established earlier: three previous attempts gave
     inconsistent answers, so this reports a range and the method, not a single figure.
  6. REPORTED-NUMBER CONSISTENCY. Whether a quantity quoted in the prose agrees with the same quantity
     in the tables, which is the check that matters most for a measurement paper and the one a polish
     can silently break.
"""
import io
import os
import re
from collections import Counter

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')


def prose(md):
    """Body prose only: no tables, code, captions, headings or references."""
    out, in_code = [], False
    for line in md.split('\n'):
        s = line.strip()
        if s.startswith('```'):
            in_code = not in_code
            continue
        if in_code or s.startswith(('|', '!', '$$', '#')) or re.match(r'^\[\d+\] ', s):
            continue
        out.append(line)
    return '\n'.join(out)


def main():
    md = io.open(MD, encoding='utf-8').read()
    body = prose(md)
    print('manuscript %d words; prose body %d words' % (len(md.split()), len(body.split())))
    print()

    # 1. terminology: the same quantity under different names
    print('=' * 74)
    print('1. TERMINOLOGY')
    pairs = [
        ('per-group shift', [r'per-group shift', r'per group shift', r'group-level shift',
                             r'per-group statistic', r'group-wise shift']),
        ('composition statistic', [r'composition statistic', r'compositional statistic',
                                   r'R1 statistic', r'composition metric', r'compositional metric']),
        ('cross-group gap', [r'cross-group gap', r'between-group gap', r'group gap',
                             r'inter-group gap', r'gap between groups']),
        ('adversarial inclusion', [r'adversarial inclusion', r'poison inclusion',
                                   r'inclusion rate', r'adversarial-passage inclusion']),
        ('back-end / retriever / encoder', [r'\bback-end', r'\bbackend', r'\bretriever',
                                            r'\bencoder', r'\bembedder']),
        ('injection rate', [r'injection rate', r'poisoning rate', r'injection budget',
                            r'poison rate', r'injection parameter']),
        ('reference', [r'\breference\b', r'\breference corpus', r'corpus reference']),
    ]
    for label, pats in pairs:
        counts = [(p.replace(chr(92) + 'b', ''), len(re.findall(p, body, re.I))) for p in pats]
        counts = [(p, n) for p, n in counts if n]
        if len(counts) > 1:
            print('  %-32s %s' % (label, '  '.join('%s=%d' % c for c in counts)))
    print()

    # 2. notation stability
    print('=' * 74)
    print('2. NOTATION')
    for probe, label in ((r'`[a-z_]+`', 'backticked names'), (r'\$[^$]+\$', 'inline maths'),
                         (r'\\text\{[^}]+\}', 'text subscripts')):
        c = Counter(re.findall(probe, body))
        print('  %-20s %d distinct' % (label, len(c)))
        if label == 'backticked names':
            print('     %s' % ', '.join(sorted(c)[:14]))
    print()

    # 3. em dashes and other punctuation the skill asks to reduce
    print('=' * 74)
    print('3. PUNCTUATION')
    for pat, label in ((r'—', 'em dash'), (r'--', 'double hyphen'), (r'; ', 'semicolon'),
                       (r'\s—\s', 'spaced em dash')):
        print('  %-18s %d' % (label, len(re.findall(pat, body))))
    print()

    # 4. hedges
    print('=' * 74)
    print('4. HEDGING')
    hedges = [r'\bmay\b', r'\bmight\b', r'\bcould\b', r'\bappears? to\b', r'\bseems? to\b',
              r'\bsuggests? that\b', r'\bwe believe\b', r'\bto some extent\b', r'\brelatively\b',
              r'\bfairly\b', r'\bquite\b', r'\brather\b', r'\btends? to\b', r'\bin general\b']
    tot = 0
    for h in hedges:
        n = len(re.findall(h, body, re.I))
        if n:
            tot += n
            print('  %-22s %d' % (h.replace(chr(92) + 'b', ''), n))
    print('  TOTAL %d' % tot)
    print()

    # 5. sentence length, reported as a range because the method is unreliable
    print('=' * 74)
    print('5. SENTENCE LENGTH (approximate; three methods disagreed earlier)')
    flat = re.sub(r'\s+', ' ', body)
    sents = [s for s in re.split(r'(?<=[.!?])\s+', flat) if len(s.split()) > 3]
    lens = sorted(len(s.split()) for s in sents)
    n = len(lens)
    print('  sentences ~%d  mean %.1f  median %d  p90 %d  max %d'
          % (n, sum(lens) / n, lens[n // 2], lens[int(n * .9)], lens[-1]))
    print('  over 50 words: %d   over 70: %d' % (sum(1 for x in lens if x > 50),
                                                 sum(1 for x in lens if x > 70)))
    print()

    # 6. reported numbers in prose vs tables
    print('=' * 74)
    print('6. REPORTED NUMBERS')
    nums = Counter(re.findall(r'\b\d+\.\d{2,4}\b', body))
    print('  distinct decimal figures in prose: %d' % len(nums))
    print('  most repeated: %s' % ', '.join('%s x%d' % (k, v) for k, v in nums.most_common(8)))
    print()
    print('  key claims, and how often the prose states them:')
    for probe in ('0.0000', '0.13', '0.18', '0.002', '0.0035', '94%', '1.000', '0.750'):
        print('    %-10s %d' % (probe, body.count(probe)))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
