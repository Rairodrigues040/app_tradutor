import re
import pymupdf


def extract_page_blocks(page):
    """
    Extrai os blocos de texto de uma página
    e suas respectivas coordenadas.
    """

    blocks = page.get_text("blocks")

    text_blocks = []

    for block in blocks:

        # Considera apenas blocos de texto.
        if block[6] != 0:
            continue

        text = block[4].strip()

        if not text:
            continue

        text_blocks.append({
            "x0": block[0],
            "y0": block[1],
            "x1": block[2],
            "y1": block[3],
            "text": text
        })

    return text_blocks


def organize_page_text(page):
    """
    Organiza o conteúdo de uma página,
    considerando documentos de uma ou duas colunas.
    """

    blocks = extract_page_blocks(page)

    if not blocks:
        return ""

    page_width = page.rect.width
    middle_x = page_width / 2

    # Identifica blocos que ocupam grande parte da página.
    full_width_blocks = [
        block for block in blocks
        if block["x1"] - block["x0"] > page_width * 0.70
    ]

    column_blocks = [
        block for block in blocks
        if block not in full_width_blocks
    ]

    left_column = [
        block for block in column_blocks
        if (block["x0"] + block["x1"]) / 2 < middle_x
    ]

    right_column = [
        block for block in column_blocks
        if (block["x0"] + block["x1"]) / 2 >= middle_x
    ]

    # Verifica se existem evidências de duas colunas.
    is_two_columns = (
        len(left_column) >= 2
        and len(right_column) >= 2
    )

    if not is_two_columns:

        # Documento de uma coluna:
        # organiza os blocos de cima para baixo.
        blocks.sort(
            key=lambda block: (block["y0"], block["x0"])
        )

        return "\n\n".join(
            block["text"] for block in blocks
        )

    # Documento de duas colunas:
    # organiza cada coluna separadamente.
    left_column.sort(
        key=lambda block: block["y0"]
    )

    right_column.sort(
        key=lambda block: block["y0"]
    )

    full_width_blocks.sort(
        key=lambda block: block["y0"]
    )

    # Combina o conteúdo das colunas.
    columns_text = (
        "\n\n".join(block["text"] for block in left_column)
        + "\n\n"
        + "\n\n".join(block["text"] for block in right_column)
    )

    # Mantém os blocos de largura total no resultado.
    full_width_text = "\n\n".join(
        block["text"] for block in full_width_blocks
    )

    return "\n\n".join(
        part for part in [full_width_text, columns_text] if part
    )


def clean_extracted_text(text: str) -> str:
    """
    Limpa o texto extraído do PDF,
    preservando a separação entre parágrafos.
    """

    # Remove espaços e tabulações repetidos.
    text = re.sub(r"[ \t]+", " ", text)

    # Remove espaços no início e no final das linhas.
    lines = [
        line.strip()
        for line in text.splitlines()
    ]

    text = "\n".join(lines)

    # Reduz o excesso de linhas vazias.
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


def extract_text_from_pdf(pdf_content: bytes) -> str:
    """
    Extrai o texto de todas as páginas do PDF,
    organiza os blocos e realiza a limpeza do conteúdo.
    """

    document = pymupdf.open(
        stream=pdf_content,
        filetype="pdf"
    )

    extracted_pages = []

    try:

        for page_number, page in enumerate(document, start=1):

            page_text = organize_page_text(page)

            if page_text:
                extracted_pages.append(
                    f"--- Página {page_number} ---\n\n{page_text}"
                )

    finally:
        document.close()

    # Reúne o conteúdo de todas as páginas.
    extracted_text = "\n\n".join(extracted_pages)

    # Realiza a limpeza final.
    return clean_extracted_text(extracted_text)