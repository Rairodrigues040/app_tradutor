from app.services.translation_service import (
    translate_text,
    split_text_into_chunks
)

# Texto de teste com mais de 8.000 caracteres
paragraph = """
Human papillomavirus (HPV) is one of the most common
sexually transmitted infections worldwide. Most HPV
infections are transient and resolve spontaneously.
Persistent infections with high-risk HPV types can
increase the risk of developing cervical cancer.
"""

text = paragraph * 150

# Verifica quantas partes serão criadas
chunks = split_text_into_chunks(text)

print(f"\nTamanho do texto original: {len(text)} caracteres")
print(f"Quantidade de partes: {len(chunks)}")

for index, chunk in enumerate(chunks):
    print(f"Parte {index + 1}: {len(chunk)} caracteres")

# Executa a tradução
translated_text = translate_text(text)

print("\n========== TRADUÇÃO CONCLUÍDA ==========")
print(f"Caracteres traduzidos: {len(translated_text)}")
print("\nPrimeiros 1000 caracteres da tradução:\n")
print(translated_text[:1000])