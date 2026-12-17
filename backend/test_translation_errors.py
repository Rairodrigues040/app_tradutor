from unittest.mock import patch
import httpx

from openai import (
    APITimeoutError,
    APIConnectionError,
    AuthenticationError,
    RateLimitError
)

from app.services.translation_service import translate_text


# =====================================================
# CONFIGURAÇÕES DOS TESTES
# =====================================================

TEXT = "Artificial intelligence is transforming healthcare."

# Requisição HTTP fictícia.
# Não realiza chamadas reais à OpenAI.

fake_request = httpx.Request(
    method="POST",
    url="https://api.openai.com/v1/responses"
)


# =====================================================
# TESTE 1: TIMEOUT
# =====================================================

with patch(
    "app.services.translation_service.client.responses.create",
    side_effect=APITimeoutError(request=fake_request)
):

    try:
        translate_text(TEXT)

    except RuntimeError as error:

        assert "demorou demais" in str(error).lower()

        print("TESTE 1 APROVADO: Timeout identificado.")


# =====================================================
# TESTE 2: FALHA DE CONEXÃO
# =====================================================

with patch(
    "app.services.translation_service.client.responses.create",
    side_effect=APIConnectionError(
        message="Falha simulada de conexão.",
        request=fake_request
    )
):

    try:
        translate_text(TEXT)

    except RuntimeError as error:

        assert "conexão com a openai" in str(error).lower()

        print("TESTE 2 APROVADO: Falha de conexão identificada.")


# =====================================================
# TESTE 3: ERRO DE AUTENTICAÇÃO
# =====================================================

with patch(
    "app.services.translation_service.client.responses.create",
    side_effect=AuthenticationError(
        message="Chave de API inválida.",
        response=httpx.Response(
            status_code=401,
            request=fake_request
        ),
        body=None
    )
):

    try:
        translate_text(TEXT)

    except RuntimeError as error:

        assert "autenticação" in str(error).lower()

        print("TESTE 3 APROVADO: Erro de autenticação identificado.")


# =====================================================
# TESTE 4: LIMITE DE REQUISIÇÕES
# =====================================================

with patch(
    "app.services.translation_service.client.responses.create",
    side_effect=RateLimitError(
        message="Limite de requisições atingido.",
        response=httpx.Response(
            status_code=429,
            request=fake_request
        ),
        body=None
    )
):

    try:
        translate_text(TEXT)

    except RuntimeError as error:

        assert "limite de requisições" in str(error).lower()

        print("TESTE 4 APROVADO: Limite de requisições identificado.")


# =====================================================
# RESULTADO FINAL
# =====================================================

print("\nTodos os testes de tratamento de erros foram concluídos!")