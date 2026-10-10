"""Find every place a secret is exposed, before anything is published.

The user authorised rotating both the GitHub token and the API key. Rotating is done in GitHub's and
DeepSeek's own settings, which cannot be driven from here, so what this does is the part that can be done
here and the part that must be done before rotating is useful: locate every copy, decide which are
recoverable and which are not, and check whether any of them could reach the public repository.

A token that has been committed to git history cannot be un-committed by editing the working tree. That
distinction decides whether rotation alone is enough or whether history has to be rewritten, so it is
checked rather than assumed.
"""
import os
import re
import subprocess

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORKSPACE = os.path.dirname(os.path.dirname(P))

PATTERNS = [
    (r'ghp_[A-Za-z0-9]{36,}', 'GitHub personal access token (ghp_)'),
    (r'github_pat_[A-Za-z0-9_]{20,}', 'GitHub fine-grained token'),
    (r'sk-[A-Za-z0-9]{32,}', 'OpenAI-style API key'),
    (r'sk-ant-[A-Za-z0-9\-_]{20,}', 'Anthropic API key'),
    (r'\b[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{20,}\b', 'JWT-shaped string'),
    (r'(?i)api[_-]?key\s*[:=]\s*["\']?[A-Za-z0-9\-_]{20,}', 'labelled API key'),
    (r'(?i)(password|passwd|secret)\s*[:=]\s*["\']?[^\s"\']{12,}', 'labelled password or secret'),
]

SKIP_DIRS = {'.git', 'node_modules', '__pycache__', '.mypy_cache', '.pytest_cache'}


def scan_file(path, limit=3):
    hits = []
    try:
        if os.path.getsize(path) > 80 * 1024 * 1024:
            return hits
        with open(path, 'rb') as fh:
            data = fh.read()
        text = data.decode('utf-8', 'replace')
    except OSError:
        return hits
    for pat, label in PATTERNS:
        for m in re.finditer(pat, text):
            hits.append((label, m.group(0)[:18] + '...', text[:m.start()].count('\n') + 1))
            if len(hits) >= limit:
                return hits
    return hits


def main():
    print('=== files on disk outside the repository ===')
    print('scanning %s' % WORKSPACE)
    found = []
    for dirpath, dirnames, filenames in os.walk(WORKSPACE):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for f in filenames:
            p = os.path.join(dirpath, f)
            hits = scan_file(p)
            if hits:
                rel = p.replace(WORKSPACE + os.sep, '')
                found.append((rel, hits))
    for rel, hits in found:
        print('  %s' % rel)
        for label, sample, ln in hits:
            print('      line %-6d %-38s %s' % (ln, label, sample))

    print()
    print('=== could any of it reach the public repository? ===')
    repo = P
    for rel, _ in found:
        full = os.path.join(WORKSPACE, rel)
        r = subprocess.run(['git', '-C', repo, 'check-ignore', '-q', full],
                           capture_output=True)
        ignored = (r.returncode == 0)
        inside = os.path.abspath(full).startswith(os.path.abspath(repo) + os.sep)
        print('  %-46s inside_repo=%-5s gitignored=%s' % (rel, inside, ignored))

    print()
    print('=== is any secret in the repository history? ===')
    r = subprocess.run(['git', '-C', repo, 'log', '--all', '-p', '--diff-filter=A',
                        '-S', 'ghp_', '--oneline'], capture_output=True, text=True,
                       encoding='utf-8', errors='replace')
    out = (r.stdout or '').strip()
    print('  commits introducing a ghp_ token: %s' % (out.split('\n')[0] if out else 'none'))
    r2 = subprocess.run(['git', '-C', repo, 'grep', '-I', '-n', '-E',
                         r'ghp_|sk-[A-Za-z0-9]{32}', 'HEAD'], capture_output=True, text=True,
                        encoding='utf-8', errors='replace')
    hits = (r2.stdout or '').strip()
    print('  secrets present in the tracked tree at HEAD: %s' % (hits[:400] if hits else 'none'))

    print()
    print('=== what rotation requires ===')
    print('  1. GitHub  settings -> Developer settings -> Personal access tokens: revoke the exposed')
    print('     token and issue a new one. Then update the remote URL if it embeds the token:')
    r3 = subprocess.run(['git', '-C', repo, 'remote', '-v'], capture_output=True, text=True,
                        encoding='utf-8', errors='replace')
    for line in (r3.stdout or '').split('\n'):
        if line.strip():
            safe = re.sub(r'ghp_[A-Za-z0-9]+', 'ghp_***REDACTED***', line)
            print('       %s' % safe.strip())
    print('  2. DeepSeek console -> API keys: revoke and issue a new one, then update')
    print('     ~/.dsh/.credentials.yaml')
    print('  3. Neither rotation is verifiable from here; both are done in a web console.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
