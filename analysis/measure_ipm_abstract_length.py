"""Measure the abstract length of real IP&M articles, so the target is a fact about the journal.

WHY THE SAMPLE MATTERS HERE

The abstract is the one part of a paper whose length a journal can reasonably be expected to have a convention for,
and the advice "keep it short" is not actionable. The eight articles in the sample are from the same journal, so
their abstracts are the best available evidence for what the journal publishes.

The measurement finds the abstract between its heading and the first following heading or keyword line, and counts
words. Where a paper uses a structured abstract, or where the extraction merges the abstract with the introduction,
the text is printed so the boundary can be checked rather than trusted.
"""
import io
import os
import re

ROOT = os.path.join(os.environ.get('TEMP', ''), 'ipm_format_sample')

# where the abstract ends and the next part begins, in the extracted text
# In the Elsevier layout the abstract heading is followed by the keyword list and only then by the abstract body,
# so a stop rule that halts at "Keywords" cuts the abstract off at zero words. The body starts after the keyword
# list instead, and ends at whichever of these comes first.
STOP = re.compile(
    r'^\s*(?:'
    r'1\s*\.\s*Introduction|Introduction\s*$|CCS CONCEPTS|ACM Reference|'
    r'Categories and Subject Descriptors|©|Copyright|https?://doi|'
    r'Received|Accepted|Available online|'
    r'\d\s*\.\s*[A-Z][a-z]'
    r')', re.M)

START = re.compile(r'^\s*(?:A\s?B\s?S\s?T\s?R\s?A\s?C\s?T|Abstract\.?)\s*$', re.M | re.I)

# a leading keyword block, which sits between the heading and the body in the Elsevier layout
KEYWORDS = re.compile(r'^\s*Keywords?\s*:.*?(?=\n\s*\n)', re.S | re.M | re.I)


def measure(path):
    t = io.open(path, encoding='utf-8', errors='ignore').read()
    m = START.search(t)
    if not m:
        # some extractions render the heading inline, "ABSTRACT Keywords: ..."
        m = re.search(r'(?i)\bA\s?B\s?S\s?T\s?R\s?A\s?C\s?T\b', t)
        if not m:
            return None, None
    rest = t[m.end():]
    kw = KEYWORDS.match(rest.lstrip())
    if kw:
        rest = rest.lstrip()[kw.end():]
    s = STOP.search(rest)
    body = rest[:s.start()] if s else rest[:4000]
    body = re.sub(r'\s+', ' ', body).strip()
    return len(body.split()), body


def main():
    if not os.path.isdir(ROOT):
        print('the sample directory is not present: %s' % ROOT)
        return 1
    files = sorted(f for f in os.listdir(ROOT) if f.endswith('.pdf.txt'))
    if not files:
        print('no extracted sample texts in %s' % ROOT)
        return 1

    print('=== abstract length in %d sampled IP&M articles ===' % len(files))
    print()
    words = []
    for f in files:
        n, body = measure(os.path.join(ROOT, f))
        short = re.sub(r'[^A-Za-z ]', '', f).replace('pdf txt', '').strip()[:44]
        if n is None:
            print('  %-46s abstract heading not found' % short)
            continue
        words.append(n)
        print('  %-46s %4d words' % (short, n))
        if n < 120 or n > 400:
            print('      boundary looks wrong; first 200 characters:')
            print('      %s' % (body[:200] if body else '(empty)'))

    if not words:
        return 1
    words.sort()
    mid = words[len(words) // 2]
    print()
    print('=== distribution ===')
    print('  n = %d' % len(words))
    print('  min    %d' % words[0])
    print('  median %d' % mid)
    print('  max    %d' % words[-1])
    print('  mean   %.0f' % (sum(words) / len(words)))
    print()
    print('=== where this manuscript sits ===')
    md = io.open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                              'paper', 'manuscript_R1R2_v1.md'), encoding='utf-8').read()
    a = md.find('## Abstract')
    b = md.find('**Keywords')
    mine = len(re.sub(r'\s+', ' ', md[a:b]).split())
    print('  the abstract is %d words' % mine)
    print('  that is %+d against the sample median and %+d against the sample maximum'
          % (mine - mid, mine - words[-1]))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
