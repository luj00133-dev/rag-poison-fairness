"""Fix the rule 2 test properly: judge each flagged word by the sentence it sits in.

WHAT WENT WRONG TWICE

The test looks for words that signal defensiveness. It first flagged "misunderstanding", which appears in the
sentence accepting the copy-editing diagnosis, where the meaning is the opposite of defensive.

The repair tried to shield such sentences by matching from a sentence start to the next period, which cannot work:
the acceptance marker is in one sentence and the flagged word in the next, so the shield ended before reaching it.
The shield matched "We accept the diagnosis." and stopped, leaving the following sentence unshielded.

WHAT THIS DOES

The text is split into sentences, and a sentence is exempt if it contains an acceptance marker. Only the remaining
sentences are searched for defensiveness. That is the question the rule actually asks: is the author pushing back
anywhere, not does a particular word appear anywhere.

This is the second attempt at this one test and it is worth saying why the first was not obviously wrong: it
produced the expected answer for the wrong reason, by matching a sentence that happened to contain the marker
while the flagged word was in a different one.
"""
import io
import os
import re

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUDIT = os.path.join(P, 'analysis', 'audit_response_against_rules.py')

OLD = """    # A confrontational word is only a marker when it is not inside a sentence accepting a fault. The
    # previous version flagged "misunderstanding" in the sentence that accepts the copy-editing
    # diagnosis, which is the opposite of defensiveness.
    accepting = re.compile(r'[^.]*\\b(accept|apolog|our fault|thank you for (?:pointing|noting))\\b[^.]*',
                           re.I)
    shielded = ' '.join(m.group(0) for m in accepting.finditer(t)).lower()
    bad = [w for w in re.findall(r'(?i)\\b(clearly|obviously|as we already|the reviewer is mistaken|'
                                 r'we disagree|incorrect(?:ly)? (?:state|claim)|'
                                 r'fail(?:ed)? to understand|misunderstand(?:ing)?|with respect)\\b', t)
           if w.lower() not in shielded]"""

NEW = """    # A confrontational word counts only when its own sentence is not one that accepts a fault. Splitting
    # into sentences matters: an earlier version matched a sentence containing the acceptance marker and
    # exempted a word that sat in the following sentence, which gave the right answer for the wrong reason.
    accept_marker = re.compile(r'(?i)\\b(accept|apolog|our fault|thank you for (?:pointing|noting))\\b')
    danger = re.compile(r'(?i)\\b(clearly|obviously|as we already|the reviewer is mistaken|'
                        r'we disagree|incorrect(?:ly)? (?:state|claim)|'
                        r'fail(?:ed)? to understand|misunderstand(?:ing)?|with respect)\\b')
    sentences = re.split(r'(?<=[.!?])\\s+', t)
    bad = []
    for sentence in sentences:
        if accept_marker.search(sentence):
            continue
        bad.extend(danger.findall(sentence))"""


def main():
    s = io.open(AUDIT, encoding='utf-8').read()
    if OLD not in s:
        print('ABORT: the previous repair was not found verbatim')
        return 1
    s = s.replace(OLD, NEW, 1)
    io.open(AUDIT, 'w', encoding='utf-8', newline='\n').write(s)
    print('rule 2 now judges each flagged word by its own sentence')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
