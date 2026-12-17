import pymupdf

from app.services.pdf_extractor import extract_text_from_pdf


document = pymupdf.open("documento_teste.pdf")
pdf_content = document.tobytes()
document.close()

text = extract_text_from_pdf(pdf_content)

print(text)