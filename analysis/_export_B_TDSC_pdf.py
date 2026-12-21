import os, re
import win32com.client
src = os.path.abspath('paper/manuscript_B_TDSC_submission.docx')
dst = os.path.abspath('paper/manuscript_B_TDSC_submission.pdf')
word = win32com.client.Dispatch('Word.Application')
word.Visible = False
try:
    doc = word.Documents.Open(src, ReadOnly=True)
    doc.SaveAs(dst, FileFormat=17)
    doc.Close(False)
finally:
    word.Quit()
data = open(dst,'rb').read()
print('pdf bytes', len(data), 'pages', len(re.findall(rb'/Type\s*/Page[^s]', data)))
