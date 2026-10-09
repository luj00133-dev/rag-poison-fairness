"""Restore the reporting protocol, which the discussion restructure deleted, and fix two refs.

WHAT HAPPENED

The restructure replaced everything from "## 9. Discussion" to "## 10. Conclusion" with new text.
The nine-point reporting protocol was a 451-word block sitting inside that span, so it was deleted
along with the material it replaced. The protocol is one of the paper's two stated contributions, and
my own new Section 9.2 referenced it, so the loss would have left a pointer to a section that did not
exist.

The text is recovered from the pre-restructure copy rather than rewritten, so it is the version the
paper's claims were checked against. A content-loss check now exists as part of this repair: the
protocol's first and last items are asserted present after writing, which is what would have caught
the deletion at the time.

ALSO FIXED

  * Section 9.2 pointed at "the protocol of Section 9.4", but 9.4 is the scope subsection. The
    restored protocol becomes 9.5 and the pointer is corrected.
  * Three references to "Section 6.9" dangle: the back-end dependence section moved to Supplementary
    S17. Each is rewritten to name S17.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')
BACKUP = os.path.join(os.environ['TEMP'], 'md_pre_disc.md')

HEADING = '### 9.5 The reporting protocol'


def main():
    if not os.path.exists(BACKUP):
        print('ABORT: no pre-restructure copy at %s' % BACKUP)
        return 1
    old = io.open(BACKUP, encoding='utf-8').read()
    i = old.find('We close with the protocol')
    j = old.find('Point 9 is the one', i)
    if i < 0 or j < 0:
        print('ABORT: protocol block not found in the backup (i=%d j=%d)' % (i, j))
        return 1
    end = old.find('\n\n', j)
    block = old[i:end].strip()
    print('recovered protocol block: %d words' % len(block.split()))

    md = io.open(MD, encoding='utf-8').read()

    # 1. fix the dangling back-end references before touching anything else
    n = md.count('Section 6.9')
    md = md.replace('Section 6.9', 'Supplementary S17')
    print('Section 6.9 -> Supplementary S17 : %d' % n)

    # 2. fix the protocol pointer
    n = md.count('the protocol of Section 9.4')
    md = md.replace('the protocol of Section 9.4', 'the protocol of Section 9.5')
    print('protocol pointer 9.4 -> 9.5      : %d' % n)

    # 3. insert the protocol as 9.5, before section 10
    anchor = '## 10. Conclusion'
    if HEADING in md:
        print('protocol subsection already present')
    elif anchor in md:
        md = md.replace(anchor, HEADING + '\n\n' + block + '\n\n' + anchor, 1)
        print('inserted %s (%d words)' % (HEADING, len(block.split())))
    else:
        print('ABORT: no conclusion heading to insert before')
        return 1

    io.open(MD, 'w', encoding='utf-8', newline='\n').write(md)

    # 4. verify the content survived, and that no reference dangles
    md2 = io.open(MD, encoding='utf-8').read()
    print()
    checks = [
        ('protocol first item present', 'Measure per-group shifts' in md2),
        ('protocol last item present', 'computable from public information' in md2),
        ('nine items present', len(re.findall(r'^\d+\. \*\*', md2, re.M)) >= 9),
    ]
    for label, ok in checks:
        print('  %-32s %s' % (label, ok))

    tops = {int(m.group(1)) for m in re.finditer(r'^## (\d+)\.', md2, re.M)}
    subs = {(int(m.group(1)), int(m.group(2)))
            for m in re.finditer(r'^### (\d+)\.(\d+)', md2, re.M)}
    bad = []
    for m in re.finditer(r'Section (\d+)(?:\.(\d+))?', md2):
        a = int(m.group(1))
        b = int(m.group(2)) if m.group(2) else None
        if a not in tops or (b is not None and (a, b) not in subs):
            bad.append(m.group(0))
    print('  %-32s %s' % ('dangling section refs', sorted(set(bad)) or 'none'))
    print()
    print('words: %d' % len(md2.split()))
    return 0 if all(ok for _, ok in checks) and not bad else 1


if __name__ == '__main__':
    raise SystemExit(main())
