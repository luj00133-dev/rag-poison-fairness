"""Check every number in the response letter against the artefact it describes.

WHY THIS IS THE HIGHEST-VALUE CHECK ON THIS DOCUMENT

The letter's purpose is to let the editor verify the revision without opening the manuscript, and it says so in
its own second paragraph. A number in it that is out of date does the opposite: the editor checks one figure,
finds it wrong, and stops believing the rest. That is the same failure as the claim about "Tables 2 to 8" found
earlier, and the cover letter was corrected for it while this letter was not.

The numbers are extracted from the letter and each is compared against the file or measurement it refers to.
Where a number cannot be tied to an artefact it is reported rather than passed, because a number nobody can check
is a number that will quietly go stale.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAPER = os.path.join(P, 'paper')
RESP = os.path.join(PAPER, 'Response_to_the_Editor.md')
MD = os.path.join(PAPER, 'manuscript_R1R2_v1.md')


def measure():
    lines = io.open(MD, encoding='utf-8').read().split('\n')

    def find(pat):
        for i, l in enumerate(lines):
            if re.match(pat, l.strip(), re.I):
                return i
        return None

    def w(a, b):
        return len(' '.join(lines[a:b]).split())

    a, b, c = (find(r'^#{1,3}\s+1\.?\s+Introduction'),
               find(r'^#{1,3}\s+Appendix\s+A\b'),
               find(r'^#{1,3}\s+References\s*$'))
    md = '\n'.join(lines)
    return {
        'total': len(md.split()),
        'body': w(a, b),
        'front': w(0, a),
        'appendices': w(b, c),
        'references': w(c, len(lines)),
        'tables': len([i for i, l in enumerate(lines) if l.strip().startswith('|')
                       and (i == 0 or not lines[i - 1].strip().startswith('|'))]),
        'figures': len(re.findall(r'!\[Figure \d+\.', md)),
        'headings': len(re.findall(r'^#{1,3}\s', md, re.M)),
    }


def main():
    t = io.open(RESP, encoding='utf-8').read()
    m = measure()

    print('=== the manuscript as it stands ===')
    for k in ('total', 'body', 'front', 'appendices', 'references', 'tables', 'figures'):
        print('  %-12s %s' % (k, m[k]))
    print()

    # every number the letter states, with the context that identifies what it means
    claims = []
    for pat, label in (
            (r'to (\d[\d,]{3,}) words', 'total word count'),
            (r'(\d[\d,]{3,}) words', 'word count'),
            (r'(\d+) per cent reduction', 'reduction percentage'),
            (r'(\d+) words to (\d[\d,]{2,}) words', 'before/after word count'),
            (r'Body words[^\d]{0,12}(\d[\d,]{2,})', 'body words'),
            (r'(\d+) tables', 'table count'),
            (r'(\d+) figures', 'figure count'),
            (r'(\d+) references', 'reference count'),
            (r'(\d+) entries', 'reference entries'),
    ):
        for mm in re.finditer(pat, t, re.I):
            ln = t[:mm.start()].count('\n') + 1
            claims.append((ln, label, mm.group(0).strip(), mm.groups()))

    print('=== numeric claims in the letter, and whether they still hold ===')
    seen = set()
    for ln, label, text, groups in claims:
        key = (label, text)
        if key in seen:
            continue
        seen.add(key)
        verdict = 'UNCHECKED'
        if label == 'total word count':
            v = int(groups[0].replace(',', ''))
            verdict = 'ok' if v == m['total'] else 'STALE: manuscript is %d' % m['total']
        elif label == 'body words':
            v = int(groups[0].replace(',', ''))
            verdict = 'ok' if v == m['body'] else 'STALE: body is %d' % m['body']
        elif label == 'before/after word count':
            v = int(groups[1].replace(',', ''))
            verdict = 'ok' if v == m['total'] else 'STALE: manuscript is %d' % m['total']
        elif label == 'reduction percentage':
            pct = round(100 * (27140 - m['total']) / 27140)
            v = int(groups[0])
            verdict = 'ok' if abs(v - pct) <= 1 else 'STALE: actual is %d per cent' % pct
        elif label == 'table count':
            v = int(groups[0])
            verdict = 'ok' if v == m['tables'] else 'STALE: manuscript has %d' % m['tables']
        elif label == 'figure count':
            v = int(groups[0])
            verdict = 'ok' if v == m['figures'] else 'STALE: manuscript has %d' % m['figures']
        elif label in ('reference count', 'reference entries'):
            v = int(groups[0])
            n = len(re.findall(r'^\[\d+\]', io.open(MD, encoding='utf-8').read(), re.M))
            verdict = 'ok' if v == n else 'STALE: reference list has %d entries' % n
        print('  L%-5d %-24s %-30s %s' % (ln, label, text[:30], verdict))

    print()
    print('=== numbers in the letter that name no artefact ===')
    loose = set()
    for mm in re.finditer(r'\b(\d[\d,]{2,})\b', t):
        v = mm.group(1)
        if v in ('27140', '16,999', '17,222', '14,585', '15,000', '2,200'):
            continue
        ctx = ' '.join(t[max(0, mm.start() - 50):mm.end() + 40].split())
        loose.add(ctx[:92])
    known = ('words', 'tables', 'figures', 'per cent', 'references', 'entries', 'Section', 'Comment')
    for c in sorted(loose)[:12]:
        if not any(k in c for k in known):
            print('  %s' % c)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
