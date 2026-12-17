from app.services.pdf_generator import generate_pdf

translated_text = """
O papilomavírus humano é uma das infecções sexualmente
transmissíveis mais comuns em todo o mundo.

A maioria das infecções é transitória e desaparece
espontaneamente.
"""

pdf = generate_pdf(translated_text)

with open("documento_traduzido.pdf", "wb") as file:
    file.write(pdf)

print("PDF gerado com sucesso!")