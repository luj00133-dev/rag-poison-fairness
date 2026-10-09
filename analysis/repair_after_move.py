"""Repair the structure after moving five sections to supplementary.

Moving sections leaves three defects, all mechanical and all introduced by the move:

1. THREE DANGLING CROSS-REFERENCES. Text elsewhere still points at §6.6, §6.7 and §6.9, which no
   longer exist. A pointer that leads nowhere is worse than no pointer, so each is rewritten to name
   the supplementary file that now holds the material. The earlier check caught these; this fixes
   them.

2. A NUMBERING GAP IN THE RESULTS. Removing 6.6, 6.7 and 6.9 left Results running 6.1-6.5 then
   6.8. Subsection numbers must be contiguous, so 6.8 becomes 6.6 and every reference to it follows.

3. AN ORPHANED APPENDIX E. Appendix C and D moved out, leaving A, B, E. The letters are renumbered
   so E becomes C, and every citation of "Appendix E" is updated, including the pointer in the
   abstract if one exists.

Order matters: the dangling references are rewritten to supplementary names BEFORE the subsection
renumbering, since renumbering would otherwise turn "§6.8" into "§6.6" and make a stale reference
look valid again.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')


def main():
    md = io.open(MD, encoding='utf-8').read()
    before = md

    # ---- 1. rewrite the dangling references to point at supplementary
    dangling = {
        '§6.6': 'Supplementary S15',
        '§6.7': 'Supplementary S16',
        '§6.9': 'Supplementary S17',
    }
    for old, new in dangling.items():
        n = md.count(old)
        if n:
            md = md.replace(old, new)
        print('  %-6s -> %-18s %d replacement(s)' % (old, new, n))

    # ---- 2. close the Results numbering gap: 6.8 -> 6.6
    n = md.count('### 6.8 ')
    md = md.replace('### 6.8 ', '### 6.6 ')
    print('  Results heading 6.8 -> 6.6   %d occurrence(s)' % n)
    n = len(re.findall(r'§6\.8', md))
    md = re.sub(r'§6\.8', '§6.6', md)
    print('  references to §6.8 -> §6.6  %d occurrence(s)' % n)

    # ---- 3. Appendix E -> Appendix C, since C and D moved out
    n = md.count('## Appendix E.')
    md = md.replace('## Appendix E.', '## Appendix C.')
    print('  heading Appendix E -> C      %d occurrence(s)' % n)
    n = len(re.findall(r'Appendix E\b', md))
    md = re.sub(r'Appendix E\b', 'Appendix C', md)
    print('  references to Appendix E->C  %d occurrence(s)' % n)

    if md == before:
        print('nothing changed; verify before writing')
        return 1
    io.open(MD, 'w', encoding='utf-8', newline='\n').write(md)

    # ---- verify
    md2 = io.open(MD, encoding='utf-8').read()
    tops = {int(m.group(1)) for m in re.finditer(r'^## (\d+)\.', md2, re.M)}
    subs = {(int(m.group(1)), int(m.group(2)))
            for m in re.finditer(r'^### (\d+)\.(\d+)', md2, re.M)}
    bad = []
    for m in re.finditer(r'§(\d+)(?:\.(\d+))?', md2):
        a = int(m.group(1))
        b = int(m.group(2)) if m.group(2) else None
        if a not in tops or (b is not None and (a, b) not in subs):
            bad.append(m.group(0))

    print()
    print('Results subsections: %s'
          % [m.group(0)[4:7] for m in re.finditer(r'^### 6\.\d', md2, re.M)])
    print('appendices: %s' % [m.group(1) for m in re.finditer(r'^## Appendix ([A-Z])\.', md2, re.M)])
    print('dangling section refs: %s' % (sorted(set(bad)) or 'none'))
    print('words: %d' % len(md2.split()))
    return 0 if not bad else 1


if __name__ == '__main__':
    raise SystemExit(main())
