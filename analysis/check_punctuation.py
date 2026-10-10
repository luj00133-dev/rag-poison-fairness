"""Check the punctuation state after the em-dash pass, and report what remains and why."""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')
FENCE = '`' * 3


def prose_only(md):
    out, in_code = [], False
    for line in md.split('\n'):
        s = line.strip()
        if s.startswith(FENCE):
            in_code = not in_code
            continue
        if in_code or s.startswith(('|', '!')):
            continue
        out.append(line)
    return '\n'.join(out)


def main():
    md = io.open(MD, encoding='utf-8').read()
    body = prose_only(md)

    print('em dashes in prose : %d' % body.count('\u2014'))
    for m in re.finditer('\u2014', body):
        i = m.start()
        print('   ...%s...' % ' '.join(body[max(0, i - 95):i + 75].split()))
    print()
    print('double hyphens in prose: %d' % len(re.findall(r'--', body)))
    for m in list(re.finditer(r'--', body))[:16]:
        i = m.start()
        print('   ...%s...' % ' '.join(body[max(0, i - 78):i + 66].split()))
    print()
    print('numeric ranges using the em dash (must stay): %d'
          % len(re.findall(r'\d\s*\u2014\s*\d', body)))
    print('numeric ranges using a hyphen: %d'
          % len(re.findall(r'\d-\d', body)))
    print()
    print('semicolons in prose: %d' % body.count('; '))
    print('words: %d' % len(md.split()))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
