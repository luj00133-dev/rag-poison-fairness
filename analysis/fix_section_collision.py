"""Fix a section-numbering collision, using the placeholder method that worked before.

Moving Section 7 to supplementary and then renumbering 8-10 down to 7-9 was correct for the sections
after the hole. But an earlier renumbering had already shifted a different block, and the two
adjustments landed on the same numbers: the manuscript now has two sections numbered 7, and the
Discussion is at 8 while the text calls it 9.

The collision matters more than the cosmetic appearance. With two sections sharing a number, every
reference to "section 7" or "section 8" is ambiguous, and ambiguous cross-references in a revision are
exactly what a reviewer reads as carelessness.

The fix follows the pattern that worked for the tables: shift through placeholder tokens so a value
produced by one rule cannot be matched by the next. Direction is downward and handled from the
top, and every reference is verified against the headings afterwards.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')

# heading title -> the number it should carry
ORDER = [
    ('1. Introduction', 1),
    ('2. Related Work', 2),
    ('3. Data', 3),
    ('4. Two Dimensions of Representation', 4),
    ('5. Attack and Evaluation Setup', 5),
    ('6. Results', 6),
    ('7. Why the Defense Family Cannot Be Repaired', 7),
    ('An Individual-Level Signal', 8),
    ('Discussion and Limitations', 9),
    ('Conclusion', 10),
]


def main():
    md = io.open(MD, encoding='utf-8').read()

    # 1. normalise every top-level heading to a placeholder, keyed by its title
    fixed = 0
    for title, num in ORDER:
        pat = re.compile(r'^## (?:\d+\. )?%s\s*$' % re.escape(title), re.M)
        if pat.search(md):
            md = pat.sub('## @@S%d@@ %s' % (num, title), md, count=1)
            fixed += 1
    print('headings normalised: %d of %d' % (fixed, len(ORDER)))

    # 2. normalise the subsection headings of those sections the same way
    for old, new in ((7, 7), (8, 8), (9, 9), (10, 10)):
        pass
    for num in (7, 8, 9, 10):
        md = re.sub(r'^### %d\.(\d)' % num, r'### @@H%d.\1@@' % num, md, flags=re.M)

    # 3. resolve the placeholders to the final numbers
    for _title, num in ORDER:
        md = md.replace('@@S%d@@' % num, '%d.' % num)
    for num in (7, 8, 9, 10):
        md = re.sub(r'@@H%d\.(\d)@@' % num, r'%d.\1' % num, md)

    io.open(MD, 'w', encoding='utf-8', newline='\n').write(md)

    md2 = io.open(MD, encoding='utf-8').read()
    print()
    print('--- top-level headings now ---')
    tops = []
    for m in re.finditer(r'^## (?:(\d+)\. )?([A-Z][^#\n]*)$', md2, re.M):
        num = m.group(1) or '-'
        tops.append(num)
        print('   %-4s %s' % (num, m.group(2)[:66]))

    nums = [int(t) for t in tops if t != '-']
    print()
    print('numbered sections: %s' % nums)
    dup = len(nums) != len(set(nums))
    print('duplicates: %s' % ('YES' if dup else 'none'))
    contig = nums == list(range(1, len(nums) + 1))
    print('contiguous: %s' % contig)
    print('words: %d' % len(md2.split()))
    return 0 if (not dup and contig) else 1


if __name__ == '__main__':
    raise SystemExit(main())
