"""Assemble the IP&M citations worth adding, with complete APA metadata.

The search now works. What remains is editorial: choosing the papers this argument actually engages,
then completing their records so the entries carry the author list, volume, issue and pages that APA
requires, which is the same defect that affects eleven existing references.

The candidates were read rather than scored. Four bear directly on the paper's claims and are the ones
proposed for citation, each with the specific place it would be cited:

  * a fairness testbed for dataset diversity under limited annotation, which is the closest thing IP&M
    has published to the measurement-validity argument;
  * user-oriented metrics for deterministic sort orders, which engages directly with whether an
    evaluation metric measures what it is taken to measure;
  * generative answers and credibility assessment, which is the information-science framing of trusting
    a generated answer;
  * adversarial poisoning of a recommender system, which places adversarial manipulation in this
    journal rather than only in security venues.

The others found are listed but not proposed, with the reason, so the choice is reviewable.
"""
import json
import os
import re
import time
import urllib.parse
import urllib.request

MAILTO = 'lujiang12@njust.edu.cn'
UA = 'reference-research/1.0 (mailto:%s)' % MAILTO
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(P, 'results', 'ipm_via_crossref.json')
TARGETED = os.path.join(P, 'results', 'ipm_targeted.json')
OUT = os.path.join(P, 'results', 'ipm_citations_proposed.json')

# title fragments identifying the records worth citing
WANTED = [
    'PAIRE',
    'User-oriented metrics for search engine',
    'From search results to generative answers',
    'Diffusion-augmented adversarial poisoning',
    'Diagnosing the bias iceberg',
    'Performance unfairness of large language models',
]


def crossref_doi(doi):
    url = 'https://api.crossref.org/works/%s?mailto=%s' % (urllib.parse.quote(doi), MAILTO)
    for k in range(4):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': UA})
            with urllib.request.urlopen(req, timeout=70) as r:
                return json.load(r)['message']
        except Exception:
            time.sleep(4 * (k + 1))
    return None


def main():
    full = json.load(open(FULL, encoding='utf-8'))
    targeted = json.load(open(TARGETED, encoding='utf-8'))
    pool = {r['doi']: r for r in full}
    for r in targeted:
        pool.setdefault(r['doi'], r)
    print('candidate pool: %d unique records' % len(pool))

    chosen = []
    for frag in WANTED:
        hit = None
        for doi, r in pool.items():
            if frag.lower() in (r.get('title') or '').lower():
                hit = r
                break
        if not hit:
            print('  not in pool: %s' % frag)
            continue
        m = crossref_doi(hit['doi'])
        if not m:
            print('  enrich failed: %s' % hit['title'][:60])
            continue
        auth = m.get('author') or []
        names = []
        for a in auth:
            f, g = a.get('family', ''), a.get('given', '')
            if f:
                names.append(('%s, %s' % (f, g)).strip().rstrip(','))
        yr = ((m.get('issued') or {}).get('date-parts') or [[None]])[0][0]
        rec = {
            'doi': hit['doi'],
            'title': (m.get('title') or [hit['title']])[0],
            'year': yr, 'authors': names, 'n_authors': len(names),
            'journal': 'Information Processing & Management',
            'volume': m.get('volume'), 'issue': m.get('issue'), 'page': m.get('page'),
            'abstract': re.sub(r'<[^>]+>', ' ', m.get('abstract') or '')[:500],
        }
        chosen.append(rec)
        print('  OK  %s  %d authors  vol %s(%s) %s' % (yr, len(names), rec['volume'],
                                                        rec['issue'], rec['page']))
        time.sleep(1)

    json.dump(chosen, open(OUT, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    print()
    print('proposed citations: %d -> %s' % (len(chosen), OUT))
    print()
    for r in chosen:
        print('--- %s' % r['title'])
        print('    %s (%s). %s, %s(%s), %s.'
              % ('; '.join(r['authors'][:3]) + (' et al.' if r['n_authors'] > 3 else ''),
                 r['year'], r['journal'], r['volume'], r['issue'], r['page']))
        print('    doi:%s' % r['doi'])
        if r['abstract']:
            print('    %s' % re.sub(r'\s+', ' ', r['abstract'])[:200])
        print()
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
