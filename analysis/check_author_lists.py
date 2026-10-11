"""Look for duplicated and malformed author names in the reference list.

WHAT PROMPTED THIS

Checking reference [23] against its source showed the manuscript lists "Papernot, N." twice in the same author
list. That is not a claim-accuracy fault, it is an entry defect, and the existing checks do not look for it: they
verify that a DOI resolves, that the volume and pages match the publisher, and that the entry is in APA form. An
author repeated within one entry passes all three.

A repeated surname is mechanically detectable, so it is worth detecting here rather than being found one at a time
while reading sources.

WHAT IS CHECKED

Within each entry: whether the same surname appears twice. Some repeats are legitimate and common in this
literature, family members publishing together, and they are reported separately from the ones that look like
transcription errors. The distinction drawn here is crude but useful: a repeat is flagged as suspicious when the
two occurrences have the same initials as well, which is what a copy-paste produces and what two relatives
usually do not.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')


def main():
    md = io.open(MD, encoding='utf-8').read()
    refs = md[md.find('## References'):]

    entries = re.findall(r'^\[(\d+)\]\s*(.+?)(?=\n\[|\Z)', refs, re.S | re.M)
    print('=== author lists with a repeated surname ===')
    print()
    same_initials, different_initials = [], []
    for n, body in entries:
        body = ' '.join(body.split())
        # the author segment is everything before the first "(year)"
        m = re.match(r'^(.*?)\(\d{4}', body)
        if not m:
            continue
        authors = m.group(1)
        names = re.findall(r'([A-Z][A-Za-z\u00c0-\u024f\'-]+),\s*([A-Z]\.(?:\s*[A-Z]\.)*)', authors)
        seen = {}
        for surname, initials in names:
            key = surname.lower()
            seen.setdefault(key, []).append(initials.replace(' ', ''))
        for surname, inits in seen.items():
            if len(inits) > 1:
                if len(set(inits)) == 1:
                    same_initials.append((n, surname, inits, body))
                else:
                    different_initials.append((n, surname, inits))

    for n, surname, inits, body in same_initials:
        print('  [%s] "%s" appears %d times, all with initials %s  <-- looks like a duplicate'
              % (n, surname, len(inits), inits[0]))
        print('        %s' % body[:150])

    print()
    print('=== repeated surname with different initials (may be relatives) ===')
    if different_initials:
        for n, surname, inits in different_initials:
            print('  [%s] %s: %s' % (n, surname, inits))
    else:
        print('  none')

    print()
    print('=== entries whose author segment does not parse as APA ===')
    for n, body in entries:
        body = ' '.join(body.split())
        head = body.split('(')[0]
        if not re.search(r'[A-Z][a-z]+,\s*[A-Z]\.', head):
            print('  [%s] %s' % (n, head[:110]))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
