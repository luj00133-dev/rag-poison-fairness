"""Restore reference [7] and add the missing DOIs.

TWO PROBLEMS, ONE OF WHICH I CAUSED

Entry [7] in the reference list is currently a duplicate of [8], both giving Kim and Diaz's "Towards
fair RAG". But the manuscript cites [7] as the work that "reverse-biases a small embedder to cancel a
larger generator's bias", which is Kim, Springer, Raghunathan and Sap, "Mitigating bias in RAG:
Controlling the embedder". Both are 2025 and both begin with an author named Kim, and the conversion
that rebuilt the list keyed each entry on first-author surname plus year, so the second overwrote the
first. The LaTeX bibliography holds both, so the correct entry is recovered from there.

This is the third defect in this revision caused by a matching key that was not specific enough: the
first collapsed three section references onto one number, the second matched a table row as a
reference. The pattern is worth naming: a key that is unique in the source but not in the data will
silently overwrite.

The second problem is the one that was asked for: eighteen entries carry no DOI. Each is resolved
through Crossref by bibliographic query, and a DOI is only written when the returned record's title
matches the entry's title closely enough that a wrong match is implausible. Where no confident match is
found, the entry is left alone and reported, because a wrong DOI is worse than a missing one.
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
TEX = os.path.join(P, 'paper', 'latex', 'paperA_R1R2.tex')
LOG = os.path.join(P, 'results', 'doi_resolution.json')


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


def tex_entry(want_key):
    s = io.open(TEX, encoding='utf-8').read()
    for chunk in s.split(chr(92) + 'bibitem')[1:]:
        i, j = chunk.find('{'), chunk.find('}', chunk.find('{'))
        if chunk[i + 1:j] != want_key:
            continue
        body = ' '.join(chunk[j + 1:].split())
        body = (body.replace(chr(92) + '&', '&').replace(chr(92) + '~', '~')
                    .replace('{', '').replace('}', ''))
        return re.sub(r'\s+', ' ', body).strip()
    return None


def norm(s):
    return re.sub(r'[^a-z0-9 ]', '', s.lower())


def title_of(entry):
    """The title is the text between the year and the venue."""
    m = re.search(r'\(\d{4}\)\.\s*(.+?)\.\s', entry)
    if m:
        return m.group(1)
    m = re.search(r'\(\d{4}\)\.\s*(.+)$', entry)
    return m.group(1) if m else entry


def similar(a, b):
    """Token overlap, which is enough to reject a wrong match and cheap to reason about."""
    ta, tb = set(norm(a).split()), set(norm(b).split())
    if not ta or not tb:
        return 0.0
    return len(ta & tb) / min(len(ta), len(tb))


def resolve(title, authors):
    """Ask Crossref for the work and return a DOI only on a confident title match."""
    q = urllib.parse.quote(title[:180])
    d = get('https://api.crossref.org/works?query.bibliographic=%s&rows=5&mailto=%s'
            % (q, MAILTO))
    if '_error' in d:
        return None, 'query failed: %s' % d['_error']
    best, best_s = None, 0.0
    for it in (d.get('message') or {}).get('items') or []:
        t = (it.get('title') or [''])[0]
        s = similar(title, t)
        if s > best_s:
            best, best_s = it, s
    if best is None:
        return None, 'no candidates'
    if best_s < 0.75:
        return None, 'best match only %.2f similar: %s' % (best_s, (best.get('title') or [''])[0][:60])
    return best.get('DOI'), '%.2f -> %s' % (best_s, (best.get('title') or [''])[0][:52])


def main():
    md = io.open(MD, encoding='utf-8').read()

    # ---- 1. restore entry [7]
    good7 = tex_entry('kim2025a')
    if not good7:
        print('ABORT: kim2025a not found in the tex')
        return 1
    ri = md.find('## References')
    m7 = re.search(r'^\[7\][^\n]*$', md[ri:], re.M)
    if not m7:
        print('ABORT: entry [7] not found')
        return 1
    cur7 = m7.group(0)
    md = md[:ri + m7.start()] + '[7] ' + good7 + md[ri + m7.end():]
    print('restored [7]:')
    print('   was: %s' % cur7[:100])
    print('   now: [7] %s' % good7[:100])
    io.open(MD, 'w', encoding='utf-8', newline='\n').write(md)

    # ---- 2. resolve the missing DOIs
    md = io.open(MD, encoding='utf-8').read()
    ri = md.find('## References')
    head, tail = md[:ri], md[ri:]
    ents = list(re.finditer(r'^\[(\d+)\][^\n]*$', tail, re.M))
    log = []
    print()
    print('entries lacking a DOI: %d' % sum(1 for m in ents if 'doi.org' not in m.group(0)))
    for m in ents:
        line = m.group(0)
        if 'doi.org' in line:
            continue
        num = m.group(1)
        entry = line[4:].strip()
        t = title_of(entry)
        if len(t.split()) < 3:
            print('  [%-2s] skipped, no usable title' % num)
            log.append({'n': num, 'title': t, 'doi': None, 'why': 'no usable title'})
            continue
        doi, why = resolve(t, entry)
        print('  [%-2s] %-58s %s' % (num, t[:58], why))
        log.append({'n': num, 'title': t, 'doi': doi, 'why': why})
        if doi:
            new = line.rstrip() + ' https://doi.org/%s' % doi
            start = ri + m.start()
            end = ri + m.end()
            md = md[:start] + new + md[end:]
            ri = md.find('## References')
        time.sleep(1)

    io.open(MD, 'w', encoding='utf-8', newline='\n').write(md)
    json.dump(log, open(LOG, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)

    # ---- verify by reading
    check = io.open(MD, encoding='utf-8').read()
    ci = check.find('## References')
    ents = re.findall(r'^\[(\d+)\] (.*)$', check[ci:], re.M)
    with_doi = [n for n, t in ents if 'doi.org' in t]
    print()
    print('--- verified by reading the file ---')
    print('  entries        : %d' % len(ents))
    print('  with a DOI     : %d' % len(with_doi))
    print('  still missing  : %s' % [n for n, t in ents if 'doi.org' not in t])
    print('  duplicate titles: %s'
          % [t[:40] for t in
             [x for x in set(t for _, t in ents) if [y for _, y in ents].count(x) > 1]] or 'none')
    print()
    print('log -> %s' % LOG)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
