"""Measure the manuscript section by section, to plan the shortening.

"WAY too long" needs a number before it can be acted on. This reports word and page counts per
top-level section, so the plan to move §5.6 and §5.9 and most of Appendix C to supplementary can be
checked against what it actually saves, rather than estimated.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')


def words(text):
    return len(text.split())


def main():
    s = io.open(MD, encoding='utf-8').read()
    total = words(s)
    print('whole file: %d words' % total)
    print()

    # split on top-level headings
    parts = re.split(r'^(#{2,3} .*)$', s, flags=re.M)
    rows = []
    # parts alternates: preamble, heading, body, heading, body ...
    if parts and not parts[0].startswith('#'):
        rows.append(('(front matter)', words(parts[0])))
    for i in range(1, len(parts) - 1, 2):
        head = parts[i].lstrip('#').strip()
        rows.append((head, words(parts[i + 1])))

    print('%-58s %8s %6s' % ('section', 'words', '% of total'))
    print('-' * 76)
    for head, n in rows:
        print('%-58s %8d %5.1f%%' % (head[:58], n, 100.0 * n / total))

    print()
    # what the plan targets
    targets = [h for h, _ in rows if h.startswith(('5.6', '5.9', 'Appendix C'))]
    saved = sum(n for h, n in rows if h.startswith(('5.6', '5.9', 'Appendix C')))
    print('targeted for supplementary: %s' % targets)
    print('words in those sections   : %d (%.1f%% of the file)' % (saved, 100.0 * saved / total))
    print()
    body = [n for h, n in rows if re.match(r'^\d', h)]
    appx = [n for h, n in rows if h.startswith('Appendix')]
    print('numbered body sections : %d words' % sum(body))
    print('appendices             : %d words' % sum(appx))
    print()
    print('rough page equivalents (550 words/page for this dense a layout):')
    print('  body sections      : %.1f pages' % (sum(body) / 550.0))
    print('  appendices         : %.1f pages' % (sum(appx) / 550.0))
    print('  after the move     : %.1f pages of body' % ((sum(body) - saved) / 550.0))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
