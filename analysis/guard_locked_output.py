"""Add a lock guard to both builders, with the correct output path for each.

WHY THIS MATTERS MORE THAN THE FIGURE IT WAS FOUND BY

After Figure 3 was regenerated, the build printed "RESULT: build correct" while the manuscript on disk
still held the old image, because Word had the file open. Pandoc could not replace it, so the build read
back the PREVIOUS file, found it correct in every respect it checks, and reported success. Every count it
verified was true of the old document.

That is the worst kind of failure available here: a check that passes on stale content. It would equally
have concealed a figure fix, a table fix, or a text correction, and its output was indistinguishable from
a real success. So the guard is the point of this change and the figure is incidental.

Two things are checked, because they catch different situations: whether the output file can be opened
for writing, and whether Word's owner file is lying beside it, which is what remains after a crash.
"""
import io
import os

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUILDER = os.path.join(P, 'paper', 'build_manuscript_docx.py')
ANON = os.path.join(P, 'analysis', 'make_anonymized.py')

HELPER = '''

def assert_writable(path):
    """Stop the build if the output file is open elsewhere, rather than writing nothing.

    A locked file is the one case where every downstream check can pass on content that is not there:
    the writer fails, the file keeps its previous contents, and the verification reads that previous
    content and finds it correct.
    """
    if os.path.exists(path):
        try:
            with open(path, 'r+b'):
                pass
        except OSError:
            raise SystemExit(
                'ABORT: %s is locked, most likely open in Word.\\n'
                '       Close the file and run again. Without this check the build would have\\n'
                '       written nothing and then reported success on the previous version.'
                % os.path.basename(path))
    owner = os.path.join(os.path.dirname(path), '~$' + os.path.basename(path))
    if os.path.exists(owner):
        raise SystemExit(
            'ABORT: %s exists, so Word still holds the file open or crashed with it open.\\n'
            '       Close Word or remove that file, then run again.' % os.path.basename(owner))
'''


def patch(path, label, call, before_anchor):
    s = io.open(path, encoding='utf-8').read()
    if 'assert_writable' in s:
        print('%s: already guarded' % label)
        return True
    if '\ndef main(' not in s or before_anchor not in s:
        print('%s: anchors not found' % label)
        return False
    s = s.replace('\ndef main(', HELPER + '\n\ndef main(', 1)
    s = s.replace(before_anchor, '    ' + call + '\n' + before_anchor, 1)
    io.open(path, 'w', encoding='utf-8', newline='\n').write(s)
    print('%s: guard added' % label)
    return True


def main():
    ok1 = patch(BUILDER, 'build_manuscript_docx.py',
                'assert_writable(OUT)',
                '    if os.path.exists(STAGE):')
    ok2 = patch(ANON, 'make_anonymized.py',
                'assert_writable(os.path.join(OUTDIR, "manuscript_anonymized.docx"))',
                '    ok, md = make_anonymized_markdown()')
    if not (ok1 and ok2):
        return 1
    # prove the guard actually fires: a file opened for writing cannot be replaced
    print()
    print('to confirm the guard works, hold the file open in Word and run the builder; it now')
    print('stops with ABORT rather than printing RESULT: build correct')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
