# What to upload, and what is in this folder but must not be

This folder holds two manuscripts. Reading the wrong one is the single easiest mistake to make here, so
the upload list is written out rather than left to be inferred from file names.

## Upload these, for the IP&M resubmission of Paper A

| File | What it is |
|---|---|
| `manuscript_R1R2_v1.docx` | the manuscript, 17,222 words, 15 tables, 5 figures |
| `manuscript_anonymized.docx` | the same, with the repository URL and the author's name, email and ORCID removed |
| `title_page.docx` | title, author, affiliation, corresponding email, ORCID |
| `cover_letter.docx` | the revision letter |
| `highlights.docx` | five highlights, each within the 85-character limit |
| `Response_to_the_Editor.docx` | the point-by-point response, titled exactly as the editor asked |
| `supplementary_data.zip` | the supplementary sections and the released result files |

`manuscript_R1R2_v1.docx` and `manuscript_anonymized.docx` are the same document apart from the
anonymisation. Which one to upload depends on whether this journal uses single- or double-anonymised
review, which its author guide does not state; both are kept so the choice can be made at submission.

## Do not upload this

| File | Why not |
|---|---|
| `manuscript_B_adaptive_v1.docx` | **this is a different paper.** "The Fragility of Fair Retrieval Under an Informed Attacker", targeted at IEEE TDSC or TIFS. It shares the repository because it shares the code and the result files. Uploading it would send the wrong manuscript. |

## Files here that are inputs, not deliverables

`_ipm_reference.docx` is the template that carries the journal's formatting into the Word build. It is
not a submission file. `anonymized/` is an intermediate build directory; its contents are copied up to
`manuscript_anonymized.docx`.

## How each deliverable is produced

Everything is generated, so nothing here is edited by hand and then forgotten:

| File | Built by |
|---|---|
| `manuscript_R1R2_v1.docx` | `paper/build_manuscript_docx.py` |
| `manuscript_anonymized.docx` | `analysis/make_anonymized.py` |
| `title_page.docx`, `highlights.docx`, `cover_letter.docx` | `analysis/make_word_materials.py` |
| `Response_to_the_Editor.docx` | `analysis/render_response_letter.py` |
| `_ipm_reference.docx` | `analysis/build_ipm_reference.py` |
| `supplementary_data.zip` | `analysis/build_supplementary_zip.py` |

The source of record for the manuscript is `paper/manuscript_R1R2_v1.md`. The LaTeX version is built from
it by `analysis/sync_tex_v7.py` and `paper/compile_papers.py`.

## Before uploading, in this order

1. Confirm the manuscript builds clean: `python paper/build_manuscript_docx.py` must end with
   `RESULT: build correct`. It now also refuses to run at all if the output file is open in Word,
   because a locked file made an earlier build report success while writing nothing.
2. Regenerate `manuscript_anonymized.docx` and the three Word materials, since they are separate builds
   and do not update themselves when the manuscript changes.
3. Open both Word files and look at them. Several defects in this revision were invisible to every
   automated check and were found only by looking at a rendered page.
