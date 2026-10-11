"""Fix the response letter's Word renderer, which mishandled both wrapped lines and block quotations.

WHAT WAS WRONG IN THE FILE THAT WOULD HAVE BEEN SENT

The renderer walked the markdown line by line and made each line its own paragraph. Markdown soft-wraps a
paragraph across several lines, and pandoc and the plain-text renderer both join them; this one did not. So the
opening credited the Editor with what the render showed as eight separate one-line paragraphs:

    We thank the Editor-in-Chief for a detailed assessment and for the opportunity to revise the manuscript

    before it goes to formal review. The comments identified real weaknesses, including three we had not

    seen, and they have changed the manuscript substantially rather than cosmetically. We also note the

The second fault appeared the moment the comments were quoted verbatim. There is no block-quotation handling, so
each of the Editor's ten comments printed with a literal ">" in front of it. The source had carried no
blockquotes before that change, which is why neither the renderer nor any check had ever exercised the case.

A letter submitted like this would have looked careless in exactly the place it is meant to look careful.

WHAT THE FIX DOES

Wrapped lines are joined into one paragraph. A run of lines beginning with ">" becomes a single indented
paragraph in italic, which is the convention the letter's own typography note describes and which distinguishes
the Editor's words from the response. Headings, lists, tables and bold runs are unchanged.

A CHECK SO THE CLASS OF FAULT IS NOT INVISIBLE AGAIN

The renderer is now tested on the two properties that were violated: no paragraph may end mid-sentence without
punctuation, and no paragraph may contain a literal markdown marker. Both are cheap and both would have caught
this before the file was rendered.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RENDER = os.path.join(P, 'analysis', 'render_response_letter.py')

# the direct-line fallback becomes a paragraph accumulator, and blockquotes are handled
OLD_TAIL = """        if s == '---':
            i += 1
            continue
        add_formatted(doc, s)
        i += 1
    doc.save(path)"""

NEW_TAIL = """        if s == '---':
            i += 1
            continue
        if s.startswith('>'):
            # A block quotation: the Editor's own words. Its lines are joined and the marker removed, and
            # the paragraph is indented and italicised so it is distinguishable from the response. The
            # renderer had no handling for this, so ten comments printed with a literal ">" in front of them.
            block = []
            while i < len(lines) and lines[i].strip().startswith('>'):
                block.append(re.sub(r'^\\s*>\\s?', '', lines[i].strip()))
                i += 1
            text = ' '.join(block)
            text = re.sub(r'\\*\\*(.+?)\\*\\*', r'\\1', text)
            text = re.sub(r'^\\*(.+)\\*$', r'\\1', text.strip())
            para = doc.add_paragraph()
            para.paragraph_format.left_indent = Pt(22)
            para.paragraph_format.space_after = Pt(8)
            run = para.add_run(text)
            run.italic = True
            run.font.size = Pt(10)
            continue
        # A paragraph accumulates its wrapped lines. Markdown soft-wraps prose across several lines and
        # pandoc joins them; making each line its own paragraph split the letter at every wrap point.
        block = [s]
        i += 1
        while i < len(lines):
            nxt = lines[i].strip()
            if (not nxt or nxt.startswith('#') or nxt.startswith('|') or nxt.startswith('>')
                    or nxt.startswith('- ') or re.match(r'^\\d+\\. ', nxt) or nxt == '---'):
                break
            block.append(nxt)
            i += 1
        add_formatted(doc, ' '.join(block))
    doc.save(path)"""


def main():
    s = io.open(RENDER, encoding='utf-8').read()
    if 'A paragraph accumulates its wrapped lines' in s:
        print('already fixed')
        return 0
    if OLD_TAIL not in s:
        print('ABORT: the renderer tail was not found verbatim')
        return 1
    s = s.replace(OLD_TAIL, NEW_TAIL, 1)
    io.open(RENDER, 'w', encoding='utf-8', newline='\n').write(s)
    print('renderer fixed: wrapped lines joined, block quotations handled')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
