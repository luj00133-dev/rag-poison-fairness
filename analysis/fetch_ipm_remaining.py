"""Fetch the remaining IP&M records through the endpoint that works.

Individual DOI lookups (api.crossref.org/works/{doi}) time out in this environment, while the journal
query endpoint (api.crossref.org/journals/{issn}/works) answers reliably. The difference is worth
stating because it changes the method rather than the goal: instead of asking for each record by
identifier, this asks the journal endpoint for a focused query and picks the matching record out of
the response, which is the same data through a working route.

The four records still wanted are the ones whose contribution bears on this paper's claims: a fairness
testbed, a study of whether search-engine evaluation metrics measure what they are taken to measure,
a framework for diagnosing bias, and a cross-language fairness evaluation.
"""
import json
import os
import re
import time
import urllib.parse
import urllib.request

MAILTO = 'lujiang12@njust.edu.cn'
ISSN = '0306-4573'
UA = 'reference-research/1.0 (mailto:%s)' % MAILTO
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(P, 'results', 'ipm_citations_proposed.json')

WANTED = [
    ('PAIRE testbed dataset diversity fairness',
     'PAIRE: A testbed for measuring dataset diversity and model fairness'),
    ('user-oriented metrics search engine deterministic sort orders',
     'User-oriented metrics for search engine deterministic sort orders'),
    ('diagnosing bias iceberg large language models three-level',
     'Diagnosing the bias iceberg in large language models'),
    ('performance unfairness large language models cross-language fact-checking',
     'Performance unfairness of large language models in cross-language fact-checking'),
]


def get(url, tries=6):
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': UA})
            with urllib.request.urlopen(req, timeout=80) as r:
                return json.load(r)
        except Exception as e:
            if k == tries - 1:
                return {'_error': str(e)[:100]}
            time.sleep(5 * (k + 1))
    return {'_error': 'exhausted'}


def main():
    have = json.load(open(OUT, encoding='utf-8')) if os.path.exists(OUT) else []
    print('already have %d' % len(have))
    by_doi = {r['doi']: r for r in have}

    for query, expect in WANTED:
        if any(expect.lower()[:34] in r['title'].lower() for r in by_doi.values()):
            print('  already present: %s' % expect[:52])
            continue
        url = ('https://api.crossref.org/journals/%s/works'
               '?query.bibliographic=%s&filter=from-pub-date:2024-01-01,type:journal-article'
               '&rows=20&select=DOI,title,author,issued,volume,issue,page,abstract&mailto=%s'
               % (ISSN, urllib.parse.quote(query), MAILTO))
        d = get(url)
        if '_error' in d:
            print('  query failed: %s (%s)' % (expect[:40], d['_error']))
            continue
        items = (d.get('message') or {}).get('items') or []
        key = expect.lower()[:30]
        hit = None
        for it in items:
            t = (it.get('title') or [''])[0].lower()
            if key in t or t[:26] == key[:26]:
                hit = it
                break
        if not hit:
            print('  no match for: %s  (%d returned)' % (expect[:44], len(items)))
            continue
        auth = hit.get('author') or []
        names = []
        for a in auth:
            f, g = a.get('family', ''), a.get('given', '')
            if f:
                names.append(('%s, %s' % (f, g)).strip().rstrip(','))
        yr = ((hit.get('issued') or {}).get('date-parts') or [[None]])[0][0]
        rec = {
            'doi': hit['DOI'],
            'title': (hit.get('title') or [expect])[0],
            'year': yr, 'authors': names, 'n_authors': len(names),
            'journal': 'Information Processing & Management',
            'volume': hit.get('volume'), 'issue': hit.get('issue'), 'page': hit.get('page'),
            'abstract': re.sub(r'<[^>]+>', ' ', hit.get('abstract') or '')[:520],
        }
        by_doi[rec['doi']] = rec
        print('  OK  %s  %2d authors  vol %s(%s) %s  %s'
              % (yr, len(names), rec['volume'], rec['issue'], rec['page'], rec['title'][:44]))
        time.sleep(2)

    out = sorted(by_doi.values(), key=lambda r: (r.get('year') or 0))
    json.dump(out, open(OUT, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    print()
    print('total proposed: %d' % len(out))
    print()
    for r in out:
        print('--- %s (%s)' % (r['title'][:78], r['year']))
        print('    %s, %s(%s), %s.  doi:%s'
              % (', '.join(r['authors'][:2]) or 'n/a', r['volume'], r['issue'],
                 r['page'], r['doi']))
        if r.get('abstract'):
            print('    %s' % re.sub(r'\s+', ' ', r['abstract'])[:180])
        print()
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
