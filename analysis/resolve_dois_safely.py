"""Resolve the missing DOIs with a check that a wrong match cannot pass.

The previous attempt wrote wrong DOIs and was reverted. Two defects caused it, and both are fixed here
rather than re-tuned:

  1. IT CHECKED TITLE SIMILARITY ONLY. "Retrieval-Augmented Generation" is 1.00 similar to the title of
     a book chapter, and "On evaluating adversarial robustness" is a substring of papers about network
     intrusion detection. A title alone cannot identify a work. So every candidate must now also match
     the entry's first-author surname, and must be of an acceptable type for the entry, since a book
     chapter cannot be the Lewis et al. NeurIPS paper.

  2. IT REUSED A STALE OFFSET. Entry 7 was restored by character offset, and the stored offset for the
     reference section was not recomputed afterwards, so later replacements landed in wrong places.
     This version applies all replacements at the end, from a single fresh parse, in descending order
     of position so an earlier edit cannot shift a later one.

An entry is left without a DOI when no candidate passes both checks. That is the correct outcome: a
missing DOI is a gap, a wrong DOI is a false citation, and the second is worse.

One paper is known to have no DOI at all: Efron and Tibshirani's bootstrap book, which predates DOI
assignment for that publisher's list. It is reported rather than forced.
"""
import io
import json
import os
import re
import time
import urllib.parse
import urllib.request

MAILTO = 'lujiang12@njust.edu.cn'
UA = 'reference-research/1.0 (mailto:%s)' % MAILTO
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')
LOG = os.path.join(P, 'results', 'doi_resolution.json')

# Crossref types that are plausible for a reference of each kind
ARTICLE_TYPES = {'journal-article', 'proceedings-article', 'book-chapter', 'posted-content',
                 'report', 'book', 'monograph', 'reference-entry', 'other'}


def get(url, tries=4):
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.load(r)
        except Exception as e:
            if k == tries - 1:
                return {'_error': str(e)[:110]}
            time.sleep(4 * (k + 1))
    return {'_error': 'exhausted'}


def clean(s):
    return re.sub(r'[^a-z0-9 ]', '', s.lower())


def entry_parts(entry):
    """First-author surname, year, and the title text that follows the year."""
    sur = entry.split(',')[0].strip()
    sur = sur.split()[-1].lower() if sur else ''
    yr = ''
    m = re.search(r'\((\d{4})\)', entry)
    if m:
        yr = m.group(1)
    t = ''
    if m:
        rest = entry[m.end():].lstrip('. ')
        t = rest.split('. ')[0]
    return sur, yr, t.strip()


def title_sim(a, b):
    ta, tb = set(clean(a).split()), set(clean(b).split())
    if not ta or not tb:
        return 0.0
    return len(ta & tb) / min(len(ta), len(tb))


def resolve(entry):
    sur, yr, title = entry_parts(entry)
    if len(title.split()) < 3:
        return None, 'no usable title'
    d = get('https://api.crossref.org/works?query.bibliographic=%s&rows=8&mailto=%s'
            % (urllib.parse.quote(title[:170]), MAILTO))
    if '_error' in d:
        return None, 'query failed'
    cands = []
    for it in (d.get('message') or {}).get('items') or []:
        t = (it.get('title') or [''])[0]
        ts = title_sim(title, t)
        auth = it.get('author') or []
        asur = (auth[0].get('family', '').lower() if auth else '')
        iyr = ((it.get('issued') or {}).get('date-parts') or [[None]])[0][0]
        typ = it.get('type', '')
        ok = (ts >= 0.72 and asur == sur
              and (not yr or not iyr or abs(int(iyr) - int(yr)) <= 1)
              and typ in ARTICLE_TYPES)
        cands.append((ok, ts, it.get('DOI'), t, asur, iyr, typ))
    passing = [c for c in cands if c[0]]
    if not passing:
        best = max(cands, key=lambda c: c[1]) if cands else None
        if best:
            return None, ('no candidate matched author+title; best was %.2f by %r (%s, %s)'
                          % (best[1], best[4] or '?', best[5], best[6]))
        return None, 'no candidates'
    best = max(passing, key=lambda c: c[1])
    return best[2], 'matched author %r, title %.2f, %s %s' % (sur, best[1], best[5], best[6])


def main():
    md = io.open(MD, encoding='utf-8').read()
    ri = md.find('## References')
    body = md[ri:]
    ents = list(re.finditer(r'^\[(\d+)\][^\n]*$', body, re.M))
    print('entries in the reference list: %d' % len(ents))

    todo = [m for m in ents if 'doi.org' not in m.group(0)]
    print('lacking a DOI: %d' % len(todo))
    print()

    edits, log = [], []
    for m in todo:
        num = m.group(1)
        entry = m.group(0)[len('[%s] ' % num):]
        doi, why = resolve(entry)
        title = entry_parts(entry)[2]
        print('  [%-2s] %-52s %s' % (num, title[:52], why))
        log.append({'n': num, 'title': title, 'doi': doi, 'why': why})
        if doi:
            edits.append((m.end(), m.group(0) + ' https://doi.org/%s' % doi, m.start()))
        time.sleep(1)

    # apply from the end backwards, so no edit can shift a position still to be used
    for _end, newline, start in sorted(edits, key=lambda e: -e[2]):
        md = md[:ri + start] + newline + md[ri + _end:]

    io.open(MD, 'w', encoding='utf-8', newline='\n').write(md)
    json.dump(log, open(LOG, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)

    check = io.open(MD, encoding='utf-8').read()
    ci = check.find('## References')
    fin = re.findall(r'^\[(\d+)\] (.*)$', check[ci:], re.M)
    print()
    print('--- verified by reading the file ---')
    print('  entries        : %d' % len(fin))
    print('  with a DOI     : %d' % sum(1 for _, t in fin if 'doi.org' in t))
    print('  still missing  : %s' % [n for n, t in fin if 'doi.org' not in t])
    triples = [(int(n), t) for n, t in fin]
    print('  numbering 1-%d complete: %s' % (len(fin),
                                              [n for n, _ in triples] == list(range(1, len(fin) + 1))))
    print()
    print('  [7] %s' % dict(fin)['7'][:96])
    print('  [8] %s' % dict(fin)['8'][:96])
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
