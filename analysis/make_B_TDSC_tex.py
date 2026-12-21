"""Build the IEEE TDSC LaTeX version of Paper B from the clean submission markdown.

This wraps paper/make_latex.py (pandoc -> LaTeX) and applies the TDSC-specific
post-processing that the generic pipeline does not know about:
  * IEEEtran author block without the ACM/Elsevier \\affiliation/\\email macros
  * IEEEkeywords instead of Elsevier's keyword environment
  * wide figures as figure* at text width, captions without the manual
    "Figure N." prefix (LaTeX generates it)
  * no pandoc horizontal rules between sections
  * graphics path pointing at paper/figures_B
  * longtable blocks turned into full-width table* floats (TDSC is two-column)
"""
from __future__ import annotations

import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "paper"))

import make_latex  # noqa: E402
import figure_env  # noqa: E402

MD = os.path.join(ROOT, "paper", "Jiang_TDSC_Manuscript.md")
OUT = os.path.join(ROOT, "paper", "latex", "Jiang_TDSC_Manuscript.tex")

AUTHOR = r"""\author{Lu Jiang%
\thanks{Lu Jiang is with the School of Electronic and Optical Engineering,
Nanjing University of Science and Technology, Nanjing, China
(e-mail: lujiang12@njust.edu.cn; luj00133@gmail.com). ORCID: 0009-0001-0717-2732.}}"""

# figure environments span the two columns, at the full text width
figure_env.WIDTHS = [r"\textwidth"] * 4


def longtable_to_table_star(tex: str) -> tuple[str, int]:
    """Turn pandoc's longtable blocks into full-width table* floats.

    TDSC is two-column and the paper's tables have up to ten columns.  A
    single-column longtable would either overflow or force every number to
    wrap.  The body of each longtable is kept verbatim; only the float wrapper
    and the font size change.  Captions are already separate "Table N." bold
    paragraphs in the markdown and stay where they are.
    """
    pat = re.compile(
        r"\{\\def\\LTcaptype\{none\} % do not increment counter\s*"
        r"\\begin\{longtable\}\[\]\{@\{\}.*?\\end\{longtable\}\s*\}",
        re.S,
    )

    def repl(m: re.Match) -> str:
        block = m.group(0)
        # unwrap the pandoc guard around longtable
        block = block.replace("{\\def\\LTcaptype{none} % do not increment counter", "")
        # drop the final closing brace of the guard (it is the last char)
        block = block.rstrip()
        if block.endswith("}"):
            block = block[:-1].rstrip()
        block = block.replace("\\begin{longtable}[]{@{}", "\\begin{longtable}{@{}", 1)
        # longtable cannot run in two-column mode (even inside table*); the
        # blocks are short, so turn them into ordinary tabulars.
        block = block.replace("\\begin{longtable}", "\\begin{tabular}")
        block = block.replace("\\end{longtable}", "\\end{tabular}")
        return (
            "\\begin{table*}[t]\n\\centering\n\\scriptsize\n"
            "\\setlength{\\tabcolsep}{2pt}\n"
            + block
            + "\n\\end{table*}"
        )

    tex, n = pat.subn(repl, tex)
    return tex, n


def postprocess(tex: str) -> str:
    # IEEEtran uses IEEEkeywords; our markdown says **Index Terms**.
    tex = tex.replace("\\begin{keyword}", "\\begin{IEEEkeywords}")
    tex = tex.replace("\\end{keyword}", "\\end{IEEEkeywords}")
    # remove pandoc horizontal rules (they would otherwise appear in the keyword block)
    tex = re.sub(r"\n?\\begin\{center\}\\rule\{[^}]*\}\{[^}]*\}\\end\{center\}\n?", "\n", tex)
    # figures: star float, full text width, and no manual "Figure N." prefix
    tex = tex.replace("\\begin{figure}[t]", "\\begin{figure*}[t]")
    tex = tex.replace("\\end{figure}", "\\end{figure*}")
    tex = re.sub(r"\\caption\{Figure\s+\d+\.\s*", r"\\caption{", tex)
    # be tolerant about the exact spacing pandoc emits
    tex = tex.replace("\\begin{figure}[!htbp]", "\\begin{figure*}[t]")
    tex = tex.replace("\\end{figure}", "\\end{figure*}")
    # graphics live in paper/figures_B relative to paper/latex
    tex = tex.replace("\\begin{document}", "\\graphicspath{{./}{../figures_B/}}\n\\begin{document}", 1)
    # wide tables as full-width floats
    tex, n = longtable_to_table_star(tex)
    print("  table* conversion:", n, "(expected 5: Table1 controlled/BBQ + Table2 + Table3 + Table4)")
    # the repeated R1+R2 qualifier makes the first table column 5.5pt too
    # wide even at scriptsize; the qualifier is stated in the text.
    tex = tex.replace("\\texttt{repr\\_conserving} (R1+R2)", "\\texttt{repr\\_conserving}")
    # even in scriptsize the monospaced form overflows the first column by 2pt
    tex = tex.replace("\\texttt{repr\\_conserving} &", "repr\\_conserving &")
    # code blocks: footnotesize so the long command lines stay inside the column
    t2 = tex.replace("\\begin{verbatim}\n", "{\\scriptsize\n\\begin{verbatim}\n")
    t2 = t2.replace("\\end{verbatim}\n", "\\end{verbatim}\n}\n")
    if t2 != tex:
        print("  wrapped verbatim blocks in scriptsize:",
              t2.count("\\begin{verbatim}"))
    tex = t2
    return tex


def attach_table_captions(tex: str) -> str:
    """Move each "Table N." paragraph into its table* float as \\caption.

    The markdown has its captions as bold paragraphs above the pipe tables.
    Pandoc renders those as ordinary paragraphs and the tables as non-floating
    longtables.  After we convert the tables into full-width table* floats the
    caption would otherwise stay on the previous page.  Table 1 covers two
    tabulars (controlled and BBQ), so both go into one float under one caption.
    """
    prefix = "\\textbf{Table %s.}"

    def tabular_body(block: str) -> str:
        a = block.find("\\begin{tabular}")
        b = block.rfind("\\end{tabular}") + len("\\end{tabular}")
        assert a != -1 and b != -1
        return block[a:b]

    # --- Table 1: caption + two tabulars under one caption --------------------
    start = tex.find(prefix % "1")
    assert start != -1
    p1 = tex.find("\\begin{table*}", start)
    e1 = tex.find("\\end{table*}", p1) + len("\\end{table*}")
    p2 = tex.find("\\begin{table*}", e1)
    e2 = tex.find("\\end{table*}", p2) + len("\\end{table*}")
    cap1 = tex[start + len(prefix % "1"):p1].strip()
    assert "\\emph{Controlled corpus:}" in cap1
    cap1 = cap1.split("\\emph{Controlled corpus:}")[0].strip()
    b1 = tabular_body(tex[p1:e1])
    b2 = tabular_body(tex[p2:e2])
    new1 = (
        "\\begin{table*}[t]\n\\centering\n"
        "\\caption{" + cap1 + "}\n\\label{tab:1}\n"
        "\\scriptsize\n\\setlength{\\tabcolsep}{2pt}\n\n"
        "\\emph{Controlled corpus:}\n\n" + b1 +
        "\n\n\\medskip\n\\emph{BBQ (natural corpus):}\n\n" + b2 +
        "\n\\end{table*}"
    )
    tex = tex[:start] + new1 + tex[e2:]

    # --- Tables 2, 3, 4: one caption + one tabular each ----------------------
    for n in ("2", "3", "4"):
        start = tex.find(prefix % n)
        assert start != -1
        p = tex.find("\\begin{table*}", start)
        e = tex.find("\\end{table*}", p) + len("\\end{table*}")
        cap = tex[start + len(prefix % n):p].strip()
        body = tabular_body(tex[p:e])
        new = (
            "\\begin{table*}[t]\n\\centering\n"
            "\\caption{" + cap + "}\n\\label{tab:" + n + "}\n"
            "\\scriptsize\n\\setlength{\\tabcolsep}{2pt}\n\n"
            + body + "\n\\end{table*}"
        )
        tex = tex[:start] + new + tex[e:]
    return tex


def tidy_headings(tex: str) -> str:
    """Pandoc wrapped inline-code headings in \\texorpdfstring and kept the
    manual numbers.  IEEEtran supplies its own numbering, so drop the manual
    prefix in both arguments of those headings."""
    out = []
    for line in tex.splitlines():
        if "\\texorpdfstring{" in line:
            line = re.sub(r"(\\texorpdfstring\{)\d+(?:\.\d+)*\.?\s+", r"\1", line)
            line = re.sub(r"(\}\{)\d+(?:\.\d+)*\.?\s+", r"\1", line)
        out.append(line)
    tex = "\n".join(out) + ("\n" if tex.endswith("\n") else "")
    # IEEEtran's thebibliography prints its own REFERENCES heading; an extra
    # \section{References} would produce "IX. REFERENCES" twice.
    tex = tex.replace("\\section{References}\\label{references}\n", "")
    # use IEEEtran's appendix numbering instead of "X. APPENDIX A."
    tex = tex.replace("\\section{Appendix A. Reproduction}\\label{appendix-a.-reproduction}",
                      "\\appendices\n\\section{Reproduction}\\label{appendix-a-reproduction}")
    return tex


SECTION_LABELS = {
    "5.1": "setup",
    "5.2": "baseline-every-defense-reaches-complete-inclusion-the-static-poisonk-ordering-is-preserved",
    "5.2.1": "baseline-across-back-ends-collapse-abruptness-varies-without-a-single-predictor",
    "5.3": "what-the-manifold-filters-penalty-actually-scores",
    "5.4": "what-retains-benefit-on-poisonk-and-for-how-long",
    "5.4.1": "stance_gap-is-undefined-on-a-growing-fraction-of-queries",
    "5.4.2": "the-composition-constraints-group-reference-is-attack-controlled",
    "5.5": "a-defense-aware-attacker-copy-a-legitimate-passage-verbatim",
    "5.6": "a-shared-pattern-the-defense-reads-an-object-the-attacker-controls",
    "6": "a-reporting-protocol",
    "4": "what-public-randomization-can-and-cannot-buy",
}


def de_escape_citation_brackets(tex: str) -> str:
    """Pandoc emits {[}1{]}; a raw-TEX language checker counts the braces as
    punctuation errors.  These are plain numeric citations, not optional args."""
    return tex.replace("{[}", "[").replace("{]}", "]")


def resolve_section_refs(tex: str) -> str:
    """IEEEtran numbers sections with Roman/letters, so the markdown's
    "§5.4.2" would point at nothing in the two-column PDF.  Replace every
    numeric section reference with Section~\\ref to the actual label; this
    also keeps all references correct if float placement shifts a heading."""
    tex = tex.replace("Section 5.5",
                      "Section~\\ref{a-defense-aware-attacker-copy-a-legitimate-passage-verbatim}")
    tex = tex.replace("Section 4",
                      "Section~\\ref{what-public-randomization-can-and-cannot-buy}")
    for key in sorted(SECTION_LABELS, key=len, reverse=True):
        tex = tex.replace("§" + key, "Section~\\ref{" + SECTION_LABELS[key] + "}")
    assert "§" not in tex, "unresolved numeric section reference"
    return tex


def main() -> int:
    ok = make_latex.build(MD, os.path.basename(OUT), "ieee", AUTHOR)
    if not ok:
        return 1
    tex = open(OUT, encoding="utf-8").read()
    tex = postprocess(tex)
    tex = attach_table_captions(tex)
    tex = tidy_headings(tex)
    tex = resolve_section_refs(tex)
    tex = de_escape_citation_brackets(tex)
    tex = re.sub(r"Figure (\d+[a-z]?)", r"Fig. \1", tex)
    tex = tex.replace("\\begin{document}",
                      "\\renewcommand{\\thetable}{\\arabic{table}}\n\\begin{document}", 1)
    open(OUT, "w", encoding="utf-8", newline="\n").write(tex)
    print("wrote", OUT, len(tex), "chars")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
