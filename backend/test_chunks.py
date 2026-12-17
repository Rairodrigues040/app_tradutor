from app.services.translation_service import split_text_into_chunks


# =====================================================
# 1. TEXTO DE TESTE
# =====================================================

text = """
Artificial intelligence is transforming healthcare.
Machine learning algorithms can assist physicians.

Deep learning models are increasingly used
in medical image analysis.

These technologies can improve diagnostic accuracy.
"""


# =====================================================
# 2. DIVISÃO DO TEXTO
# =====================================================

chunks = split_text_into_chunks(
    text,
    chunk_size=100
)


# =====================================================
# 3. EXIBIÇÃO DOS RESULTADOS
# =====================================================

print("\n========== RESULTADO DO TESTE ==========")

for index, chunk in enumerate(chunks):

    print(f"\n--- CHUNK {index + 1} ---")

    print(chunk)

    print(f"Caracteres: {len(chunk)}")


# =====================================================
# 4. VALIDAÇÕES
# =====================================================

print("\n========== VALIDAÇÕES ==========")

# Verifica se nenhum chunk ultrapassou o limite.
for chunk in chunks:

    assert len(chunk) <= 100, (
        "Um chunk ultrapassou o limite de caracteres."
    )

print("OK: Todos os chunks respeitam o limite.")

# Verifica se o conteúdo original foi preservado.
reconstructed_text = "".join(chunks)

assert reconstructed_text == text, (
    "O conteúdo original foi alterado durante a divisão."
)

print("OK: O conteúdo original foi preservado.")

# Verifica se a divisão gerou chunks.
assert len(chunks) > 0

print("OK: A divisão dos chunks foi realizada.")

print("\nTodos os testes foram concluídos!")