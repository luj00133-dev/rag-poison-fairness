"""Remove LaTeX brace-grouping from prose, and add a lint rule so it cannot come back.

THE DEFECT

Figure 3's caption read "held constant at 17{,}792 passages" in the Word file. The braces are LaTeX's
grouping syntax, used in the source to stop a thousands comma being read as a list separator. Pandoc
typesets the mathematics around them correctly and leaves the braces themselves, so a reader of the Word
manuscript sees raw markup in the middle of a caption.

It appeared in prose rather than in a formula, which is why the existing checks missed it: they look for
unrendered mathematics, and this is not mathematics, it is an escape that leaked out of a caption.

THE FIX

The comma is written plainly. The lint check that guards against unrendered markup gains a rule for
brace-grouping outside a math span, since the same fault could equally have reached a heading or a table
caption.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')
LINT = os.path.join(P, 'analysis', 'lint_paper.py')

RULE = '''

def check_brace_grouping(md):
    """Brace-grouping outside a math span, which pandoc leaves in the output verbatim.

    LaTeX writes 17{,}792 to stop the comma being read as a list separator. Inside $...$ pandoc handles
    it; in prose it survives into the Word file as "17{,}792", which is what a reader would see.
    """
    problems = []
    for m in re.finditer(r'\\{[,.]\\}', md):
        # an odd number of dollar signs before the match means we are inside a math span
        if md[:m.start()].count('$') % 2 == 1:
            continue
        line = md[:m.start()].count('\\n') + 1
        problems.append('line %d: brace grouping outside math: %r'
                        % (line, md[max(0, m.start() - 40):m.end() + 20].replace('\\n', ' ')))
    return problems
'''


def main():
    md = io.open(MD, encoding='utf-8').read()
    lines = md.split('\n')

    n = 0
    for i, l in enumerate(lines):
        if '{,}' in l or '{.}' in l:
            # only outside math, decided by counting dollar signs on the line
            if l.count('$') % 2 == 0:
                before = l
                l = l.replace('{,}', ',').replace('{.}', '.')
                lines[i] = l
                n += 1
                print('  L%d fixed: %s' % (i + 1, before.strip()[:90]))
    md = '\n'.join(lines)
    io.open(MD, 'w', encoding='utf-8', newline='\n').write(md)
    print('prose brace-groupings removed: %d' % n)

    # a general sweep: any brace group with no backslash inside it, outside math
    leftover = [m.group(0) for m in re.finditer(r'\\{[^\\\\{}]{1,6}\\}', md)
                if md[:m.start()].count('$') % 2 == 0]
    print('remaining bare brace groups outside math: %s' % (leftover or 'none'))

    # add the lint rule
    s = io.open(LINT, encoding='utf-8').read()
    if 'check_brace_grouping' not in s:
        s = s.replace('\ndef main(', RULE + '\n\ndef main(', 1)
        io.open(LINT, 'w', encoding='utf-8', newline='\n').write(s)
        print('lint_paper.py gained check_brace_grouping')
    else:
        print('lint rule already present')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
