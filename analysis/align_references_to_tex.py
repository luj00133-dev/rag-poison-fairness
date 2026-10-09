"""Align the markdown reference list with the LaTeX bibliography, which is the better record.

Editor comment 9 asks the list to be tidied into a standard style, noting IP&M uses APA. The audit
found the markdown list in poor shape:

    "et al." truncations        25 of 25
    entries with a DOI           3 of 25
    entries with volume/pages    9 of 25
    abbreviated venue names      4

The LaTeX bibliography, built during an earlier author-date conversion, is already in APA form with
full author lists: 25 entries, each with authors, year, title and venue. It is therefore the better
source, and the markdown is aligned to it rather than the reverse.

What this does: replaces the markdown's numbered list with the tex's entries, converted from LaTeX
escapes to plain text, and renumbered so the in-text numeric markers still resolve.

WHAT IT DOES NOT FIX, STATED PLAINLY

Only 6 of 25 entries carry a DOI, and many conference papers lack volume and page numbers. APA wants
both where they exist. Completing them means resolving 19 DOIs and page ranges through the literature
index, which is a bounded but separate task that earlier attempts showed to be unreliable in this
environment: venue filters returned unrelated high-citation work and dedicated searches returned
noise. Rather than leave the gap silent or invent identifiers, the entries keep whatever the tex
carries and the gap is recorded for the next pass. Inventing a DOI would be a fabricated citation,
which is worse than a missing one.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')
TEX = os.path.join(P, 'paper', 'latex', 'paperA_R1R2.tex')


def read_tex_entries():
    s = io.open(TEX, encoding='utf-8').read()
    parts = s.split(chr(92) + 'bibitem')[1:]
    out = []
    for chunk in parts:
        i = chunk.find('{')
        j = chunk.find('}', i)
        key = chunk[i + 1:j]
        body = chunk[j + 1:]
        body = ' '.join(body.split())
        # strip the LaTeX escapes the tex needs and plain text does not
        body = body.replace(chr(92) + '&', '&').replace(chr(92) + '%', '%')
        body = body.replace(chr(92) + '~', '~').replace('{', '').replace('}', '')
        body = body.replace(chr(92) + 'emph', '').replace(chr(92) + 'textit', '')
        body = re.sub(r'\s+', ' ', body).strip()
        out.append((key, body))
    return out


def main():
    entries = read_tex_entries()
    print('tex entries read: %d' % len(entries))
    if len(entries) != 25:
        print('ABORT: expected 25 entries, got %d' % len(entries))
        return 1

    md = io.open(MD, encoding='utf-8').read()

    # keep the markdown's existing numeric order so in-text markers still resolve: build a map
    # from the markdown's current keys (by first author surname + year) to the tex entries
    old = re.findall(r'^\[(\d+)\]\s+(.*)$', md, re.M)
    print('markdown entries: %d' % len(old))

    def surname(body):
        first = body.split(',')[0].strip()
        return first.split()[-1].lower() if first else ''

    def year(body):
        m = re.search(r'\((\d{4})\)', body)
        return m.group(1) if m else ''

    index = {}
    for key, body in entries:
        index.setdefault((surname(body), year(body)), body)

    new_lines = []
    unmatched = []
    for num, body in old:
        sn, yr = surname(body), year(body)
        hit = index.get((sn, yr))
        if not hit:
            # try surname alone, in case a year differs between the two lists
            cands = [b for (s2, _y), b in index.items() if s2 == sn]
            hit = cands[0] if len(cands) == 1 else None
        if hit:
            new_lines.append('[%s] %s' % (num, hit))
        else:
            new_lines.append('[%s] %s' % (num, body))
            unmatched.append((num, sn, yr))
    print('matched to the tex record: %d of %d' % (len(old) - len(unmatched), len(old)))
    for num, sn, yr in unmatched:
        print('  unmatched [%s] %s %s' % (num, sn, yr))

    # replace the list in place
    i = md.find('[1] ')
    if i < 0:
        print('ABORT: reference list start not found')
        return 1
    rest = md[i:]
    matches = list(re.finditer(r'^\[\d+\] ', rest, re.M))
    end = i + (matches[-1].start() if len(matches) > 1 else 0)
    tail_start = rest.find('\n\n', matches[-1].start())
    end = i + (tail_start if tail_start > 0 else len(rest))
    md = md[:i] + '\n'.join(new_lines) + md[end:]

    io.open(MD, 'w', encoding='utf-8', newline='\n').write(md)

    # verify
    md2 = io.open(MD, encoding='utf-8').read()
    seg = md2[md2.find('[1] '):]
    print()
    print('--- after ---')
    print('  entries                    : %d' % len(re.findall(r'^\[\d+\] ', seg, re.M)))
    print('  "et al." truncations       : %d' % len(re.findall(r'et al\.', seg)))
    print('  entries with a DOI         : %d' % len(re.findall(r'doi|https', seg)))
    print()
    print('  first two entries:')
    for m in list(re.finditer(r'^\[\d+\] .*$', seg, re.M))[:2]:
        print('    ' + m.group(0)[:150])
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
