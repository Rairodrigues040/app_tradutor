from app.services.translation_service import (
    translate_text,
    MAX_TRANSLATION_CHARS,
)


# =====================================================
# TESTE 1: TEXTO VAZIO
# =====================================================

try:
    translate_text("")

except ValueError as error:
    print("TESTE 1 APROVADO:")
    print(error)


# =====================================================
# TESTE 2: LIMITE DE CARACTERES
# =====================================================

large_text = "A" * (MAX_TRANSLATION_CHARS + 1)

try:
    translate_text(large_text)

except ValueError as error:
    print("\nTESTE 2 APROVADO:")
    print(error)


print("\nTestes concluídos sem chamadas à OpenAI!")