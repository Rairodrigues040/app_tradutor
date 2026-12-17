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


def generate_pdf(translated_text: str) -> bytes:

    # Cria um arquivo PDF em memória
    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=2 * cm,
        leftMargin=2 * cm,
        topMargin=2 * cm,
        bottomMargin=2 * cm
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "CustomTitle",
        parent=styles["Title"],
        fontSize=18,
        textColor=colors.HexColor("#1D5B0B"),
        alignment=TA_CENTER,
        spaceAfter=20
    )

    body_style = ParagraphStyle(
        "CustomBody",
        parent=styles["BodyText"],
        fontSize=10,
        leading=15,
        alignment=TA_JUSTIFY,
        spaceAfter=10
    )

    # Define os elementos do documento
    content = []

    content.append(
        Paragraph("PDF Translator", title_style)
    )

    content.append(
        Paragraph("Documento traduzido para português", styles["Heading2"])
    )

    content.append(Spacer(1, 20))

    # Divide o texto em parágrafos
    paragraphs = translated_text.split("\n")

    for paragraph in paragraphs:

        if paragraph.strip():

            safe_text = escape(paragraph)

            content.append(
                Paragraph(safe_text, body_style)
            )

    # Gera o PDF
    document.build(content)

    # Retorna o conteúdo do PDF em bytes
    pdf_bytes = buffer.getvalue()

    buffer.close()

    return pdf_bytes