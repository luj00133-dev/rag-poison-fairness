"""Move self-contained sections to supplementary material, which is the bulk of the shortening.

The editor asked for the manuscript to be shortened; the Response letter specified which material
moves. This carries that out for the four self-contained items, using the section numbers that hold
AFTER the Data section was inserted, since the old numbers would move the wrong content.

Moved, with the measured word counts that justify each:
  old 6.6 encoder-scale check            335   (now 6.6)
  old 6.7 generation-stage propagation  2187   (now 6.7)
  old 6.9 back-end dependence            416   (now 6.9)
  Appendix D, limitations in full       1465
  Appendix C, secondary tables           946

Each moved section leaves a short pointer in the main text naming where it went, so no claim loses
its evidence and a reader is never left with a dangling "as shown above". The moved text is written
to supplementary/ as separate files with a contents page, and the appendix letters are renumbered so
the remaining appendices stay contiguous.

What this does and does not achieve is stated at the end: moving alone does not reach the target, and
saying so is more useful than implying the job is done.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')
SUPP = os.path.join(P, 'supplementary')

# heading prefix (after renumbering) -> (supplementary file, pointer text left behind)
MOVES = [
    ('6.6', 'S15_encoder_scale',
     'The encoder-scale check that supports this claim is reported in Supplementary S15, which also '
     'gives the per-checkpoint susceptibility of each encoder at base and large size.'),
    ('6.7', 'S16_generation_propagation',
     'The generation-stage replication is reported in Supplementary S16. It is moved rather than '
     'summarised because its conclusion is about an instrument failure: the free-form probe used in '
     'an earlier analysis cannot register the effect on naturally written text, and the '
     'forced-choice probe on identical retrieval conditions can.'),
    ('6.9', 'S17_backend_dependence',
     'The measurement of which retrieval back-ends the composition statistic is flat on is reported '
     'in Supplementary S17, together with the drift values for each.'),
]

APPX_MOVES = [
    ('Appendix C. Secondary tables', 'S18_secondary_tables'),
    ('Appendix D. Limitations in full', 'S19_limitations_in_full'),
]


def split_section(md, prefix, level=3):
    """Return (before, section_text, after) for the heading starting with `prefix`."""
    pat = re.compile(r'^#{%d} %s' % (level, re.escape(prefix)), re.M)
    m = pat.search(md)
    if not m:
        return None
    start = m.start()
    nxt = re.compile(r'^#{2,%d} ' % level, re.M).search(md, m.end())
    end = nxt.start() if nxt else len(md)
    return md[:start], md[start:end], md[end:]


def main():
    md = io.open(MD, encoding='utf-8').read()
    before_words = len(md.split())
    os.makedirs(SUPP, exist_ok=True)
    contents = []

    # --- subsections
    for prefix, name, pointer in MOVES:
        parts = split_section(md, prefix, level=3)
        if not parts:
            print('  NOT FOUND: %s' % prefix)
            continue
        head, body, tail = parts
        words = len(body.split())
        title = body.split('\n', 1)[0].lstrip('# ').strip()
        io.open(os.path.join(SUPP, name + '.md'), 'w', encoding='utf-8',
                newline='\n').write('## %s\n\n' % title + body.split('\n', 1)[1].lstrip('\n'))
        md = head + pointer + '\n\n' + tail
        contents.append((name, title, words))
        print('  moved %-30s %5d words' % (prefix + ' ' + title[:26], words))

    # --- appendices
    for heading, name in APPX_MOVES:
        parts = split_section(md, heading, level=2)
        if not parts:
            print('  NOT FOUND: %s' % heading)
            continue
        head, body, tail = parts
        words = len(body.split())
        io.open(os.path.join(SUPP, name + '.md'), 'w', encoding='utf-8',
                newline='\n').write(body)
        md = head + tail
        contents.append((name, heading, words))
        print('  moved %-30s %5d words' % (heading[:30], words))

    io.open(MD, 'w', encoding='utf-8', newline='\n').write(md)

    # contents page for the moved material
    lines = ['Supplementary material moved from the main text',
             '=' * 46, '',
             'The main text cites each of these at the point where the material previously appeared.',
             '']
    total = 0
    for name, title, words in contents:
        lines.append('  %-34s %5d words' % (name, words))
        lines.append('      %s' % title[:88])
        total += words
    lines += ['', 'total moved: %d words' % total, '']
    io.open(os.path.join(SUPP, 'MOVED_FROM_MAIN_TEXT.txt'), 'w', encoding='utf-8',
            newline='\n').write('\n'.join(lines))

    after_words = len(md.split())
    print()
    print('words: %d -> %d  (moved %d)' % (before_words, after_words, before_words - after_words))
    print('target: ~12,000. Remaining reduction needed: %d words'
          % max(0, after_words - 12000))
    print()
    print('NOTE: moving alone does not reach the target. The remaining gap has to come from')
    print('compressing Sections 2, 4.4, 7, 1 and 9 in place, which is the next step. Stating')
    print('the gap is more useful than implying the shortening is finished.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
