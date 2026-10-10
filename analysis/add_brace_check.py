"""Add a brace-grouping check to the Word build's verification.

The existing check looks for LaTeX macros of the form \\name{...}. Figure 3's caption contained
"17{,}792", which has no macro name and so passed that check while being plainly visible to a reader.
The new check looks for brace groups in the built text, which is where the reader sees them.
"""
import io
import os

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUILDER = os.path.join(P, 'paper', 'build_manuscript_docx.py')

OLD = "    print('  LaTeX markup in text      : %d' % len(leaked))\n"

NEW = (
    "    print('  LaTeX markup in text      : %d' % len(leaked))\n"
    "\n"
    "    # Brace grouping in prose. LaTeX writes 17{,}792 to stop a thousands comma being read as a\n"
    "    # separator, and pandoc leaves the braces behind when they sit outside a math span, so the\n"
    "    # reader of the Word file sees raw markup in the middle of a caption. The check above looks\n"
    "    # for macros of the form \\name{...} and this has no macro name, which is why it passed.\n"
    "    braces = re.findall(r'\\{[,.\\s]?\\}', c['text'])\n"
    "    print('  brace-grouping in text    : %d %s' % (len(braces), braces[:4]))\n"
    "    missing += ['brace-grouping in prose: %s' % braces[:4]] if braces else []\n"
)


def main():
    s = io.open(BUILDER, encoding='utf-8').read()
    if 'brace-grouping in text' in s:
        print('already present')
        return 0
    if OLD not in s:
        print('ABORT: anchor not found')
        return 1
    s = s.replace(OLD, NEW, 1)
    io.open(BUILDER, 'w', encoding='utf-8', newline='\n').write(s)
    print('brace check added')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
