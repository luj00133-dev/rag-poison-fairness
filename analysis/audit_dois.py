"""Verify every DOI in the reference list against the work it actually identifies.

WHY THIS IS NECESSARY RATHER THAN PEDANTIC

Twenty of the twenty-seven DOIs were attached by automated matching, and that matching has already been
shown to produce wrong answers: an earlier attempt assigned a book chapter to the Lewis et al. paper at
a title similarity of 1.00, and a network-intrusion paper to the Carlini robustness paper at 0.75.
Those were caught by reading the output, not by the check. So the check cannot be trusted to validate
its own work, and the only way to know whether a DOI points at the right paper is to ask a third party
what the DOI identifies and compare that to the entry.

The eight arXiv DOIs are derived rather than matched -- the suffix is the identifier -- but they are
checked the same way, because a derived identifier is still an assertion about what exists.

HOW A MISMATCH IS JUDGED

For each DOI the title is fetched and compared to the title in the entry by token overlap, with the
first author's surname checked as well. Both must agree. A DOI whose work has a different title and a
different first author is reported as wrong; one that is close but not identical is reported for
reading rather than judged, because preprints and published versions legitimately differ in
punctuation, capitalisation and sometimes wording.
"""
import io
import json
import os
import re
import time
import urllib.parse
import urllib.request

MAILTO = 'lujiang12@njust.edu.cn'
UA = 'doi-audit/1.0 (mailto:%s)' % MAILTO
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')
OUT = os.path.join(P, 'results', 'doi_audit.json')


def get(url, tries=4, timeout=55):
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': UA})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.load(r)
        except Exception as e:
            if k == tries - 1:
                return {'_error': str(e)[:100]}
            time.sleep(3 * (k + 1))
    return {'_error': 'exhausted'}


def clean(s):
    return re.sub(r'[^a-z0-9 ]', ' ', (s or '').lower())


def overlap(a, b):
    ta, tb = set(clean(a).split()), set(clean(b).split())
    if not ta or not tb:
        return 0.0
    return len(ta & tb) / min(len(ta), len(tb))


def entry_meta(entry):
    """Year, first-author surname, and the title as the entry states it."""
    m = re.search(r'\((\d{4})\)', entry)
    yr = m.group(1) if m else ''
    sur = entry.split(',')[0].strip().split()[-1].lower()
    title = ''
    if m:
        rest = entry[m.end():].lstrip('. ')
        title = rest.split('. ')[0]
    return yr, sur, title


def lookup(doi):
    """What the DOI actually identifies, from OpenAlex.

    OpenAlex stores author names inconsistently: some records give "Surname, Given" and others give
    "Given Surname". Taking the last token as the surname therefore failed on the comma form, which is
    what flagged three correct DOIs as questionable. The surname is now read from the form actually
    present: the part before the comma when there is one, and the last token otherwise.
    """
    d = get('https://api.openalex.org/works/doi:%s?mailto=%s' % (doi, MAILTO))
    if '_error' in d:
        return None, d['_error']
    auth = d.get('authorships') or []
    first = ''
    if auth:
        raw = auth[0].get('raw_author_name') or \
            ((auth[0].get('author') or {}).get('display_name') or '')
        if ',' in raw:
            first = raw.split(',')[0].strip().lower()
        elif raw:
            first = raw.split()[-1].lower()
    yr = d.get('publication_year')
    return {'title': d.get('title') or '', 'first_author': first, 'year': yr,
            'type': d.get('type'),
            'venue': ((d.get('primary_location') or {}).get('source') or {}).get('display_name')}, 'ok'


def main():
    md = io.open(MD, encoding='utf-8').read()
    ri = md.find('## References')
    ents = re.findall(r'^\[(\d+)\] (.*)$', md[ri:], re.M)

    rows, verdicts = [], []
    print('%-4s %-9s %-30s %s' % ('ref', 'doi', 'entry title', 'what the DOI identifies'))
    print('-' * 108)
    for n, t in ents:
        m = re.search(r'https://doi\.org/(\S+)', t)
        if not m:
            continue
        doi = m.group(1)
        yr, sur, title = entry_meta(t)
        info, why = lookup(doi)
        if not info:
            print('%-4s %-9s %-30s LOOKUP FAILED: %s' % (n, doi[:9], title[:30], why))
            rows.append({'n': n, 'doi': doi, 'ok': None, 'why': why})
            time.sleep(1)
            continue
        ov = overlap(title, info['title'])
        auth_ok = (info['first_author'] == sur) if info['first_author'] else None
        if ov >= 0.85 and auth_ok is not False:
            verdict = 'OK'
        elif ov >= 0.55 or auth_ok:
            verdict = 'CHECK'
        else:
            verdict = 'WRONG'
        verdicts.append(verdict)
        print('%-4s %-9s %-30s %s [%s, %s] %s'
              % (n, doi[:9], title[:30], (info['title'] or '')[:44],
                 info['first_author'] or '?', info['year'], verdict))
        rows.append({'n': n, 'doi': doi, 'entry_title': title, 'entry_surname': sur,
                     'doi_title': info['title'], 'doi_surname': info['first_author'],
                     'doi_year': info['year'], 'overlap': round(ov, 2),
                     'author_match': auth_ok, 'verdict': verdict, 'venue': info['venue']})
        time.sleep(1)

    json.dump(rows, open(OUT, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    print()
    print('--- summary ---')
    for v in ('OK', 'CHECK', 'WRONG'):
        print('  %-6s %d' % (v, verdicts.count(v)))
    print('  unverifiable %d' % sum(1 for r in rows if r.get('verdict') is None))
    print()
    bad = [r for r in rows if r.get('verdict') in ('CHECK', 'WRONG')]
    if bad:
        print('--- needs attention ---')
        for r in bad:
            print('  [%s] %s' % (r['n'], r['doi']))
            print('      entry: %s' % str(r.get('entry_title', ''))[:76])
            print('      DOI  : %s  (%s, %s)' % (str(r.get('doi_title', ''))[:70],
                                                 r.get('doi_surname'), r.get('doi_year')))
    print()
    print('audit saved -> %s' % OUT)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
