"""Measure how many figures and tables the journal's own articles carry, and audit ours.

WHY MEASURE RATHER THAN OPINE

"Are five figures too few" is a question about the venue, not a matter of taste, and the venue is on disk:
twelve recent IP&M articles were downloaded earlier for their word counts. Counting their figures and tables
gives a range to compare against, which is the difference between a judgement and a guess.

For our own manuscript the more useful question is not the count but which results exist ONLY as a table. A
figure earns its place when it shows a relation that a reader cannot see in a table: a trend across a range,
a crossing of two series, a collapse. A table is better for exact values. So the audit lists every table with
the shape of what it holds, and marks the ones whose content is a relation rather than a lookup.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAPER = os.path.join(P, 'paper')
MD = os.path.join(PAPER, 'manuscript_R1R2_v1.md')
SAMPLE = os.path.join(os.environ['TEMP'], 'ipm_format_sample')


def sample_counts():
    print('=== what the sampled IP&M articles carry ===')
    if not os.path.isdir(SAMPLE):
        print('  sample directory absent')
        return
    figs, tabs, words = [], [], []
    for f in sorted(os.listdir(SAMPLE)):
        if not f.endswith('.txt'):
            continue
        t = io.open(os.path.join(SAMPLE, f), encoding='utf-8', errors='ignore').read()
        nf = len(set(re.findall(r'Figure\s+(\d+)\.', t)))
        nt = len(set(re.findall(r'Table\s+(\d+)\.', t)))
        nw = len(t.split())
        figs.append(nf)
        tabs.append(nt)
        words.append(nw)
        print('  %-46s %2d figures  %2d tables  %6d words' % (f[:44], nf, nt, nw))
    if figs:
        figs_s, tabs_s = sorted(figs), sorted(tabs)
        print()
        print('  figures: min %d  median %d  max %d' % (min(figs_s), figs_s[len(figs_s) // 2], max(figs_s)))
        print('  tables : min %d  median %d  max %d' % (min(tabs_s), tabs_s[len(tabs_s) // 2], max(tabs_s)))
        print('  words per figure, median: %d' % (sorted(w // max(1, f) for w, f in zip(words, figs))[len(words) // 2]))


def our_tables():
    print()
    print('=== our tables, and whether each is a lookup or a relation ===')
    md = io.open(MD, encoding='utf-8').read()
    lines = md.split('\n')
    starts = [i for i, l in enumerate(lines) if l.strip().startswith('|')
              and (i == 0 or not lines[i - 1].strip().startswith('|'))]
    for n, s in enumerate(starts, 1):
        # the caption is the nearest non-blank line above
        j = s - 1
        while j >= 0 and not lines[j].strip():
            j -= 1
        cap = re.sub(r'\*\*|\s+', ' ', lines[j].strip()) if j >= 0 else ''
        # count the table's shape
        k = s
        rows = []
        while k < len(lines) and lines[k].strip().startswith('|'):
            rows.append(lines[k])
            k += 1
        body = [r for r in rows[1:] if not all(set(c) <= set('-: ') for c in
                                               [x.strip() for x in r.strip().strip('|').split('|')])]
        ncols = rows[0].count('|') - 1
        numeric = sum(1 for r in body
                      for c in [x.strip() for x in r.strip().strip('|').split('|')]
                      if re.fullmatch(r'[\u2212+\-]?[\d.]+%?', c))
        print('  %-3d %2d cols x %2d rows, %3d numeric cells  %s'
              % (n, ncols, len(body), numeric, cap[:66]))


def main():
    sample_counts()
    our_tables()
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
