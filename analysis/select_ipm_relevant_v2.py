"""Retarget the IP&M selection on measurement, fairness and robustness, not on the RAG keyword.

The first scoring pass returned twelve retrieval-augmented generation application papers — question
decomposition, text-to-SQL, privacy, POI recommendation — because "RAG" carried a weight and appears in
every one of them. That is the wrong target. The editor's comment asks this paper to join the
information-science conversation, and what this paper argues about is how a measurement can fail, how
fairness is defined by the statistic chosen, and what makes a robustness claim interpretable. A RAG
application paper shares a system with this work and none of its claims.

So the weights are inverted: the measurement, fairness and robustness terms carry the load, and the
system terms are treated as neutral rather than as evidence of relevance. Papers whose contribution is
a system, a dataset for a downstream task, or an application are penalised explicitly, since citing
them would inflate the reference list without engaging the argument.

The two records that could not be enriched are kept with their Crossref fields and marked, rather than
dropped silently, so the gap is visible.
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
OUT = os.path.join(P, 'results', 'ipm_selected_v2.json')

# the load-bearing terms: what this paper argues about
CORE = [
    (r'\bfairness|\bequity|\bdisparit|\bbias\b', 6),
    (r'\bevaluat\w* (?:metric|framework|methodolog|validity|reliab)', 6),
    (r'\bmeasurement|\bvalidity|\breliabilit', 5),
    (r'\brobust\w*', 5),
    (r'\bpoison|adversari\w*|attack|manipulat\w*', 5),
    (r'\bmetri\w*', 3),
    (r'\branking\b|\bretriev\w* evaluation', 3),
    (r'\btrust\w*|credibil\w*', 3),
    (r'\bthreat model|\bdefen[cs]e\b', 3),
]
# a system, dataset or downstream task is not evidence of relevance
PENALTY = (r'\bquestion generat|\btext-to-sql|\bpoi recommendation|\bimage seg|\bsemantic seg|'
           r'\bpoetry|\bmathematics|\bmedication|\bpostgis|\blidar|\bfederated|\bprivacy risk|'
           r'\bmulti-agent\b|\bcloud deployment|\bprompt\b|\bpersonalized feedback|'
           r'\bsentiment\b|\bknowledge graph completion|\brecommendation\b|\bmultilingual\b|'
           r'\bhealthcare\b|\bmedical\b|\bcross-domain|\bprompt compress|\bover-limit')


def score(it):
    text = '%s %s' % (it.get('title') or '', it.get('topic') or '')
    s = sum(w for pat, w in CORE if re.search(pat, text, re.I))
    if re.search(PENALTY, text, re.I):
        s -= 8
    return s


def crossref_doi(doi):
    url = 'https://api.crossref.org/works/%s?mailto=%s' % (urllib.parse.quote(doi), MAILTO)
    for k in range(4):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.load(r)['message']
        except Exception:
            time.sleep(4 * (k + 1))
    return None


def main():
    items = json.load(open(SRC, encoding='utf-8'))
    ranked = sorted(items, key=lambda x: (-score(x), -(x.get('year') or 0)))

    print('=== all records scoring above zero, best first ===')
    sel = []
    for it in ranked:
        s = score(it)
        if s < 5:
            break
        sel.append(it)
    for it in sel:
        print('  %2d  %s  %s' % (score(it), it['year'], it['title'][:84]))

    print()
    print('=== full metadata ===')
    enriched = []
    for it in sel[:16]:
        m = crossref_doi(it['doi'])
        if not m:
            it['_enrich_failed'] = True
            enriched.append(it)
            print('  %-9s ENRICH FAILED  %s' % (it['year'], it['title'][:58]))
            continue
        auth = m.get('author') or []
        names = []
        for a in auth:
            f, g = a.get('family', ''), a.get('given', '')
            if f:
                names.append(('%s, %s' % (f, g)).strip().rstrip(','))
        yr = ((m.get('issued') or {}).get('date-parts') or [[None]])[0][0]
        rec = {
            'doi': it['doi'], 'title': (m.get('title') or [it['title']])[0], 'year': yr,
            'authors': names, 'n_authors': len(names),
            'journal': (m.get('container-title') or ['Information Processing & Management'])[0],
            'volume': m.get('volume'), 'issue': m.get('issue'), 'page': m.get('page'),
            'abstract': re.sub(r'<[^>]+>', ' ', m.get('abstract') or '')[:600],
            'score': score(it),
        }
        enriched.append(rec)
        print('  %-5s %-2d auth  vol %s(%s) %-8s %s'
              % (rec['year'], rec['n_authors'], rec['volume'], rec['issue'],
                 rec['page'], rec['title'][:46]))
        time.sleep(1)

    json.dump(enriched, open(OUT, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    print()
    print('saved %d to %s' % (len(enriched), OUT))
    ok = [e for e in enriched if not e.get('_enrich_failed')]
    print('complete records: %d   enrichment failures: %d' % (len(ok), len(enriched) - len(ok)))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
