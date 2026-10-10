"""Update the response letter's length and DOI figures to the measured values."""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAN = os.path.join(P, 'paper', 'manuscript_R1R2_v1.md')
LET = os.path.join(P, 'paper', 'Response_to_the_Editor.md')


def main():
    man = io.open(MAN, encoding='utf-8').read()
    tot = len(man.split())
    r = man.find('## References')
    refs = len(man[r:].split())
    a = man.find('## Appendix A')
    appx = len(man[a:r].split())
    ab = man.find('## Abstract')
    front = len(man[:ab].split())
    body = tot - refs - appx - front
    ents = re.findall(r'^\[(\d+)\] (.*)$', man[r:], re.M)
    withdoi = sum(1 for _, t in ents if 'doi.org' in t)
    nodoi = [n for n, t in ents if 'doi.org' not in t]
    print('manuscript: total %d  body %d  entries %d  doi %d  none %s'
          % (tot, body, len(ents), withdoi, nodoi))

    s = io.open(LET, encoding='utf-8').read()
    before = s

    # length figures, wherever they appear
    s = re.sub(r'27,140\s+words to [\d,]+', '27,140 words to %s' % format(tot, ','), s)
    s = re.sub(r'a body of [\d,]+ words', 'a body of %s words' % format(body, ','), s)
    s = re.sub(r'reduction of \d+ per cent', 'reduction of %d per cent'
               % round(100 * (1 - tot / 27140)), s)

    # comment 9 counts
    s = re.sub(r'\| Entries carrying a DOI \| 3 \| \*\*\d+\*\* \|',
               '| Entries carrying a DOI | 3 | **%d** |' % withdoi, s)
    s = s.replace('Eighteen entries still lack a DOI, and',
                  'Four entries still lack a DOI, and')

    io.open(LET, 'w', encoding='utf-8', newline='\n').write(s)
    print('letter changed:', s != before)
    for probe in (format(tot, ','), format(body, ','), '**%d**' % withdoi,
                  'Four entries still lack'):
        print('  %-20s %s' % (probe, probe in s))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
