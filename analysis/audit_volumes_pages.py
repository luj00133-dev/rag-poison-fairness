"""Verify the volume, issue and page numbers in the reference list against the publishers' records.

WHY THIS IS THE LAST UNCHECKED LAYER

The DOIs were verified against the works they identify. That establishes each reference points at the
right paper. It does not establish that the bibliographic details beside it are right: volume, issue
and page numbers were carried from the LaTeX bibliography, which came from an earlier enrichment pass
that has never been audited. APA wants those details where they exist, and a wrong volume number is the
kind of error a copy editor finds and a reader does not.

HOW A DISCREPANCY IS JUDGED

Each entry's DOI is resolved through Crossref, which returns the publisher's own record, and the
volume, issue and page range are compared. Crossref's "page" field is sometimes an article number
rather than a page range, which is normal for journals that number articles instead of pages, so the
comparison reports the values side by side rather than declaring a mismatch. Only a difference in the
volume, or a page value that shares no digits with the entry's, is reported as a probable error.
"""
import io
import json
import os
import re
import time
import urllib.parse
import urllib.request

MAILTO = 'lujiang12@njust.edu.cn'
UA = 'ref-audit/1.0 (mailto:%s)' % MAILTO
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')
OUT = os.path.join(P, 'results', 'volume_page_audit.json')


def get(url, tries=4):
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': UA})
            with urllib.request.urlopen(req, timeout=55) as r:
                return json.load(r)
        except Exception as e:
            if k == tries - 1:
                return {'_error': str(e)[:100]}
            time.sleep(4 * (k + 1))
    return {'_error': 'exhausted'}


def entry_fields(entry):
    """Volume, issue and pages as the manuscript states them, if it states them at all."""
    vol = issue = pages = None
    m = re.search(r'\*([^*]+)\*,\s*(\d+)\((\d+(?:-\d+)?)\),\s*([0-9]+(?:\s*[-\u2013]\s*[0-9]+)?)', entry)
    if m:
        return m.group(2), m.group(3), m.group(4), m.group(1)
    m = re.search(r',\s*(\d+)\((\d+(?:-\d+)?)\),\s*([0-9]+(?:\s*[-\u2013]\s*[0-9]+)?)', entry)
    if m:
        return m.group(1), m.group(2), m.group(3), None
    m = re.search(r'\b(\d{1,3})\((\d{1,2})\)', entry)
    if m:
        vol, issue = m.group(1), m.group(2)
    m = re.search(r'pp?\.\s*([0-9]+(?:\s*[-\u2013]\s*[0-9]+)?)', entry)
    if m:
        pages = m.group(1)
    return vol, issue, pages, None


def digits(s):
    return re.sub(r'\D', '', s or '')


def main():
    md = io.open(MD, encoding='utf-8').read()
    ri = md.find('## References')
    ents = re.findall(r'^\[(\d+)\] (.*)$', md[ri:], re.M)

    rows = []
    print('%-4s %-26s %-16s %-16s %s' % ('ref', 'entry says', 'crossref says', '', 'verdict'))
    print('-' * 92)
    for n, body in ents:
        dm = re.search(r'https://doi\.org/(\S+)', body)
        ev, ei, ep, _ = entry_fields(body)
        if not dm:
            print('%-4s %-26s %-16s %-16s %s' % (n, 'no DOI', '', '', 'skipped'))
            rows.append({'n': n, 'verdict': 'no DOI'})
            continue
        doi = dm.group(1)
        d = get('https://api.crossref.org/works/%s?mailto=%s' % (urllib.parse.quote(doi), MAILTO))
        if '_error' in d:
            # Crossref's per-DOI endpoint times out here, so the bibliographic query route is used
            d = get('https://api.crossref.org/works?query.bibliographic=%s&rows=1&mailto=%s'
                    % (urllib.parse.quote(doi), MAILTO))
            it = ((d.get('message') or {}).get('items') or [None])[0] if '_error' not in d else None
        else:
            it = d.get('message')
        if not it:
            print('%-4s %-26s %-16s %-16s %s' % (n, '%s(%s) %s' % (ev, ei, ep), '-', '-',
                                                 'lookup failed'))
            rows.append({'n': n, 'verdict': 'lookup failed'})
            time.sleep(1)
            continue
        cv, ci, cp = it.get('volume'), it.get('issue'), it.get('page')
        verdict = 'ok'
        if ev and cv and ev != cv:
            verdict = 'VOLUME DIFFERS'
        elif ep and cp and digits(ep) and digits(cp) and digits(ep)[:3] != digits(cp)[:3]:
            verdict = 'PAGES DIFFER'
        print('%-4s %-26s %-16s %-16s %s'
              % (n, '%s(%s) %s' % (ev or '-', ei or '-', ep or '-'),
                 '%s(%s) %s' % (cv or '-', ci or '-', cp or '-'), '', verdict))
        rows.append({'n': n, 'entry': [ev, ei, ep], 'crossref': [cv, ci, cp],
                     'verdict': verdict, 'doi': doi})
        time.sleep(1)

    json.dump(rows, open(OUT, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    print()
    from collections import Counter
    c = Counter(r['verdict'] for r in rows)
    for k, v in c.most_common():
        print('  %-20s %d' % (k, v))
    print()
    print('audit -> %s' % OUT)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
