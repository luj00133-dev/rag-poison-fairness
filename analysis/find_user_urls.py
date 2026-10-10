"""Find every URL that appeared in a user message, not in the assistant's own output.

The editor's letter is not in the project files and its characteristic phrases are absent from the
session record, so if the letter is anywhere it is in a user turn. Session records distinguish the
author of a turn, so this filters on that and lists the URLs, which is the only way to answer the
question from evidence rather than from recollection.
"""
import io
import json
import os
import re
from collections import Counter

DUMP = r'G:\keyan\_session_dump.jsonl'


def main():
    if not os.path.exists(DUMP):
        print('no session dump at %s' % DUMP)
        return 1

    user_urls = Counter()
    user_texts = []
    turns = 0

    with io.open(DUMP, encoding='utf-8', errors='replace') as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
            except Exception:
                continue
            t = rec.get('type', '')
            data = rec.get('data') or {}
            # user turns
            is_user = ('user' in t.lower()) or (data.get('role') == 'user')
            if not is_user:
                # some records carry the message inside a chunk
                chunk = data.get('chunk') or {}
                if isinstance(chunk, dict) and chunk.get('type') == 'block-end':
                    blk = chunk.get('block') or {}
                    if blk.get('type') == 'text' and data.get('role') == 'user':
                        is_user = True
            if not is_user:
                continue
            turns += 1
            blob = json.dumps(data, ensure_ascii=False)
            for m in re.finditer(r'https?://[^\s"\'\)<>\\]+', blob):
                user_urls[m.group(0)] += 1
            # keep a little text to search for the comment phrases
            for m in re.finditer(r'"(?:text|content)"\s*:\s*"((?:[^"\\]|\\.){0,8000})"', blob):
                user_texts.append(m.group(1))

    print('user turns examined: %d' % turns)
    print('distinct URLs appearing in user messages: %d' % len(user_urls))
    print()
    for u, n in user_urls.most_common(40):
        print('  %-96s x%d' % (u[:96], n))

    print()
    print('=== do the comment phrases appear in any user text? ===')
    joined = ' '.join(user_texts).lower()
    for p in ('way too long', '15 to 30 words', 'highlights', 'native english', 'author guidelines',
              'copy edit', 'separate section', 'dataset', 'implications', 'apa'):
        print('  %-22s %s' % (p, 'present' if p in joined else '-'))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
