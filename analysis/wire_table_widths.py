"""Wire the table-width fixing into both build scripts, so it happens on every build.

Running it as a separate pass works once and is lost on the next rebuild, which is the pattern behind
several of the defects in this revision: a fix applied by hand to an artefact rather than to the process
that produces it. Both builders therefore call it, so the widths survive a rebuild.
"""
import io
import os

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUILDER = os.path.join(P, 'paper', 'build_manuscript_docx.py')
ANON = os.path.join(P, 'analysis', 'make_anonymized.py')

CALL = ('    # column widths are set from the content, or pandoc gives every column an equal share and\n'
        '    # a column holding a long label wraps while a numeric column carries slack\n'
        '    set_table_widths(OUT)\n')

IMPORT_GUARD = ''


def patch(path, after_marker, call, label):
    s = io.open(path, encoding='utf-8').read()
    if 'set_table_widths(' in s and call in s:
        print('%s: already wired' % label)
        return True
    if after_marker not in s:
        print('%s: anchor not found: %r' % (label, after_marker[:60]))
        return False
    s = s.replace(after_marker, after_marker + call, 1)
    io.open(path, 'w', encoding='utf-8', newline='\n').write(s)
    print('%s: wired in' % label)
    return True


def main():
    # the builder is a script in paper/, so it can import the helper directly
    ok1 = patch(BUILDER,
                '    n_borders, n_rules = remove_title_rule(OUT)\n',
                CALL, 'build_manuscript_docx.py')

    # the anonymizer lives in analysis/ and needs the module on its path
    helper = ('\n\ndef set_table_widths(path):\n'
              '    """Size each table\'s columns from its content."""\n'
              '    import sys as _sys\n'
              '    _sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(\n'
              '        os.path.abspath(__file__))), "analysis"))\n'
              '    import fix_table_widths as _ftw\n'
              '    import docx as _docx\n'
              '    d = _docx.Document(path)\n'
              '    sec = d.sections[0]\n'
              '    usable = sec.page_width - sec.left_margin - sec.right_margin\n'
              '    for t in d.tables:\n'
              '        _ftw.set_table_layout_fixed(t)\n'
              '        w = _ftw.ideal_widths(t, usable)\n'
              '        for row in t.rows:\n'
              '            for i, cell in enumerate(row.cells):\n'
              '                if i < len(w):\n'
              '                    cell.width = _ftw.Emu(w[i])\n'
              '        for i, col in enumerate(t.columns):\n'
              '            if i < len(w):\n'
              '                col.width = _ftw.Emu(w[i])\n'
              '    d.save(path)\n')

    s = io.open(ANON, encoding='utf-8').read()
    if 'def set_table_widths' not in s:
        s = s.replace('def main()', helper + '\n\ndef main()', 1)
        io.open(ANON, 'w', encoding='utf-8', newline='\n').write(s)
        print('make_anonymized.py: helper added')

    ok2 = patch(ANON, "    print('wrote %s (%d bytes)' % (out, os.path.getsize(out)))\n",
                CALL, 'make_anonymized.py')
    return 0 if (ok1 and ok2) else 1


if __name__ == '__main__':
    raise SystemExit(main())
