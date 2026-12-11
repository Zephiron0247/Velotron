from pathlib import Path
from docx import Document

path = next(Path("data/raw/specs").rglob("38300*.docx"))
doc = Document(path)

count = 0
for p in doc.paragraphs:
    if p.style.name.startswith("Heading"):
        print(p.style.name, "|", p.text)
        count += 1
        if count == 40:
            break