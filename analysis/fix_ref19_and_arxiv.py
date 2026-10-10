"""Fix the second duplicate pair, and add the arXiv DOIs that are verifiable.

TWO ENTRIES WERE OVERWRITTEN BY THE SAME MECHANISM

The conversion that rebuilt the reference list keyed each entry on first-author surname plus year, and
that key is not unique in this bibliography. It collided twice:

  * [7] and [8] are both (Kim, 2025). The embedder paper was overwritten by the fair-ranking paper.
    [7] has been restored.
  * [18] and [19] are both (Ekstrand, 2022). The TREC fair ranking track overview was overwritten by
    the Foundations and Trends review, so [19] currently duplicates [18] and carries the same DOI,
    while the text cites [19] for per-query exposure reporting in the TREC track.

Both are restored from the LaTeX bibliography, which held them correctly, and the duplicate DOI is
removed from [19] rather than left to imply two references are one work.

This is worth stating plainly because it is the same mistake three times in this revision: a key that
is unique in the source but not in the data. The first instance collapsed three section references
onto one number, the second matched a table row as a reference, and these two collapsed distinct
papers into one entry. Each was caught by reading the artifact rather than the writer's report.

THE arXiv DOIs

arXiv assigns DOIs under 10.48550 to every submission, and that mapping is mechanical: the suffix is
the arXiv identifier. So for entries whose identifier is stated, the DOI is derived rather than
guessed, which is why it can be added with confidence. Entries with no identifier, and books that
predate DOI assignment, are left alone and reported.
"""
import io
import json
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')
TEX = os.path.join(P, 'paper', 'latex', 'paperA_R1R2.tex')
LOG = os.path.join(P, 'results', 'doi_final_log.json')

FIXES = [('7', 'kim2025a'), ('19', 'ekstrand2022b')]


def tex_entry(key):
    s = io.open(TEX, encoding='utf-8').read()
    for chunk in s.split(chr(92) + 'bibitem')[1:]:
        i, j = chunk.find('{'), chunk.find('}', chunk.find('{'))
        if chunk[i + 1:j] != key:
            continue
        b = ' '.join(chunk[j + 1:].split())
        b = (b.replace(chr(92) + '&', '&').replace(chr(92) + '~', '~')
              .replace('{', '').replace('}', ''))
        return re.sub(r'\s+', ' ', b).strip()
    return None


def main():
    md = io.open(MD, encoding='utf-8').read()
    ri = md.find('## References')
    before = dict(re.findall(r'^\[(\d+)\] (.*)$', md[ri:], re.M))

    print('=== restoring the overwritten entries ===')
    for num, key in FIXES:
        good = tex_entry(key)
        if not good:
            print('  ABORT: %s missing from the tex' % key)
            return 1
        print('  [%s] was: %s' % (num, before.get(num, '')[:88]))
        print('  [%s] now: %s' % (num, good[:88]))
        md = re.sub(r'^\[%s\][^\n]*$' % num,
                    lambda m: '[%s] %s' % (num, good.replace('\\', '\\\\')),
                    md, count=1, flags=re.M)

    # the DOI must not be carried over from the entry that was overwritten
    ri = md.find('## References')
    cur = dict(re.findall(r'^\[(\d+)\] (.*)$', md[ri:], re.M))
    d18 = re.search(r'doi\.org/(\S+)', cur.get('18', ''))
    d19 = re.search(r'doi\.org/(\S+)', cur.get('19', ''))
    if d18 and d19 and d18.group(1) == d19.group(1):
        md = re.sub(r'^\[19\][^\n]*$',
                    lambda m: re.sub(r'\s*https://doi\.org/\S+\s*$', '', m.group(0)),
                    md, count=1, flags=re.M)
        print('  removed the duplicated DOI from [19]')

    # ---- arXiv DOIs, derived from the identifier rather than guessed
    print()
    print('=== arXiv DOIs (suffix is the identifier, so these are derived) ===')
    ri = md.find('## References')
    cur = dict(re.findall(r'^\[(\d+)\] (.*)$', md[ri:], re.M))
    added, log = 0, []
    for n, t in sorted(cur.items(), key=lambda x: int(x[0])):
        if 'doi.org' in t:
            continue
        m = re.search(r'arXiv[: ](\d{4}\.\d{4,5})', t)
        if not m:
            log.append({'n': n, 'doi': None, 'why': 'no arXiv identifier'})
            continue
        aid = m.group(1)
        doi = '10.48550/arXiv.%s' % aid
        line = '%s https://doi.org/%s' % (t.rstrip('.'), doi)
        md = re.sub(r'^\[%s\][^\n]*$' % n, lambda x: '[%s] %s' % (n, line),
                    md, count=1, flags=re.M)
        print('  [%-2s] %s  <- arXiv:%s' % (n, doi, aid))
        log.append({'n': n, 'doi': doi, 'why': 'derived from arXiv:%s' % aid})
        added += 1

    io.open(MD, 'w', encoding='utf-8', newline='\n').write(md)
    json.dump(log, open(LOG, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)

    check = io.open(MD, encoding='utf-8').read()
    ci = check.find('## References')
    fin = re.findall(r'^\[(\d+)\] (.*)$', check[ci:], re.M)
    d = dict(fin)
    print()
    print('--- verified by reading the file ---')
    print('  entries      : %d' % len(fin))
    print('  with a DOI   : %d' % sum(1 for _, t in fin if 'doi.org' in t))
    print('  still missing: %s' % [n for n, t in fin if 'doi.org' not in t])
    print()
    print('  [7]  %s' % d['7'][:96])
    print('  [8]  %s' % d['8'][:96])
    print('  [18] %s' % d['18'][:96])
    print('  [19] %s' % d['19'][:96])
    print()
    print('  [7]!=[8]   : %s' % (d['7'] != d['8']))
    print('  [18]!=[19] : %s' % (d['18'] != d['19']))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
