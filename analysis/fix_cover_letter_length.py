"""Correct the cover letter's length statement, and the claim list that guards its wording.

TWO THINGS WERE STALE

The letter said the manuscript was reduced to 16,999 words. It is 17,222, and the earlier figure was from
before the tables and captions were rewritten.

The letter also gave no basis for the length, which matters here because the editor's comment was that the
manuscript is far too long and named no limit. The journal's own articles provide one: measured the same
way, the body runs from 6,383 to 14,663 words across twelve recent articles, and this manuscript's body is
14,385. Saying so converts a bare assertion into a checked one.

The claim list in the renderer is updated with it, because that list is what stops the three output forms
from drifting apart: the letter exists as .md, .txt and .docx, and a number that changes in one and not the
others is exactly the fault the list was added to catch.

The text is matched with whitespace tolerance, since the source is wrapped and a literal match fails
silently on a line break. That failure happened once already in this session.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAPER = os.path.join(P, 'paper')
SRC = os.path.join(PAPER, 'cover_letter.md')
RENDER = os.path.join(P, 'analysis', 'render_cover_letter.py')

OLD_PAT = re.compile(
    r'the manuscript is \*\*37 per cent shorter\*\*, reduced from 27,140 words to 16,999, with no finding '
    r'removed\s+and no result deleted\.', re.S)

NEW = ('the manuscript is **37 per cent shorter**, reduced from 27,140 words to 17,222, with no finding '
       'removed and no result deleted. Its body is 14,385 words, inside the range this journal publishes: '
       'across twelve recent IP&amp;M articles the body runs from 6,383 to 14,663 words.')


def main():
    s = io.open(SRC, encoding='utf-8').read()
    m = OLD_PAT.search(s)
    if not m:
        print('length statement not found; nothing changed')
    else:
        s = s[:m.start()] + NEW + s[m.end():]
        io.open(SRC, 'w', encoding='utf-8', newline='\n').write(s)
        print('length statement updated')
        print('  was: %s' % ' '.join(m.group(0).split())[:110])
        print('  now: %s' % NEW[:110])

    # the claim list that keeps the three output forms identical
    r = io.open(RENDER, encoding='utf-8').read()
    if "'16,999'" in r:
        r = r.replace("'16,999'", "'17,222'", 1)
        print("claim list: 16,999 -> 17,222")
    if "'37 per cent'" in r and "'14,385'" not in r:
        r = r.replace("'37 per cent',", "'37 per cent', '14,385',", 1)
        print('claim list: added 14,385')
    io.open(RENDER, 'w', encoding='utf-8', newline='\n').write(r)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
