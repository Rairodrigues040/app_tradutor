import os
import re

from dotenv import load_dotenv
from openai import OpenAI


# =====================================================
# 1. CONFIGURAÇÃO DA OPENAI
# =====================================================

load_dotenv()

USE_MOCK_TRANSLATION = (
    os.getenv("USE_MOCK_TRANSLATION", "false").lower() == "true"
)

api_key = os.getenv("OPENAI_API_KEY")

client = None

if not USE_MOCK_TRANSLATION:

    if not api_key:
        raise ValueError(
            "OPENAI_API_KEY não encontrada no arquivo .env"
        )

    client = OpenAI(
        api_key=api_key,
        max_retries=0,
        timeout=120.0
    )


# =====================================================
# 2. CONFIGURAÇÕES E LIMITES
# =====================================================

CHUNK_SIZE = 8000

MODEL = "gpt-6-luna"

MAX_TRANSLATION_CHARS = 40_000

MAX_TRANSLATION_CHUNKS = 5

MAX_OUTPUT_TOKENS = 10000


# =====================================================
# 3. INSTRUÇÕES DE TRADUÇÃO
# =====================================================

TRANSLATION_INSTRUCTIONS = """
Você é um tradutor profissional especializado
em documentos acadêmicos e científicos.

Traduza o conteúdo do inglês para português brasileiro.

Regras:
1. Preserve integralmente o significado original.
2. Não resuma o conteúdo.
3. Não omita informações.
4. Preserve terminologias científicas.
5. Preserve siglas e nomes próprios.
6. Preserve referências bibliográficas.
7. Mantenha a organização dos parágrafos.
8. Não adicione explicações ou comentários.
9. Retorne somente o texto traduzido.
"""


# =====================================================
# 4. DIVISÃO DE TEXTOS GRANDES
# =====================================================

def split_text_into_chunks(
    text: str,
    chunk_size: int = CHUNK_SIZE
) -> list[str]:

    """
    Divide o texto em partes menores.

    Prioridade:
    1. Parágrafos.
    2. Frases.
    3. Palavras.

    Evita cortar palavras e frases desnecessariamente.
    """

    if chunk_size <= 0:
        raise ValueError(
            "O tamanho do chunk deve ser positivo."
        )

    if not text:
        return []

    chunks = []
    current_chunk = ""

    def add_part(part: str):

        nonlocal current_chunk

        if not part:
            return

        if len(current_chunk) + len(part) <= chunk_size:

            current_chunk += part

        else:

            if current_chunk:
                chunks.append(current_chunk)
                current_chunk = ""

            current_chunk = part

    def split_by_words(text_part: str):

        nonlocal current_chunk

        words = re.findall(r'\s*\S+|\s+', text_part)

        for word in words:

            if len(word) > chunk_size:

                if current_chunk:
                    chunks.append(current_chunk)
                    current_chunk = ""

                for i in range(0, len(word), chunk_size):

                    piece = word[i:i + chunk_size]

                    if len(piece) == chunk_size:
                        chunks.append(piece)
                    else:
                        current_chunk = piece

                continue

            if len(current_chunk) + len(word) > chunk_size:

                if current_chunk:
                    chunks.append(current_chunk)

                current_chunk = word

            else:

                current_chunk += word

    parts = re.split(
        r'(?<=[.!?])(?=\s)|(?<=\n)',
        text
    )

    for part in parts:

        if not part:
            continue

        if len(current_chunk) + len(part) <= chunk_size:

            add_part(part)

        else:

            if current_chunk:

                chunks.append(current_chunk)
                current_chunk = ""

            if len(part) > chunk_size:

                split_by_words(part)

            else:

                current_chunk = part

    if current_chunk:
        chunks.append(current_chunk)

    return [
        chunk for chunk in chunks
        if chunk.strip()
    ]


# =====================================================
# 5. SERVIÇO DE TRADUÇÃO
# =====================================================

def translate_text(text: str) -> str:

    """
    Traduz textos do inglês para português brasileiro.

    Controla o tamanho do documento antes de realizar
    qualquer chamada à API.
    """

    # 1. Validar texto vazio.

    if not text or not text.strip():

        raise ValueError(
            "O texto não pode estar vazio."
        )

    # 2. Validar quantidade de caracteres.

    character_count = len(text)

    if character_count > MAX_TRANSLATION_CHARS:

        raise ValueError(
            f"O documento possui {character_count} caracteres. "
            f"O limite permitido é de "
            f"{MAX_TRANSLATION_CHARS} caracteres."
        )

    # 3. Dividir texto em chunks.

    chunks = split_text_into_chunks(text)

    # 4. Validar quantidade de chunks.

    if len(chunks) > MAX_TRANSLATION_CHUNKS:

        raise ValueError(
            f"O documento foi dividido em {len(chunks)} partes. "
            f"O limite permitido é de "
            f"{MAX_TRANSLATION_CHUNKS} partes."
        )

    # 5. Executar modo simulado, se ativado.

    if USE_MOCK_TRANSLATION:

        print("Modo de teste ativado: tradução simulada.")

        return (
            "[TRADUÇÃO SIMULADA PARA TESTES]\n\n"
            + text
        )

    # 6. Executar tradução real.

    translated_chunks = []

    for index, chunk in enumerate(chunks):

        print(
            f"Traduzindo parte {index + 1} "
            f"de {len(chunks)}..."
        )

        response = client.responses.create(
            model=MODEL,
            instructions=TRANSLATION_INSTRUCTIONS,
            input=chunk,
            max_output_tokens=MAX_OUTPUT_TOKENS
        )

        translated_text = response.output_text

        if not translated_text or not translated_text.strip():

            raise RuntimeError(
                f"A tradução da parte {index + 1} retornou vazia."
            )

        translated_chunks.append(translated_text)

        # Exibir consumo de tokens.

        if response.usage:

            print(
                f"Tokens de entrada: "
                f"{response.usage.input_tokens}"
            )

            print(
                f"Tokens de saída: "
                f"{response.usage.output_tokens}"
            )

    # 7. Reunir partes traduzidas.

    return "\n\n".join(translated_chunks)