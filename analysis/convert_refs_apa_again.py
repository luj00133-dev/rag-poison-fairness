"""Convert the first 25 reference entries to the APA form held in the LaTeX bibliography.

WHY THIS IS BEING DONE A SECOND TIME

An earlier script reported converting all 25 entries to full author lists with 14 DOIs, and a commit
message recorded that result. It was wrong. Checking the committed file rather than the script's output
shows entries 1 to 25 still in the original abbreviated form -- "P. Lewis, E. Perez, A. Piktus, et al."
with no year in APA position and no DOI -- and only the six entries added afterwards are in APA. The
earlier verification counted matches for the pattern "doi|https" anywhere in the reference section,
which the six new entries satisfied, and it never checked that the substitution had landed.

The lesson, recorded because it is the second time in this revision that a success report did not
survive contact with the file: verify by reading the artifact, not by trusting the writer's summary.

WHAT THIS DOES

The LaTeX bibliography holds the 25 entries with full author lists and no truncation, so the markdown
list is rebuilt from it, matched by first-author surname and year. Each replacement is checked after
writing by re-reading the file, and the check counts entries that actually begin with a surname and
carry a year in parentheses.

WHAT IT DOES NOT DO

It does not invent DOIs. Eleven of the 25 still lack one, because the tex bibliography lacks it too,
and completing them needs identifier resolution that has not been reliable here. That gap is reported
rather than filled.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')
TEX = os.path.join(P, 'paper', 'latex', 'paperA_R1R2.tex')


def tex_entries():
    s = io.open(TEX, encoding='utf-8').read()
    out = []
    for chunk in s.split(chr(92) + 'bibitem')[1:]:
        i, j = chunk.find('{'), chunk.find('}', chunk.find('{'))
        key = chunk[i + 1:j]
        body = ' '.join(chunk[j + 1:].split())
        body = (body.replace(chr(92) + '&', '&').replace(chr(92) + '%', '%')
                    .replace(chr(92) + '~', '~').replace('{', '').replace('}', ''))
        body = re.sub(r'\s+', ' ', body).strip()
        out.append((key, body))
    return out


def surname(body):
    first = body.split(',')[0].strip()
    return first.split()[-1].lower() if first else ''


def year(body):
    m = re.search(r'\((\d{4})\)', body)
    return m.group(1) if m else ''


def main():
    entries = tex_entries()
    print('tex entries: %d' % len(entries))
    md = io.open(MD, encoding='utf-8').read()

    old = re.findall(r'^\[(\d+)\] (.*)$', md, re.M)
    print('markdown entries: %d' % len(old))

    index = {}
    for key, body in entries:
        index.setdefault((surname(body), year(body)), body)

    new_lines, unmatched = [], []
    for num, body in old:
        n = int(num)
        if n > 25:                      # the six added afterwards are already APA
            new_lines.append('[%s] %s' % (num, body))
            continue
        sn, yr = surname(body), year(body)
        hit = index.get((sn, yr))
        if not hit:
            cands = [b for (s2, _y), b in index.items() if s2 == sn]
            hit = cands[0] if len(cands) == 1 else None
        if hit:
            new_lines.append('[%s] %s' % (num, hit))
        else:
            new_lines.append('[%s] %s' % (num, body))
            unmatched.append('[%s] %s %s' % (num, sn, yr))

    print('matched: %d of 25' % (25 - len(unmatched)))
    for u in unmatched:
        print('  unmatched %s' % u)

    # Replace exactly the numbered entries, and only inside the References section. Two earlier
    # attempts failed on this boundary. The first searched for a blank line after the last entry
    # and, finding none because the list ends the file, took the end of the document as the
    # boundary and deleted everything from the first entry onward. The second anchored to line
    # ends, which fixed that, but still matched a table row in Section 6.2 that begins with the
    # characters "[2]." -- a header row of the rate sweep, not a reference. Scoping the search to
    # the text after the References heading removes both failure modes, and the count is asserted
    # so that a mismatch stops the edit instead of silently truncating the manuscript.
    ref_head = md.find('## References')
    if ref_head < 0:
        print('ABORT: no References heading')
        return 1
    body = md[ref_head:]
    marks = list(re.finditer(r'^\[\d+\][^\n]*$', body, re.M))
    if len(marks) != 31:
        print('ABORT: expected 31 entries inside References, found %d' % len(marks))
        return 1
    start = ref_head + marks[0].start()
    end = ref_head + marks[-1].end()
    print('replacing %d entries, chars %d to %d of %d' % (len(marks), start, end, len(md)))
    md = md[:start] + '\n'.join(new_lines) + md[end:]

    io.open(MD, 'w', encoding='utf-8', newline='\n').write(md)

    # verify by re-reading the file, which is what the earlier attempt failed to do
    check = io.open(MD, encoding='utf-8').read()
    ci = check.find('## References')
    tail = check[ci:]
    ents = re.findall(r'^\[(\d+)\] (.*)$', tail, re.M)
    et = [n for n, t in ents if 'et al.' in t]
    do = [n for n, t in ents if 'doi.org' in t or 'doi:' in t]
    apa = [n for n, t in ents if re.match(r'^[A-Z][A-Za-zÀ-ÿ\'\-]+, [A-Z]\.', t)
           and re.search(r'\(\d{4}\)', t)]
    print()
    print('--- verified by reading the written file ---')
    print('  entries                : %d' % len(ents))
    print('  with et al. truncation : %d %s' % (len(et), et))
    print('  with a DOI             : %d' % len(do))
    print('  in APA author-year form: %d' % len(apa))
    print()
    for n, t in ents[:2]:
        print('  [%s] %s' % (n, t[:118]))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
