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

| File | Upload as | What it is |
|---|---|---|
| `manuscript_anonymized.docx` | **Manuscript** | the manuscript: no author names, affiliations or repository location |
| `title_page.docx` | **Title Page** | title, author, affiliation, corresponding email, ORCID — **not sent to reviewers** |
| `cover_letter.docx` | **Cover Letter** | the letter — **not sent to reviewers** |
| `highlights.docx` | **Highlights** | five highlights, each within the 85-character limit |
| `supplementary_data_anonymized.zip` | **Supplementary Material** | the supplementary sections and result files, repository location withheld |

## The Response to the Editor: do not upload it as a file

The editor asked for a "detailed (and titled as) ***Response to the Editor***". That does not mean renaming the
manuscript. The manuscript stays `manuscript_anonymized.docx`; the response is a separate document, and one
already exists.

**It must not be uploaded as a file.** The Response to the Editor is a file type that is not exempt under the
journal's double anonymized policy, so a file upload would be shared with reviewers, and this document is
addressed to the editor and signed with the author's name. Uploading it would disclose the author to every
reviewer, which is the one thing the anonymized manuscript exists to prevent. `check_reviewer_visible_files.py`
flags exactly this, and currently reports the response as identifying the author.

The safe routes, in the order to try them:

1. **Paste its text into the submission system's response field.** Editorial Manager has a field for responding to
   the editor's or reviewers' comments, and this is what it is for. Content entered there goes to the editor and
   not to reviewers. Nothing needs to be uploaded.
2. **If no such field exists in this journal's configuration**, upload the response under whatever generic item
   type the system offers for correspondence, **not** under Manuscript, Title Page or Supplementary Material, and
   say so in the cover letter: the cover letter is not sent to reviewers, so it is the place to tell the
   editorial office that the response is for them and carries author details.
3. **If the system offers no separate route at all**, email it to the editorial office and say so in the cover
   letter. A response the editor can read is required; a response the reviewers can read is a defect.

The response is prepared in three forms from one source: `Response_to_the_Editor.md`, `.docx` and `.txt`. The
`.txt` exists so its content can be pasted into a text box without carrying any formatting. Use that one if the
system's field strips or rejects the Word file.

## Do not upload these

| File | Why not |
|---|---|
| `Response_to_the_Editor.docx` **as a file** | it names the author and is not an exempt file type, so an upload puts it in front of reviewers. See above for the three routes. |
| `manuscript_R1R2_v1.docx` | the named version. It carries the author's name and the repository URL, so it discloses the author to reviewers. Kept as the record should the editor ask for a named copy. |
| `supplementary_data.zip` | the named archive. Its README gives the repository URL, whose account name is the author's, so it discloses the author to any reviewer who opens it. |
| `manuscript_B_adaptive_v1.docx` | **a different paper.** "The Fragility of Fair Retrieval Under an Informed Attacker", targeted at IEEE TDSC or TIFS. It shares this repository because it shares the code and result files. Uploading it would send the wrong manuscript. |

## Approving the submission

Elsevier's own instructions: after the submission steps are complete and the PDF has been built, the corresponding
author must view and approve the PDF "in order for the submission to be submitted to the journal for review". A
submission left without approval is not submitted, and incomplete submissions are eventually deleted under the
journal's retention policy. So `Build PDF for my Approval` and then `Approve Submission` are two separate actions
and both are required.

Before approving, download the merged PDF and confirm which file landed in which position. That is the last
opportunity to catch a named file in a reviewer-visible slot, and it is the one check that cannot be made from
this repository, because it depends on the system's configuration rather than on the files.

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
