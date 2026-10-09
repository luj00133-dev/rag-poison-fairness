"""Select the IP&M articles that genuinely bear on this paper's argument, and gather full metadata.

193 records is not a citation list, it is a haystack. The editor's comment asks the work to join the
information-science conversation, which means citing papers this argument actually engages, not papers
that merely share keywords. So candidates are scored by whether they touch the specific claims the
paper makes: that an evaluation statistic can fail to register what it is reported against, that
fairness measurement in retrieval is a choice with consequences, that robustness claims need
threat models, and that poisoning or adversarial manipulation of retrieval is a live concern in this
community.

Each selected record is then enriched through Crossref's DOI endpoint so the reference entry can carry
the complete author list, volume, issue and pages that APA wants, which is the same gap that affects
eleven existing references.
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
SRC = os.path.join(P, 'results', 'ipm_via_crossref.json')
OUT = os.path.join(P, 'results', 'ipm_selected.json')

# the specific claims a candidate must engage to be worth citing
WEIGHTS = [
    (r'\bfairness\b|\bequity\b|\bbias\b', 4),
    (r'\bevaluat', 3),
    (r'\brobust', 3),
    (r'\bpoison|adversari|attack|manipulat', 4),
    (r'\bmetri', 3),
    (r'\bmeasur|validity|reliab', 3),
    (r'\bretriev|ranking|\bsearch\b', 2),
    (r'\btrust|credibil', 2),
    (r'\bRAG\b|retrieval-augmented|augmented generation', 2),
    (r'\bLLM|large language model', 1),
    (r'\bfederated|recommend', 1),
]
# topics that look relevant by keyword but are not: these papers merely contain the words
NOISE = r'\bpostgis|financ|medication|question generation|image seg|semantic seg|poetry|' \
        r'mathematics|geospatial|lidar|sentiment analys|multilingual sentiment'


def score(it):
    text = '%s %s' % (it.get('title') or '', it.get('topic') or '')
    s = 0
    for pat, w in WEIGHTS:
        if re.search(pat, text, re.I):
            s += w
    if re.search(NOISE, text, re.I):
        s -= 6
    return s


def crossref_doi(doi):
    url = 'https://api.crossref.org/works/%s?mailto=%s' % (urllib.parse.quote(doi), MAILTO)
    for k in range(3):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.load(r)['message']
        except Exception:
            time.sleep(3 * (k + 1))
    return None


def main():
    items = json.load(open(SRC, encoding='utf-8'))
    ranked = sorted(items, key=lambda x: (-score(x), -(x.get('year') or 0)))
    print('scored %d records; top candidates by relevance:' % len(items))
    print()
    sel = []
    seen_titles = set()
    for it in ranked:
        if score(it) < 8:
            break
        key = re.sub(r'[^a-z]', '', (it.get('title') or '').lower())[:45]
        if key in seen_titles:
            continue
        seen_titles.add(key)
        sel.append(it)
        if len(sel) >= 14:
            break
    for it in sel:
        print('  score %2d  %s  %s' % (score(it), it['year'], it['title'][:82]))

    print()
    print('--- gathering full metadata ---')
    enriched = []
    for it in sel:
        m = crossref_doi(it['doi'])
        if not m:
            print('  could not enrich %s' % it['doi'])
            enriched.append(it)
            continue
        auth = m.get('author') or []
        names = []
        for a in auth:
            g = a.get('given', '')
            f = a.get('family', '')
            if f:
                names.append(('%s, %s' % (f, g)).strip().rstrip(','))
        yr = ((m.get('issued') or {}).get('date-parts') or [[None]])[0][0]
        rec = {
            'doi': it['doi'],
            'title': (m.get('title') or [it['title']])[0],
            'year': yr,
            'authors': names,
            'n_authors': len(names),
            'journal': (m.get('container-title') or ['Information Processing & Management'])[0],
            'volume': m.get('volume'), 'issue': m.get('issue'), 'page': m.get('page'),
            'abstract': re.sub(r'<[^>]+>', ' ', m.get('abstract') or '')[:700],
            'score': score(it),
        }
        enriched.append(rec)
        print('  %-9s %2d authors  vol %s(%s) %s  %s'
              % (rec['year'], rec['n_authors'], rec['volume'], rec['issue'],
                 rec['page'], rec['title'][:44]))
        time.sleep(1)

    json.dump(enriched, open(OUT, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    print()
    print('saved %d enriched records to %s' % (len(enriched), OUT))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
