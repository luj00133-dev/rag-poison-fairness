p='paper/README_SUBMISSION_B_TDSC.md'
s=open(p,encoding='utf-8').read()
s=s.replace('**163 words**','**174 words**').replace('abstract 163 words','abstract 174 words')
old='| `manuscript_B_TDSC_submission.docx` | Word content version, single-column, 19 pages (not the formatted submission) |'
new=old+'\n| `cover_letter_B_TDSC.md` | editor-facing cover letter draft (author must confirm declarations) |'
assert old in s; s=s.replace(old,new)
old='   E5-base-v2 already saturated; BBQ partial (beats standard sweep, below\n   undefended).\n'
new='   E5-base-v2 already saturated; BBQ partial (beats standard sweep, below\n   undefended). At λ=0.25 the same verbatim copy also raises `poison@k` for\n   `multi_query` from 0.958 to 1.000 and for `repr_conserving` from 0.875 to 0.938.\n'
assert old in s; s=s.replace(old,new)
old='- Cover letter, submission-system metadata, any required declaration forms.'
new='- Cover-letter draft: `cover_letter_B_TDSC.md`; confirm its originality/overlap\n  statements, fill the declarations, and supply the submission-system metadata.'
assert old in s; s=s.replace(old,new)
open(p,'w',encoding='utf-8',newline='\n').write(s)
print('README updated for strengthening round')
