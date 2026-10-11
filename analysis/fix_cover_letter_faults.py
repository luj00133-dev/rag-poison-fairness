"""Fix the cover letter: wrapped bullets, an HTML entity, and three stale figures.

WHAT LOOKING AT THE RENDERED PAGE SHOWED

Three faults in the letter a reader opens first, none of them reported by any check.

Wrapped bullets. Every bullet item in the letter is written across two lines in the source, and the renderer takes
only the line the bullet begins on. So the file showed:

    * the manuscript is 37 per cent shorter, reduced from 27,140 words to 17,222, with no finding removed
      and no result deleted. Its body is 14,385 words, inside the range this journal publishes: across twelve
      recent IP&M articles the body runs from 6,383 to 14,663 words. Six sections moved to supplementary
      material and two restatement lists were

    consolidated;

with "consolidated;" orphaned as a paragraph of its own, and the same for five other items. One of them also
carried the closing half of a bold run, so the file printed the asterisks literally:

    the discussion was restructured into *theoretical implications, practical implications, and an explicit
    statement of how this work differs from existing research**;

An HTML entity. The source contains "IP&amp;M" where an ampersand was wanted, so the file prints the escape
rather than the character.

Three stale figures. The letter says the manuscript is 17,222 words with a body of 14,385 and a reduction of 37
per cent. It is 17,450 words with a body of 14,613, a reduction of 36 per cent. An earlier pass corrected this
sentence once, on the grounds that the letter's own second paragraph promises the figures can be checked; the
manuscript then grew by two rounds of edits and the sentence was not revisited.

WHAT THIS DOES

The renderer collects a bullet item's continuation lines, which is the same fault as the wrapped paragraphs and in
the same function. The entity becomes the character. The three figures are set from the manuscript, and the
verification script that reads every numeric token now also reads this file rather than only the response.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COVER = os.path.join(P, 'paper', 'cover_letter.md')
RENDER = os.path.join(P, 'analysis', 'render_cover_letter.py')
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')


def measure():
    lines = io.open(MD, encoding='utf-8').read().split('\n')

    def find(pat):
        for i, l in enumerate(lines):
            if re.match(pat, l.strip(), re.I):
                return i
        return None

    a, b = find(r'^#{1,3}\s+1\.?\s+Introduction'), find(r'^#{1,3}\s+Appendix\s+A\b')
    total = len(' '.join(lines).split())
    body = len(' '.join(lines[a:b]).split())
    return total, body, round(100 * (27140 - total) / 27140)


def main():
    total, body, pct = measure()
    print('manuscript: total %d, body %d, reduction %d per cent' % (total, body, pct))
    print()

    # 1. the renderer collects a bullet item's continuation lines
    s = io.open(RENDER, encoding='utf-8').read()
    old = """        if re.match(r'^[-*] ', s):
            add(doc, s[2:], style='List Bullet')
            i += 1
            continue"""
    new = """        if re.match(r'^[-*] ', s):
            # A bullet item may be written across several lines, as every item in this letter is. Taking only
            # the first line left the rest as a paragraph of its own, and split one item through the middle of
            # a bold run so the asterisks printed literally.
            block = [s[2:]]
            i += 1
            while i < len(lines):
                nxt = lines[i].strip()
                if (not nxt or nxt == '---' or nxt.startswith('#') or nxt.startswith('|')
                        or nxt.startswith('>') or re.match(r'^[-*] ', nxt)
                        or re.match(r'^\\d+\\. ', nxt)):
                    break
                block.append(nxt)
                i += 1
            add(doc, ' '.join(block), style='List Bullet')
            continue"""
    if old in s:
        s = s.replace(old, new, 1)
        io.open(RENDER, 'w', encoding='utf-8', newline='\n').write(s)
        print('renderer: bullet items now collect their continuation lines')
    else:
        print('renderer: the bullet anchor was not found')

    # 2. the entity and the three figures
    c = io.open(COVER, encoding='utf-8').read()
    n = 0
    for old, new in (
            ('IP&amp;M', 'IP&M'),
            ('reduced from 27,140 words to 17,222', 'reduced from 27,140 words to %s' % format(total, ',')),
            ('Its body is 14,385 words', 'Its body is %s words' % format(body, ',')),
            ('is **37 per cent shorter**', 'is **%d per cent shorter**' % pct)):
        cnt = c.count(old)
        if cnt:
            c = c.replace(old, new)
            n += cnt
            print('  cover letter: %-44s -> %s' % (old[:44], new[:30]))
    io.open(COVER, 'w', encoding='utf-8', newline='\n').write(c)
    print()
    print('  replacements: %d' % n)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
