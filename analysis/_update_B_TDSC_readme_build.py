import io
p='paper/README_SUBMISSION_B_TDSC.md'
s=io.open(p,encoding='utf-8').read()
def rep(old,new):
    global s
    n=s.count(old); assert n==1,(n,old[:90]); s=s.replace(old,new)
rep("| `manuscript_B_TDSC_submission.md` | clean source (no audit/meta language; four figures embedded) |\n| `manuscript_B_TDSC_submission.docx` | Word rendering, single-column A4, **18 pages** |\n| `manuscript_B_TDSC_submission.pdf` | Word export, 18 pages (single-column, content-complete; not yet IEEE two-column) |",
    "| `manuscript_B_TDSC_submission.pdf` | **final review PDF: IEEEtran two-column, 10 pages, four figures** |\n| `latex/paperB_TDSC.tex` / `latex/paperB_TDSC.pdf` | LaTeX source and build output of the two-column PDF |\n| `manuscript_B_TDSC_submission.docx` | Word content version, single-column, 18 pages (not the formatted submission) |\n| `manuscript_B_TDSC_submission.md` | clean source (no audit/meta language; four figures embedded) |")
rep("- TDSC regular-paper limit is **14 double-column pages** (per TDSC information\n  for authors). The present Word file is 18 pages in single-column A4 and is\n  therefore not yet in the required two-column IEEEtran layout. A template\n  conversion plus a page-count check is still needed before portal upload.\n  Content is complete at this point.",
    "- TDSC regular-paper limit is **14 double-column pages** (per TDSC information\n  for authors). The manuscript is now in the **IEEEtran two-column template and\n  is 10 pages**, so it is under the limit. The earlier Word rendering (18\n  single-column pages) is kept only as the content source.\n- The two-column PDF was compiled with MiKTeX pdflatex (3 passes): **0 errors,\n  0 undefined references, 0 overfull boxes**. All 10 pages were rasterised and\n  visually checked; figures and tables are in floats with their captions.\n- Build: `python analysis/make_B_TDSC_tex.py`, then `pdflatex paperB_TDSC.tex`\n  three times from `paper/latex/`.")
rep("- Convert to the IEEE TDSC two-column template and fit 14 double-column pages\n  (current single-column Word export is 18 pages).\n", "")
io.open(p,'w',encoding='utf-8',newline='\n').write(s)
print('README updated')
