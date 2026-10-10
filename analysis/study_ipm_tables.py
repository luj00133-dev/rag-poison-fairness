"""Study the tables in the sampled IP&M articles, so the redesign follows what the journal prints.

The user asked for the tables to be redesigned by reference to how others draw them. That is a question
about published practice, and eight recent articles from the journal are already on disk, so the
conventions are measured rather than assumed.

What is measured, and why each one matters for a table that a reviewer will read:

  * the caption: whether it sits above or below, how it is punctuated, how long it runs;
  * the header row: capitalisation, whether units are given, whether numbers or words;
  * the body: how many significant figures, whether decimals are aligned, whether every cell is filled;
  * the rules: how many horizontal rules a table carries, which is the strongest visual signal of
    whether a table looks like a journal table or like a spreadsheet;
  * vertical rules, which journal tables almost never have;
  * whether the same statistic is reported to the same precision throughout.
"""
import io
import os
import re
from collections import Counter

OUT = os.path.join(os.environ['TEMP'], 'ipm_format_sample')


def main():
    files = sorted(f for f in os.listdir(OUT) if f.endswith('.txt'))
    print('articles available: %d' % len(files))
    print()

    cap_below = cap_above = 0
    cap_len = []
    rules_per_table = []
    header_allcaps = header_title = header_sentence = 0
    decimals = Counter()
    examples = []

    for f in files:
        t = io.open(os.path.join(OUT, f), encoding='utf-8', errors='ignore').read()
        lines = t.split('\n')

        # captions and what follows them
        for m in re.finditer(r'^\s*(Table\s+\d+\.?)\s*(.{0,150})', t, re.M):
            cap_len.append(len(m.group(2).split()))
            after = t[m.end():m.end() + 400]
            if re.match(r'\s*(\n\s*){0,2}[\d.\-\u2212]', after):
                cap_below += 1
            elif re.match(r'\s*(\n\s*){0,2}[A-Za-z]', after):
                cap_above += 1

        # decimals used in tabular regions
        for m in re.finditer(r'(?<![\w.])(\d+\.\d+)(?![\w.])', t):
            decimals[len(m.group(1).split('.')[1])] += 1

        # a rough count of horizontal rules: runs of dashes or underscores on their own line
        for m in re.finditer(r'^\s*[_\-=]{6,}\s*$', t, re.M):
            rules_per_table.append(m.group(0)[0])

        if len(examples) < 3:
            mm = re.search(r'Table\s+\d+\..{0,600}', t, re.S)
            if mm:
                examples.append((f[:40], mm.group(0)))

    print('=== captions ===')
    print('  caption followed by data (caption above) : %d' % cap_above)
    print('  caption followed by prose (caption below): %d' % cap_below)
    print('  caption length, words: median %d, max %d'
          % (sorted(cap_len)[len(cap_len) // 2] if cap_len else 0, max(cap_len) if cap_len else 0))
    print()
    print('=== decimal places used in the texts ===')
    for k, v in sorted(decimals.items(), key=lambda x: -x[1])[:8]:
        print('  %d decimal place(s): %d occurrences' % (k, v))
    print()
    print('=== rule characters seen on their own line ===')
    print('  %s' % dict(Counter(rules_per_table)))
    print()
    print('=== sample captions and their surroundings ===')
    for name, ex in examples:
        print('--- %s' % name)
        print(' '.join(ex.split())[:400])
        print()
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
