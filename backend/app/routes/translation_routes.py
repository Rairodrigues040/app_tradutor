import re
from io import BytesIO

import pymupdf

from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import StreamingResponse
from starlette.concurrency import run_in_threadpool

from openai import (
    AuthenticationError,
    RateLimitError,
    APITimeoutError,
    APIConnectionError
)

from app.services.pdf_extractor import extract_text_from_pdf
from app.services.translation_service import translate_text
from app.services.pdf_generator import generate_pdf


router = APIRouter()


# =====================================================
# LIMITES DE PROCESSAMENTO
# =====================================================

MAX_FILE_SIZE = 20 * 1024 * 1024  # 20 MB
MAX_PAGE_COUNT = 100
MAX_CHARACTER_COUNT = 40_000


# =====================================================
# VALIDAÇÃO E EXTRAÇÃO DO PDF
# =====================================================

async def validate_and_extract_pdf(file: UploadFile):

    """
    Valida o arquivo PDF e extrai seu conteúdo textual.
    """

    # 1. Validar extensão

    if not file.filename or not file.filename.lower().endswith(".pdf"):

        raise HTTPException(
            status_code=400,
            detail="O arquivo precisa ser PDF."
        )

    # 2. Ler o conteúdo

    content = await file.read(MAX_FILE_SIZE + 1)

    if not content:
        raise HTTPException(
            status_code=400,
            detail="O arquivo está vazio."
        )

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="O PDF ultrapassa o limite de 20 MB."
        )

    # 4. Validar se é um PDF válido

    try:

        document = pymupdf.open(
            stream=content,
            filetype="pdf"
        )

        if not document.is_pdf:

            document.close()

            raise HTTPException(
                status_code=400,
                detail="O arquivo enviado não é um PDF válido."
            )

        page_count = document.page_count

        if page_count > MAX_PAGE_COUNT:

            document.close()

            raise HTTPException(
                status_code=413,
                detail="O PDF ultrapassa o limite de 100 páginas."
            )

        document.close()

    except HTTPException:

        raise

    except Exception:

        raise HTTPException(
            status_code=400,
            detail="Não foi possível abrir o PDF. Verifique se o arquivo está corrompido."
        )

    # 5. Extrair texto

    try:

        extracted_text = await run_in_threadpool(
            extract_text_from_pdf,
            content
        )

    except Exception as error:

        print(f"Erro ao extrair texto do PDF: {error}")

        raise HTTPException(
            status_code=422,
            detail="Erro ao extrair o texto do PDF."
        )

    # 6. Verificar se existe texto extraído

    if not extracted_text.strip():

        raise HTTPException(
            status_code=422,
            detail="O PDF não possui texto extraível."
        )

    # 7. Contabilizar caracteres

    character_count = len(extracted_text)

    if character_count > MAX_CHARACTER_COUNT:

        raise HTTPException(
            status_code=413,
            detail="O PDF ultrapassa o limite de 40.000 caracteres."
        )

    return {
        "content": content,
        "filename": file.filename,
        "extracted_text": extracted_text,
        "page_count": page_count,
        "character_count": character_count
    }


# =====================================================
# ENDPOINT: EXTRAÇÃO DE TEXTO
# =====================================================

@router.post("/extract")
async def extract_pdf(file: UploadFile = File(...)):

    try:

        result = await validate_and_extract_pdf(file)

        return {
            "filename": result["filename"],
            "page_count": result["page_count"],
            "character_count": result["character_count"],
            "text": result["extracted_text"]
        }

    finally:

        await file.close()


# =====================================================
# ENDPOINT: TRADUÇÃO DO PDF
# =====================================================

@router.post("/translate")
async def translate_pdf(file: UploadFile = File(...)):

    try:

        # 1. Validar o PDF e extrair o texto.

        result = await validate_and_extract_pdf(file)

        extracted_text = result["extracted_text"]

        # 2. Traduzir o texto.

        translated_text = await run_in_threadpool(
            translate_text,
            extracted_text
        )

        if not translated_text.strip():

            raise HTTPException(
                status_code=500,
                detail="A tradução retornou vazia."
            )

        # 3. Gerar o PDF traduzido.

        pdf_bytes = await run_in_threadpool(
            generate_pdf,
            translated_text
        )

        # 4. Preparar o nome do arquivo.

        original_name = result["filename"].rsplit(".", 1)[0]

        safe_name = re.sub(
            r"[^a-zA-Z0-9_-]",
            "_",
            original_name
        )

        filename = f"{safe_name}_traduzido.pdf"

        # 5. Retornar o arquivo para download.

        return StreamingResponse(
            BytesIO(pdf_bytes),
            media_type="application/pdf",
            headers={
                "Content-Disposition": (
                    f'attachment; filename="{filename}"'
                )
            }
        )

    # =================================================
    # TRATAMENTO DE ERROS
    # =================================================

    except HTTPException:

        raise

    except AuthenticationError:

        raise HTTPException(
            status_code=500,
            detail="Falha na autenticação do serviço de tradução."
        )

    except RateLimitError:

        raise HTTPException(
            status_code=429,
            detail="Limite de requisições ou créditos insuficientes."
        )

    except APITimeoutError:

        raise HTTPException(
            status_code=504,
            detail="O serviço de tradução demorou demais para responder."
        )

    except APIConnectionError:

        raise HTTPException(
            status_code=503,
            detail="Não foi possível conectar ao serviço de tradução."
        )

    except Exception as error:

        print(f"Erro ao traduzir PDF: {error}")

        raise HTTPException(
            status_code=500,
            detail="Erro interno ao processar a tradução do PDF."
        )

    finally:

        await file.close()