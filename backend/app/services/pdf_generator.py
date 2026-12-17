from io import BytesIO
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer
)


# =====================================================
# 1. GERAÇÃO DO PDF
# =====================================================

def generate_pdf(translated_text: str) -> bytes:

    """
    Gera um documento PDF com o texto traduzido.

    O arquivo é produzido em memória e retornado
    em formato de bytes para a API.
    """

    # 1. Criar arquivo em memória.

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=2 * cm,
        leftMargin=2 * cm,
        topMargin=2 * cm,
        bottomMargin=2 * cm
    )

    # 2. Configurar estilos.

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "CustomTitle",
        parent=styles["Title"],
        fontSize=18,
        textColor=colors.HexColor("#1D5B0B"),
        alignment=TA_CENTER,
        spaceAfter=20
    )

    subtitle_style = ParagraphStyle(
        "CustomSubtitle",
        parent=styles["Heading2"],
        fontSize=12,
        alignment=TA_CENTER,
        spaceAfter=15
    )

    body_style = ParagraphStyle(
        "CustomBody",
        parent=styles["BodyText"],
        fontSize=10,
        leading=15,
        alignment=TA_JUSTIFY,
        spaceAfter=10
    )

    # 3. Definir elementos do documento.

    content = []

    content.append(
        Paragraph("PDF Translator", title_style)
    )

    content.append(
        Paragraph(
            "Documento traduzido para português",
            subtitle_style
        )
    )

    content.append(
        Spacer(1, 20)
    )

    # 4. Separar os parágrafos.

    paragraphs = translated_text.split("\n\n")

    for paragraph in paragraphs:

        if paragraph.strip():

            # Escapar caracteres especiais.

            safe_text = escape(paragraph.strip())

            # Preservar quebras de linha internas.

            safe_text = safe_text.replace("\n", "<br/>")

            content.append(
                Paragraph(
                    safe_text,
                    body_style
                )
            )

    # 5. Gerar documento.

    document.build(content)

    # 6. Recuperar conteúdo em bytes.

    pdf_bytes = buffer.getvalue()

    buffer.close()

    return pdf_bytes