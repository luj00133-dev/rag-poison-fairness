"""Add the arXiv DOI to reference [2], which the LaTeX remnants had blocked.

The previous attempt reported success but the file was unchanged: the entry was read before the
cleanup and the substitution was built from the pre-cleanup text, so the pattern no longer matched what
was in the file by the time it ran. Reading the entry again immediately before writing removes that
class of mistake, and the write is followed by a re-read of the entry rather than of the variable.

arXiv assigns DOIs under the 10.48550 prefix, and the suffix is the identifier, so this DOI is derived
from the identifier in the entry rather than looked up and guessed.
"""
import io
import re

P = r'G:\keyan\projects\rag-poison-fairness\paper\manuscript_R1R2_v1.md'


def main():
    md = io.open(P, encoding='utf-8').read()
    ci = md.find('## References')

    # read the entry NOW, not from an earlier parse
    m = re.search(r'^\[2\][^\n]*$', md[ci:], re.M)
    if not m:
        print('ABORT: entry [2] not found')
        return 1
    line = m.group(0)
    print('before: ...%s' % line[-64:])

    if 'doi.org' in line:
        print('already carries a DOI; nothing to do')
        return 0

    idm = re.search(r'arXiv[: ](\d{4}\.\d{4,5})', line)
    if not idm:
        print('ABORT: no arXiv identifier in entry [2]')
        return 1

    doi = '10.48550/arXiv.%s' % idm.group(1)
    newline = line.rstrip() + ' https://doi.org/%s' % doi
    md = md[:ci + m.start()] + newline + md[ci + m.end():]
    io.open(P, 'w', encoding='utf-8', newline='\n').write(md)

    # verify by re-reading the file, not the variable
    chk = io.open(P, encoding='utf-8').read()
    ci2 = chk.find('## References')
    d = dict(re.findall(r'^\[(\d+)\] (.*)$', chk[ci2:], re.M))
    print('after : ...%s' % d['2'][-64:])
    ents = list(d.items())
    withdoi = [n for n, t in ents if 'doi.org' in t]
    print()
    print('entries      : %d' % len(ents))
    print('with a DOI   : %d' % len(withdoi))
    print('without      : %s' % [n for n, t in ents if 'doi.org' not in t])
    print('words        : %d' % len(chk.split()))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
