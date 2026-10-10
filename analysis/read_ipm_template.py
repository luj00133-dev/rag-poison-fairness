"""Read the IP&M template instructions in full: the untruncated paragraphs, the table, and the styles."""
import docx

P = ('C:/Users/Administrator/.dsh/attachments/v1/files/ec/'
     'ec9c289a2643d62f4121327068e486804c857c1bb2fa0cdd9060450c1ff4c23f/'
     '2110071135_ip_m-template-instructions.docx')


def main():
    d = docx.Document(P)
    print('=== paragraphs, untruncated, with their style names ===')
    for i, para in enumerate(d.paragraphs):
        t = para.text.strip()
        if not t:
            continue
        print('[%2d] style=%-22s %s' % (i, para.style.name, t))
        print()
    print()
    print('=== tables ===')
    for ti, t in enumerate(d.tables):
        print('table %d: %d rows x %d cols, style=%s' % (ti, len(t.rows), len(t.columns), t.style.name if t.style else '-'))
        for r in t.rows:
            print('   | ' + ' | '.join(c.text.strip()[:34] for c in r.cells))
    print()
    print('=== available styles in the template ===')
    for s in d.styles:
        try:
            kind = s.type
        except Exception:
            kind = '?'
        print('  %-30s %s' % (s.name, kind))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
