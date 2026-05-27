from pathlib import Path
from PyPDF2 import PdfReader

pdf_path = Path('Course Companion FTE Hackathon IV.pdf')
text_path = Path('Course Companion FTE Hackathon IV.txt')
reader = PdfReader(str(pdf_path))
with text_path.open('w', encoding='utf-8') as f:
    for i, page in enumerate(reader.pages, 1):
        f.write(f'--- PAGE {i} ---\n')
        f.write(page.extract_text() or '')
        f.write('\n\n')
print(text_path.resolve())
