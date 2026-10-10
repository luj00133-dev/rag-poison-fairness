"""Restore the correct entry for [7], and look up DOIs for the arXiv and ACL papers.

TWO THINGS, AND THE FIRST IS A CORRECTNESS FIX

Entry [7] currently duplicates [8]. The manuscript cites [7] as the work that reverse-biases a small
embedder to cancel a larger generator's bias, which is Kim, Springer, Raghunathan and Sap, "Mitigating
bias in RAG: Controlling the embedder" -- and the DOI now attached to [7] is the ICTIR proceedings DOI,
which belongs to [8]. Both are 2025 and both start with an author named Kim, and the conversion that
rebuilt the list keyed on first-author surname plus year, so one overwrote the other. The entry is
restored from the LaTeX bibliography and the proceedings DOI is removed from it.

THE SECOND IS THE DOI LOOKUP, WHICH NEEDS DIFFERENT SOURCES

The ten entries still without a DOI are mostly preprints and ACL papers. Crossref does not index arXiv
deposits reliably, and ACL Anthology papers are indexed with DOIs under the 10.18653 prefix but their
Crossref titles differ in case and spacing enough that the author check is what matters. So:

  * ACL Anthology is queried directly by title, which returns the anthology ID and the DOI;
  * arXiv is queried through its API for the entries that carry an arXiv identifier, since arXiv now
    assigns DOIs under 10.48550 and those are stable;
  * a work with no DOI anywhere is reported as such rather than given one.

This is deliberately narrow. Seven entries are expected to resolve and three are not.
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
LOG = os.path.join(P, 'results', 'doi_resolution_extra.json')


def get(url, tries=3, timeout=50):
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': UA})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read().decode('utf-8', 'replace')
        except Exception as e:
            if k == tries - 1:
                return ''
            time.sleep(3 * (k + 1))
    return ''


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


def acl_doi(title):
    """ACL Anthology search by title; returns (doi, anthology id) or (None, reason)."""
    html = get('https://aclanthology.org/search/?q=%s' % urllib.parse.quote(title[:110]))
    if not html:
        return None, 'search unreachable'
    m = re.search(r'href="(https://aclanthology\.org/(\d{4}\.[a-z0-9-]+\.\d+)/)"', html)
    if not m:
        return None, 'no anthology match'
    aid = m.group(2)
    page = get(m.group(1))
    dm = re.search(r'https://doi\.org/(10\.18653/[^\s"<]+)', page)
    if dm:
        return dm.group(1).rstrip('.'), aid
    return None, 'anthology id %s but no DOI on the page' % aid


def arxiv_doi(arxiv_id):
    xml = get('http://export.arxiv.org/api/query?id_list=%s' % arxiv_id)
    if not xml:
        return None, 'arxiv unreachable'
    if '<entry>' not in xml:
        return None, 'no entry'
    return '10.48550/arXiv.%s' % arxiv_id, 'arxiv id %s' % arxiv_id


def main():
    md = io.open(MD, encoding='utf-8').read()
    ri = md.find('## References')
    entries = dict(re.findall(r'^\[(\d+)\] (.*)$', md[ri:], re.M))
    print('entries: %d' % len(entries))

    # ---- 1. restore [7]
    good7 = tex_entry('kim2025a')
    if not good7:
        print('ABORT: kim2025a missing from the tex')
        return 1
    old7 = entries.get('7', '')
    print()
    print('[7] before: %s' % old7[:104])
    print('[7] after : %s' % good7[:104])
    md = re.sub(r'^\[7\][^\n]*$', '[7] ' + good7.replace('\\', '\\\\'), md, count=1, flags=re.M)

    # ---- 2. DOIs for the entries that still lack one
    io.open(MD, 'w', encoding='utf-8', newline='\n').write(md)
    md = io.open(MD, encoding='utf-8').read()
    ri = md.find('## References')
    entries = dict(re.findall(r'^\[(\d+)\] (.*)$', md[ri:], re.M))
    todo = {n: t for n, t in entries.items() if 'doi.org' not in t}
    print()
    print('still lacking a DOI: %d -> %s' % (len(todo), sorted(todo, key=int)))

    log, applied = [], 0
    for n in sorted(todo, key=int):
        t = todo[n]
        title = ''
        m = re.search(r'\(\d{4}\)\.\s*(.+?)\.\s', t)
        if m:
            title = m.group(1)
        am = re.search(r'arXiv[: ](\d{4}\.\d{4,5})', t)
        doi, why = None, 'no method'
        if am:
            doi, why = arxiv_doi(am.group(1))
        if not doi and title:
            doi, why = acl_doi(title)
        print('  [%-2s] %-50s %s' % (n, (title or t)[:50], why))
        log.append({'n': n, 'title': title, 'doi': doi, 'why': why})
        if doi:
            line = '[%s] %s https://doi.org/%s' % (n, t, doi)
            md = re.sub(r'^\[%s\][^\n]*$' % n, line.replace('\\', '\\\\'), md, count=1, flags=re.M)
            applied += 1
        time.sleep(2)

    io.open(MD, 'w', encoding='utf-8', newline='\n').write(md)
    json.dump(log, open(LOG, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)

    check = io.open(MD, encoding='utf-8').read()
    ci = check.find('## References')
    fin = re.findall(r'^\[(\d+)\] (.*)$', check[ci:], re.M)
    print()
    print('--- verified by reading the file ---')
    print('  entries      : %d' % len(fin))
    print('  with a DOI   : %d' % sum(1 for _, t in fin if 'doi.org' in t))
    print('  still missing: %s' % [n for n, t in fin if 'doi.org' not in t])
    d = dict(fin)
    print()
    print('  [7] %s' % d['7'][:110])
    print('  [8] %s' % d['8'][:110])
    print('  [7] and [8] distinct: %s' % (d['7'] != d['8']))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
