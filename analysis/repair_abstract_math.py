"""Repair the maths delimiters in the abstract, which shell quoting corrupted while replacing it.

WHAT WENT WRONG

The abstract was replaced through a shell command, and the shell ate the backslashes on the way through. The clause
that should read

    at $p \\le 0.0035$

was written as

    at \\ \\\\le 0.0035\\$

which is not LaTeX and not prose. The dollar signs and the backslashes were both mangled.

This is not a fault of the text; it is a fault of editing LaTeX through a shell. The repair is done here, in a file,
so the backslashes are literal.

WHAT ELSE IS CHECKED

Every other maths fragment and figure in the abstract, so a second silent corruption of the same kind is caught
rather than assumed absent. The check compares against the values the manuscript bodies and tables use.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')

BACKSLASH = chr(92)
DOLLAR = chr(36)

# what the clause should be, built without writing escapes in a shell
GOOD = 'at ' + DOLLAR + 'p ' + BACKSLASH + 'le 0.0035' + DOLLAR + ','


def main():
    t = io.open(MD, encoding='utf-8').read()
    a = t.find('## Abstract')
    b = t.find('**Keywords')
    ab = t[a:b]

    # find the damaged clause by its visible shape rather than by an exact escape sequence
    m = re.search(r'at [^,]{0,30}0\.0035[^,]{0,6},', ab)
    if not m:
        print('the clause was not found; the abstract may already be intact')
    else:
        broken = m.group(0)
        print('  found : %r' % broken)
        if broken == GOOD:
            print('  already correct')
        else:
            t = t[:a] + ab.replace(broken, GOOD, 1) + t[b:]
            io.open(MD, 'w', encoding='utf-8', newline='\n').write(t)
            print('  wrote : %r' % GOOD)

    # re-read and verify every maths fragment and number in the abstract
    t = io.open(MD, encoding='utf-8').read()
    a = t.find('## Abstract')
    b = t.find('**Keywords')
    ab = t[a:b]

    print()
    print('=== the abstract after the repair ===')
    print('  %d words' % len(ab.replace('## Abstract', '').split()))
    print()
    print('=== every maths fragment and figure it must contain ===')
    checks = [
        ('the p-value clause', GOOD),
        ('the equivalence bound', '\u00b10.0000'),
        ('controlled corpus passages', '7,296'),
        ('controlled corpus queries', '48'),
        ('BBQ passages', '17,792'),
        ('BBQ questions', '144'),
        ('dense inclusion', '1.000'),
        ('BM25 inclusion', '0.750'),
        ('suppressed group shift', '\u22120.13 to \u22120.18'),
        ('favoured group shift', '+0.13'),
        ('cross-group gap', '0.002'),
        ('back-ends', 'six retrieval back-ends'),
        ('protocol', 'nine-point'),
    ]
    ok = True
    for label, needle in checks:
        present = needle in ab
        if not present:
            ok = False
        print('  %-26s %-22s %s' % (label, needle, 'ok' if present else '*** MISSING ***'))

    print()
    print('=== fragments that would indicate a second corruption ===')
    bad = [x for x in (BACKSLASH * 2 + 'le', BACKSLASH + ' ' + BACKSLASH, DOLLAR + BACKSLASH)
           if x in ab]
    print('  damaged escape sequences: %s' % (bad or 'none'))
    print()
    print('  verdict: %s' % ('the abstract is intact' if ok and not bad else 'something above needs attention'))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
