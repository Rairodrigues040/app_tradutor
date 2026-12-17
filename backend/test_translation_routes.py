from io import BytesIO
from unittest.mock import patch

import httpx

from fastapi.testclient import TestClient

from openai import (
    AuthenticationError,
    RateLimitError,
    APITimeoutError,
    APIConnectionError
)

from app.main import app


client = TestClient(app)


# PDF válido criado apenas para o teste.
fake_pdf = BytesIO(
    b"%PDF-1.4\n"
    b"1 0 obj<</Type/Catalog>>endobj\n"
    b"%%EOF"
)


fake_request = httpx.Request(
    method="POST",
    url="https://api.openai.com/v1/responses"
)


# =====================================================
# TESTE 1 — ERRO DE AUTENTICAÇÃO
# =====================================================

with patch(
    "app.routes.translation_routes.validate_and_extract_pdf",
    return_value={
        "filename": "teste.pdf",
        "extracted_text": "Artificial intelligence.",
        "page_count": 1,
        "character_count": 25,
        "content": b""
    }
), patch(
    "app.routes.translation_routes.translate_text",
    side_effect=AuthenticationError(
        message="Chave inválida.",
        response=httpx.Response(
            status_code=401,
            request=fake_request
        ),
        body=None
    )
):

    response = client.post(
        "/api/v1/translation/translate",
        files={
            "file": (
                "teste.pdf",
                fake_pdf.getvalue(),
                "application/pdf"
            )
        }
    )

    assert response.status_code == 500

    print("TESTE 1 APROVADO: Erro de autenticação.")


# =====================================================
# TESTE 2 — LIMITE DE REQUISIÇÕES
# =====================================================

with patch(
    "app.routes.translation_routes.validate_and_extract_pdf",
    return_value={
        "filename": "teste.pdf",
        "extracted_text": "Artificial intelligence.",
        "page_count": 1,
        "character_count": 25,
        "content": b""
    }
), patch(
    "app.routes.translation_routes.translate_text",
    side_effect=RateLimitError(
        message="Limite atingido.",
        response=httpx.Response(
            status_code=429,
            request=fake_request
        ),
        body=None
    )
):

    response = client.post(
        "/api/v1/translation/translate",
        files={
            "file": (
                "teste.pdf",
                fake_pdf.getvalue(),
                "application/pdf"
            )
        }
    )

    assert response.status_code == 429

    print("TESTE 2 APROVADO: Limite de requisições.")


# =====================================================
# TESTE 3 — TIMEOUT
# =====================================================

with patch(
    "app.routes.translation_routes.validate_and_extract_pdf",
    return_value={
        "filename": "teste.pdf",
        "extracted_text": "Artificial intelligence.",
        "page_count": 1,
        "character_count": 25,
        "content": b""
    }
), patch(
    "app.routes.translation_routes.translate_text",
    side_effect=APITimeoutError(
        request=fake_request
    )
):

    response = client.post(
        "/api/v1/translation/translate",
        files={
            "file": (
                "teste.pdf",
                fake_pdf.getvalue(),
                "application/pdf"
            )
        }
    )

    assert response.status_code == 504

    print("TESTE 3 APROVADO: Timeout.")


# =====================================================
# TESTE 4 — FALHA DE CONEXÃO
# =====================================================

with patch(
    "app.routes.translation_routes.validate_and_extract_pdf",
    return_value={
        "filename": "teste.pdf",
        "extracted_text": "Artificial intelligence.",
        "page_count": 1,
        "character_count": 25,
        "content": b""
    }
), patch(
    "app.routes.translation_routes.translate_text",
    side_effect=APIConnectionError(
        message="Falha de conexão.",
        request=fake_request
    )
):

    response = client.post(
        "/api/v1/translation/translate",
        files={
            "file": (
                "teste.pdf",
                fake_pdf.getvalue(),
                "application/pdf"
            )
        }
    )

    assert response.status_code == 503

    print("TESTE 4 APROVADO: Falha de conexão.")


print("\nTodos os testes das rotas foram concluídos!")


# =====================================================
# TESTE 5 — FLUXO COMPLETO DE TRADUÇÃO
# =====================================================

fake_translation = """
A inteligência artificial está transformando
diversos setores da sociedade.
"""

with patch(
    "app.routes.translation_routes.validate_and_extract_pdf",
    return_value={
        "filename": "artigo.pdf",
        "extracted_text": "Artificial intelligence is transforming society.",
        "page_count": 1,
        "character_count": 50,
        "content": b""
    }
) as mock_extract, patch(
    "app.routes.translation_routes.translate_text",
    return_value=fake_translation
) as mock_translate, patch(
    "app.routes.translation_routes.generate_pdf",
    return_value=b"%PDF-1.4\nPDF SIMULADO\n%%EOF"
) as mock_generate:

    response = client.post(
        "/api/v1/translation/translate",
        files={
            "file": (
                "artigo.pdf",
                fake_pdf.getvalue(),
                "application/pdf"
            )
        }
    )

    assert response.status_code == 200

    assert response.headers["content-type"] == "application/pdf"

    assert response.content == b"%PDF-1.4\nPDF SIMULADO\n%%EOF"

    mock_extract.assert_called_once()

    mock_translate.assert_called_once_with(
        "Artificial intelligence is transforming society."
    )

    mock_generate.assert_called_once_with(
        fake_translation
    )

    print("TESTE 5 APROVADO: Fluxo completo de tradução.")