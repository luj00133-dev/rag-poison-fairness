"""Read the LaTeX bibliography entry by entry, with string operations rather than regex.

The tex's bibliography is the fuller record: author-date form with more complete author lists than
the markdown's numbered list. If it carries volume, pages and DOIs, it is the better source for the
APA conversion the editor asked for, and converting it is less error-prone than rebuilding entries
from metadata that turns out to be largely absent (the metadata file has two real entries, not
twenty-five).
"""
import io
import os

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEX = os.path.join(P, 'paper', 'latex', 'paperA_R1R2.tex')


def main():
    s = io.open(TEX, encoding='utf-8').read()
    marker = chr(92) + 'bibitem'
    if marker not in s:
        print('no bibitem markers found')
        return 1

    parts = s.split(marker)
    entries = []
    for chunk in parts[1:]:
        # label in brackets, key in braces, then the text up to the next entry
        i = chunk.find(']')
        j = chunk.find('{', i)
        k = chunk.find('}', j)
        label = chunk[1:i] if i > 0 else ''
        key = chunk[j + 1:k] if j > 0 and k > j else ''
        body = chunk[k + 1:]
        body = ' '.join(body.split())[:300]
        entries.append((label, key, body))

    print('entries: %d' % len(entries))
    print()
    for label, key, body in entries:
        print('%-34s %s' % (key, body[:150]))
        print()

    joined = ' '.join(b for _, _, b in entries)
    print('--- APA readiness of this source ---')
    print('  with volume(issue), pages : %d' % joined.count('),'))
    print('  with doi or http          : %d' % (joined.count('doi') + joined.count('http')))
    print('  with "et al."             : %d' % joined.count('et al.'))
    print('  total entries             : %d' % len(entries))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
