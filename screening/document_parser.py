from io import BytesIO
from pathlib import Path
from zipfile import BadZipFile, ZipFile

from docx import Document
from django.conf import settings
from pypdf import PdfReader


class DocumentParseError(ValueError):
    """A safe, user-displayable document parsing error."""


def extract_document_text(file_name, file_object):
    """Extract text from a text-based PDF or DOCX without retaining it."""
    extension = Path(file_name).suffix.lower()
    if extension not in {".pdf", ".docx"}:
        raise DocumentParseError("Only PDF and DOCX documents are supported.")

    file_object.seek(0)
    content = file_object.read()
    file_object.seek(0)
    if not content:
        raise DocumentParseError("The document is empty.")
    if len(content) > settings.MAX_RESUME_SIZE_BYTES:
        raise DocumentParseError("The document exceeds the 5 MB limit.")

    if extension == ".pdf":
        return _extract_pdf_text(content)
    return _extract_docx_text(content)


def _extract_pdf_text(content):
    if b"%PDF-" not in content[:1024] or b"%%EOF" not in content[-2048:]:
        raise DocumentParseError("The PDF appears malformed or is not a PDF file.")

    try:
        document = PdfReader(BytesIO(content), strict=True)
        if document.is_encrypted:
            raise DocumentParseError("Encrypted PDFs are not supported.")
        text = "\n\n".join(
            page.extract_text() or ""
            for page in document.pages
        ).strip()
    except DocumentParseError:
        raise
    except Exception as exc:
        raise DocumentParseError("The PDF could not be opened.") from exc

    if not text:
        raise DocumentParseError(
            "No extractable text was found. Scanned PDFs require OCR, which is not supported."
        )
    return text


def _extract_docx_text(content):
    try:
        with ZipFile(BytesIO(content)) as archive:
            names = set(archive.namelist())
            required_parts = {"[Content_Types].xml", "word/document.xml"}
            if not required_parts.issubset(names):
                raise DocumentParseError("The DOCX is missing required document parts.")
            if any(name.lower().endswith("vbaproject.bin") for name in names):
                raise DocumentParseError("Macro-enabled documents are not supported.")
    except BadZipFile as exc:
        raise DocumentParseError("The DOCX file is malformed or encrypted.") from exc

    try:
        document = Document(BytesIO(content))
    except Exception as exc:
        raise DocumentParseError("The DOCX document could not be opened.") from exc

    paragraphs = [paragraph.text.strip() for paragraph in document.paragraphs]
    table_rows = [
        " | ".join(cell.text.strip() for cell in row.cells)
        for table in document.tables
        for row in table.rows
    ]
    text = "\n\n".join(value for value in paragraphs + table_rows if value).strip()
    if not text:
        raise DocumentParseError("No extractable text was found in the DOCX.")
    return text