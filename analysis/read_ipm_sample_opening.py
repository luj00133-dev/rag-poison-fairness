"""Read the front matter and structure of one published IP&M article, to see the real layout.

The template describes the requirements but is not itself a published article, and where the two
disagree the published record is what a reviewer is used to seeing. This prints the opening of two
sampled articles and their section headings, so the actual conventions can be read rather than inferred.
"""
import io
import os
import re

OUT = os.path.join(os.environ['TEMP'], 'ipm_format_sample')


def main():
    files = sorted(f for f in os.listdir(OUT) if f.endswith('.txt'))
    print('sampled texts: %d' % len(files))
    for f in files[:2]:
        t = io.open(os.path.join(OUT, f), encoding='utf-8', errors='ignore').read()
        print()
        print('=' * 78)
        print('FILE: %s' % f[:70])
        print('=' * 78)
        head = t[:1400]
        print('--- the opening 1400 characters ---')
        print(head)
        print()
        print('--- section headings as extracted ---')
        for m in list(re.finditer(r'^\s*(\d{1,2})\.\s*([A-Z][^\n]{2,60})$', t, re.M))[:16]:
            print('   %s. %s' % (m.group(1), m.group(2).strip()))
        print()
        print('--- caption styles seen ---')
        for pat in (r'Table\s+\d+\.', r'Figure\s+\d+\.', r'Fig\.\s*\d+'):
            hits = re.findall(pat, t)
            print('   %-16s %d   e.g. %s' % (pat, len(hits), hits[:3]))
        print()
        print('--- reference list opening ---')
        i = t.rfind('References')
        if i > 0:
            print('   %s' % ' '.join(t[i:i + 420].split()))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
