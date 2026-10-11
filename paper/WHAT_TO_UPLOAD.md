# What to upload, and what is in this folder but must not be

This folder holds two manuscripts. Reading the wrong one is the easiest mistake to make here, so the upload list
is written out rather than left to be inferred from file names.

## The journal reviews double anonymized

Its peer review page states: "This journal follows a double anonymized review process." Elsevier's guidelines for
such journals add that every file except the **title page**, the **cover letter** and **LaTeX source** is
typically included in the version sent to reviewers.

So the upload uses the anonymized manuscript and the anonymized supplementary archive. The author details belong
only in the title page and the cover letter, which reviewers do not receive.

## Upload these

| File | What it is |
|---|---|
| `manuscript_anonymized.docx` | the manuscript: no author names, affiliations or repository location |
| `title_page.docx` | title, author, affiliation, corresponding email, ORCID — **not sent to reviewers** |
| `cover_letter.docx` | the letter — **not sent to reviewers** |
| `highlights.docx` | five highlights, each within the 85-character limit |
| `Response_to_the_Editor.docx` | the point-by-point response, titled exactly as the editor asked |
| `supplementary_data_anonymized.zip` | the supplementary sections and result files, repository location withheld |

## Do not upload these

| File | Why not |
|---|---|
| `manuscript_R1R2_v1.docx` | the named version. It carries the author's name and the repository URL, so it discloses the author to reviewers. Kept as the record should the editor ask for a named copy. |
| `supplementary_data.zip` | the named archive. Its README gives the repository URL, whose account name is the author's, so it discloses the author to any reviewer who opens it. |
| `manuscript_B_adaptive_v1.docx` | **a different paper.** "The Fragility of Fair Retrieval Under an Informed Attacker", targeted at IEEE TDSC or TIFS. It shares this repository because it shares the code and result files. Uploading it would send the wrong manuscript. |

## Files here that are inputs, not deliverables

`_ipm_reference.docx` carries the journal's formatting into the Word build. `anonymized/` is an intermediate
build directory whose contents are copied up to `manuscript_anonymized.docx`.

## How each deliverable is produced

Everything is generated, so nothing here is edited by hand and then forgotten:

| File | Built by |
|---|---|
| `manuscript_R1R2_v1.docx` | `paper/build_manuscript_docx.py` |
| `manuscript_anonymized.docx` | `analysis/make_anonymized.py` |
| `title_page.docx`, `highlights.docx`, `cover_letter.docx` | `analysis/make_word_materials.py`, `analysis/render_cover_letter.py` |
| `Response_to_the_Editor.docx` | `analysis/render_response_letter.py` |
| `supplementary_data.zip` and `_anonymized.zip` | `analysis/rebuild_supplementary.py`, which writes both |
| `_ipm_reference.docx` | `analysis/build_ipm_reference.py` |

The source of record for the manuscript is `paper/manuscript_R1R2_v1.md`. The LaTeX version is built from it by
`analysis/sync_tex_v7.py` and `paper/compile_papers.py`.

## Before uploading, in this order

1. Confirm the build is clean: `python paper/build_manuscript_docx.py` must end with `RESULT: build correct`. It
   refuses to run at all if the output file is open in Word, because a locked file once made a build report
   success while writing nothing.
2. Regenerate the anonymized manuscript and the three Word materials. They are separate builds and do not update
   themselves when the manuscript changes, so check each one's timestamp against its source.
3. Run `python analysis/check_double_anonymized.py` and confirm the identifier list comes back empty, for the
   manuscript and for the supplementary archive.
4. Open the Word file and look at it. Several defects in this revision were invisible to every automated check
   and were found only by looking at a rendered page: a heading with a collapsed line height, a table with no
   borders, a figure whose legend overlapped its data, and a figure caption running past its panel edge.
