"""Redact the exposed GitHub tokens from the working files, and note what cannot be undone here.

WHAT WAS FOUND

Five files under G:\\keyan carry GitHub personal access tokens in plaintext, and they are not all copies
of one token. Three distinct values appear:

    _session_dump.jsonl                     one token
    _turns_A_target.txt                     three tokens
    _user_turns.txt                         three tokens
    .dsh-takeover/cce11aab.filtered.jsonl   one token
    .dsh-takeover/cce11aab.jsonl            one token

None of them is inside the git repository, and the repository's tree and history are both clean, so
editing these files is sufficient: nothing has to be rewritten in git.

WHAT EDITING CANNOT DO

Redacting a file does not invalidate a token. Any copy already read, synced, backed up or scraped remains
valid until the token is revoked in GitHub's own settings, which cannot be done from here. Redaction
reduces the number of live copies; revocation is what closes the exposure. The two are not substitutes.

The redaction keeps the surrounding text so the files stay readable, and replaces only the secret itself.
"""
import io
import os
import re

WORKSPACE = r'G:\keyan'

TARGETS = [
    '_session_dump.jsonl',
    '_turns_A_target.txt',
    '_user_turns.txt',
    os.path.join('.dsh-takeover', 'cce11aab.filtered.jsonl'),
    os.path.join('.dsh-takeover', 'cce11aab.jsonl'),
]

PATTERNS = [
    (r'ghp_[A-Za-z0-9]{36,}', 'ghp_***REDACTED-SEE-GITHUB-SETTINGS***'),
    (r'github_pat_[A-Za-z0-9_]{20,}', 'github_pat_***REDACTED***'),
]

# a defensive ignore list, so a dump like this cannot be committed by accident
GITIGNORE_ADD = [
    '# session transcripts, which can contain credentials pasted into a conversation',
    '_session_dump.jsonl',
    '_turns_*.txt',
    '_user_turns.txt',
    '.dsh-takeover/',
]


def main():
    print('=== redacting ===')
    total = 0
    for rel in TARGETS:
        p = os.path.join(WORKSPACE, rel)
        if not os.path.exists(p):
            print('  %-46s absent' % rel)
            continue
        text = io.open(p, encoding='utf-8', errors='replace').read()
        n = 0
        for pat, repl in PATTERNS:
            text, k = re.subn(pat, repl, text)
            n += k
        if n:
            io.open(p, 'w', encoding='utf-8', errors='replace', newline='').write(text)
            print('  %-46s %d token(s) redacted' % (rel, n))
            total += n
        else:
            print('  %-46s no token found' % rel)
    print('  total redacted: %d' % total)

    print()
    print('=== adding a defensive ignore list ===')
    gi = os.path.join(WORKSPACE, '.gitignore')
    existing = io.open(gi, encoding='utf-8').read() if os.path.exists(gi) else ''
    added = []
    for line in GITIGNORE_ADD:
        if line not in existing:
            added.append(line)
    if added:
        sep = '' if (not existing or existing.endswith('\n')) else '\n'
        io.open(gi, 'w', encoding='utf-8', newline='\n').write(
            existing + sep + '\n'.join(added) + '\n')
        print('  added to %s: %s' % (gi, added))
    else:
        print('  already present')

    print()
    print('=== verifying nothing remains ===')
    left = 0
    for rel in TARGETS:
        p = os.path.join(WORKSPACE, rel)
        if not os.path.exists(p):
            continue
        text = io.open(p, encoding='utf-8', errors='replace').read()
        for pat, _ in PATTERNS:
            k = len(re.findall(pat, text))
            if k:
                print('  %-46s still has %d' % (rel, k))
                left += k
    print('  tokens remaining in those files: %d' % left)

    print()
    print('=== what still has to be done in a browser ===')
    print('  1. GitHub  Settings -> Developer settings -> Personal access tokens')
    print('     Revoke every token that has ever appeared in these files, then issue a new one.')
    print('  2. DeepSeek console -> API keys: revoke and reissue, then update')
    print('     ~/.dsh/.credentials.yaml')
    print('  Redaction reduced the number of live copies. It did not make any token invalid;')
    print('  only revocation does that, and it cannot be done from here.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
