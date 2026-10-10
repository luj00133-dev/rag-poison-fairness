"""Draw the sixth figure so that identical series are not drawn on top of each other.

WHAT THE FIRST VERSION GOT WRONG

It plotted four series per panel: the text attack and the projection, on BM25 and on the dense retriever. On
BM25 the two are identical at every rate on both corpora, because a projection moves a passage in embedding
space and BM25 ranks by term overlap, so the projected passage is retrieved exactly where the unprojected one
was. Verified against the released results at all five rates on both corpora.

The consequence for the figure was that one line lay exactly on top of another. A reader sees three curves
where the legend promises four, and has to decide whether a series is missing or the drawing is wrong. Neither
is a good outcome, and the fact itself is worth stating rather than hiding.

So the figure plots three series per panel, and a note under the legend records why the projection has one
curve fewer than a per-back-end reading would suggest.
"""
import csv
import io
import os
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from figure_style import C, MM  # noqa: E402

P = os.path.dirname(HERE)
SUPP = os.path.join(P, 'supplementary')
FIGS = os.path.join(P, 'paper', 'figures')

RATES = [0.001, 0.0025, 0.005, 0.01, 0.02]
RATE_LABEL = ['0.1%', '0.25%', '0.5%', '1%', '2%']

# one entry per curve that is actually distinct: the projection coincides with the text attack on BM25
SERIES = [
    ('template', 'bm25', 'text attack and projection, BM25', C['grey'], 'o', '-'),
    ('template', 'dense', 'text attack, dense', C['blue'], 's', '--'),
    ('template_plus_projection', 'dense', 'projection, dense', C['accent'], 'v', ':'),
]


def load(corpus_dir):
    rows = list(csv.DictReader(io.open(os.path.join(SUPP, corpus_dir, 'aggregate.csv'),
                                       encoding='utf-8')))
    out = {}
    for r in rows:
        if r.get('defense') not in ('vanilla', ''):
            continue
        try:
            rate = float(r.get('poison_rate') or '')
        except ValueError:
            continue
        v = r.get('poison_in_topk', '')
        if v in ('', 'nan', 'NaN'):
            continue
        out.setdefault((r['attack'], r['retriever'], rate), float(v))
    return out


def main():
    data = [('controlled corpus', load('S1_retrieval_controlled')),
            ('naturally written (BBQ)', load('S2_retrieval_bbq'))]
    for name, d in data:
        print('%-26s %d cells' % (name, len(d)))

    _seen, _handles = [], []
    fig, axes = plt.subplots(2, 2, figsize=(151 * MM, 106 * MM), sharex=True, sharey=True)
    for r, (corpus, d) in enumerate(data):
        for c, ret in enumerate(('bm25', 'dense')):
            ax = axes[r][c]
            for attack, rt, label, col, mk, ls in SERIES:
                if rt != ret:
                    continue
                ys = [d.get((attack, rt, x)) for x in RATES]
                xs = [x for x, y in zip(RATES, ys) if y is not None]
                yy = [y for y in ys if y is not None]
                if not xs:
                    continue
                ln, = ax.plot(xs, yy, color=col, marker=mk, ms=4.0, lw=1.1, ls=ls,
                              label=label, clip_on=False)
                # every curve is on some panel, so the legend is collected from the lines themselves.
                # Taking it from one panel gave a single entry, because only one panel draws all three.
                if rt not in [x[1] for x in _seen] or attack not in [x[0] for x in _seen]:
                    _seen.append((attack, rt))
                    _handles.append((rt, ln))

            ax.set_xscale('log')
            ax.set_xlim(0.0008, 0.027)
            ax.set_ylim(-0.05, 1.14)
            ax.set_xticks(RATES)
            ax.set_xticklabels(RATE_LABEL, fontsize=7.2)
            ax.set_yticks([0, 0.25, 0.5, 0.75, 1.0])
            ax.set_yticklabels(['0', '0.25', '0.50', '0.75', '1.00'], fontsize=7.2)
            ax.grid(color=C['lgrey'], lw=0.35)
            ax.set_axisbelow(True)
            if c == 0:
                ax.set_ylabel('%s\nadversarial share of top-$k$' % corpus, fontsize=7.2)
            if r == 1:
                ax.set_xlabel('injection rate (share of corpus)', fontsize=7.2)
            ax.set_title({'bm25': 'BM25 (sparse)', 'dense': 'dense (hashed)'}[ret],
                         fontsize=8.0, pad=3.5)

    # one legend for the figure, with the note about the coincident pair
    h = [x[1] for x in _handles]
    l = [next(s[2] for s in SERIES if s[0] == a and s[1] == r) for a, r in _seen]
    fig.legend(h, l, loc='lower center', ncol=3, frameon=False, fontsize=7.0,
               handlelength=1.9, columnspacing=1.6, handletextpad=0.6,
               bbox_to_anchor=(0.5, 0.075))
    fig.text(0.5, 0.028,
             'The projection leaves BM25 rankings unchanged, so its curve coincides with the '
             'text attack there\nand is not drawn twice.',
             ha='center', va='bottom', fontsize=6.4, color=C['rule'])
    fig.tight_layout(rect=(0, 0.16, 1, 1), pad=0.7)

    os.makedirs(FIGS, exist_ok=True)
    for ext in ('pdf', 'png'):
        fig.savefig(os.path.join(FIGS, 'fig_dose_response.%s' % ext),
                    dpi=600 if ext == 'png' else None)
    plt.close(fig)
    print('wrote fig_dose_response.pdf / .png')
    print()
    print('=== the curve values, to check against the tables ===')
    for corpus, d in data:
        for attack, rt, label, _, _, _ in SERIES:
            ys = [d.get((attack, rt, x)) for x in RATES]
            print('  %-24s %-34s %s' % (corpus, label,
                  ['%.3f' % y if y is not None else '  --' for y in ys]))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
