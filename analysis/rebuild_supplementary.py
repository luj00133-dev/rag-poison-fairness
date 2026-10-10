"""Rebuild the supplementary package, which was missing every section the manuscript cites.

WHAT WAS WRONG

The manuscript cites Supplementary S15 to S20 twenty-eight times. The package that would be uploaded
contains S1 to S14 only: the raw per-query and per-query summary files behind the results, plus a
README. Every S15 to S20 file was written during the revision and never added, so six cited
supplementary sections were absent from the submission. A reviewer following any of those twenty-eight
pointers would find nothing.

This is the same class of defect as the orphaned S18 found by reading: a pointer that is well formed and
leads nowhere. The difference is that this one is in the package rather than the prose, so no check over
the manuscript could see it.

WHAT THE REBUILT PACKAGE CONTAINS

Two kinds of material, and the index distinguishes them because a reviewer needs to know which is which:

  * the six written sections, S15 to S20, which carry moved results, the propositions and their proofs,
    the secondary tables, the limitations in full, and the statement of which claims remain open;
  * the raw result files S1 to S14, which regenerate every number in Section 6.

The index is regenerated rather than copied, because the old README describes a package that no longer
matches this one: it was written before the sections existed.
"""
import io
import os
import shutil
import zipfile

P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SUPP = os.path.join(P, 'supplementary')
ZIP = os.path.join(P, 'paper', 'supplementary_data.zip')
STAGE = os.path.join(P, 'supplementary', '_package')

SECTIONS = [
    ('S15_encoder_scale.md', 'Encoder-scale check: susceptibility at base and large checkpoints'),
    ('S16_generation_propagation.md', 'Generation-stage replication: the retrieval skew reaches the '
                                      'generated text'),
    ('S17_backend_dependence.md', 'Back-end dependence: on which retrievers the composition statistic '
                                  'stays flat'),
    ('S18_secondary_tables.md', 'Secondary tables moved out of the main body'),
    ('S19_limitations_in_full.md', 'Limitations in full'),
    ('S20_propositions.md', 'The four propositions and their proofs'),
]

DATA_PREFIX = ('S1_', 'S2_', 'S3_', 'S4_', 'S5_', 'S6_', 'S7_', 'S8_', 'S9_', 'S10_', 'S11_',
               'S12_', 'S13_', 'S14_')


def main():
    if os.path.exists(STAGE):
        shutil.rmtree(STAGE)
    os.makedirs(STAGE)

    # the written sections
    missing = []
    for name, desc in SECTIONS:
        src = os.path.join(SUPP, name)
        if not os.path.exists(src):
            missing.append(name)
            continue
        shutil.copy2(src, os.path.join(STAGE, name))
    print('sections copied: %d of %d' % (len(SECTIONS) - len(missing), len(SECTIONS)))
    for m in missing:
        print('  MISSING: %s' % m)

    # the raw result data from the existing package
    n_data = 0
    with zipfile.ZipFile(ZIP) as z:
        for e in z.namelist():
            if e == 'README_SUPPLEMENTARY.txt':
                continue
            if any(e.startswith(p) for p in DATA_PREFIX):
                z.extract(e, STAGE)
                n_data += 1
    print('result data files copied: %d' % n_data)

    # a fresh index, because the old README describes a package without these sections
    lines = [
        'Supplementary material',
        '======================',
        '',
        'The manuscript cites this material as Supplementary S1 to S20. It contains two kinds of',
        'item, and they are listed separately so it is clear which is a written section and which is',
        'a result file.',
        '',
        'Part 1. Written sections, cited from the main text',
        '-------------------------------------------------',
        '',
    ]
    for name, desc in SECTIONS:
        path = os.path.join(STAGE, name)
        words = len(io.open(path, encoding='utf-8').read().split()) if os.path.exists(path) else 0
        lines.append('  %-34s %5d words' % (name, words))
        lines.append('      %s' % desc)
    lines += [
        '',
        'Part 2. Result files, S1 to S14',
        '-------------------------------',
        '',
        'One directory per experiment, each holding the per-query records, the aggregate and',
        'per-stratum summaries, the adaptive-attacker sweep, and a human-readable summary. These',
        'regenerate every number reported in Section 6. The mapping from directory to manuscript',
        'table is given in the repository README.',
        '',
    ]
    dirs = sorted(d for d in os.listdir(STAGE) if os.path.isdir(os.path.join(STAGE, d)))
    for d in dirs:
        n = sum(len(f) for _r, _d, f in os.walk(os.path.join(STAGE, d)))
        lines.append('  %-34s %d files' % (d, n))
    lines += [
        '',
        'Repository',
        '----------',
        '',
        'The implementation and the scripts that regenerate these files are at',
        'https://github.com/luj00133-dev/rag-poison-fairness',
        '',
    ]
    io.open(os.path.join(STAGE, 'README_SUPPLEMENTARY.txt'), 'w', encoding='utf-8',
            newline='\n').write('\n'.join(lines))

    # repackage
    out = ZIP
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
        for root, _dirs, files in os.walk(STAGE):
            for f in sorted(files):
                full = os.path.join(root, f)
                z.write(full, os.path.relpath(full, STAGE))
    print()
    print('wrote %s (%.1f MB)' % (out, os.path.getsize(out) / 1e6))
    with zipfile.ZipFile(out) as z:
        names = z.namelist()
        print('  entries: %d' % len(names))
        for want in [n for n, _ in SECTIONS]:
            print('    %-34s %s' % (want, 'present' if want in names else 'ABSENT'))
    shutil.rmtree(STAGE)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
