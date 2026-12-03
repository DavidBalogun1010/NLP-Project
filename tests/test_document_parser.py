from io import BytesIO
from zipfile import ZIP_DEFLATED, ZipFile

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import SimpleTestCase, override_settings
from docx import Document
from pypdf import PdfReader, PdfWriter

from screening.document_parser import DocumentParseError, extract_document_text


def make_pdf(text="Synthetic candidate with Python experience."):
    escaped_text = text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
    stream = f"BT /F1 12 Tf 72 720 Td ({escaped_text}) Tj ET".encode("ascii")
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 5 0 R >> >> /Contents 4 0 R >>",
        b"<< /Length " + str(len(stream)).encode("ascii") + b" >>\nstream\n" + stream + b"\nendstream",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]
    content = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for index, object_data in enumerate(objects, start=1):
        offsets.append(len(content))
        content.extend(f"{index} 0 obj\n".encode("ascii"))
        content.extend(object_data)
        content.extend(b"\nendobj\n")
    xref_offset = len(content)
    content.extend(f"xref\n0 {len(offsets)}\n".encode("ascii"))
    content.extend(b"0000000000 65535 f \n")
    for offset in offsets[1:]:
        content.extend(f"{offset:010d} 00000 n \n".encode("ascii"))
    content.extend(
        f"trailer\n<< /Size {len(offsets)} /Root 1 0 R >>\nstartxref\n{xref_offset}\n%%EOF".encode("ascii")
    )
    return SimpleUploadedFile("synthetic.pdf", bytes(content))


def make_docx(paragraphs=("Synthetic candidate", "Microsoft Excel experience")):
    document = Document()
    for paragraph in paragraphs:
        document.add_paragraph(paragraph)
    buffer = BytesIO()
    document.save(buffer)
    return SimpleUploadedFile("synthetic.docx", buffer.getvalue())


class DocumentParserTests(SimpleTestCase):
    def test_extracts_text_from_pdf(self):
        uploaded_file = make_pdf()

        text = extract_document_text(uploaded_file.name, uploaded_file)

        self.assertIn("Synthetic candidate with Python experience.", text)

    def test_extracts_docx_paragraphs_and_table_content(self):
        document = Document()
        document.add_paragraph("Synthetic candidate")
        table = document.add_table(rows=1, cols=2)
        table.cell(0, 0).text = "Data analysis"
        table.cell(0, 1).text = "Python"
        buffer = BytesIO()
        document.save(buffer)
        uploaded_file = SimpleUploadedFile("synthetic.docx", buffer.getvalue())

        text = extract_document_text(uploaded_file.name, uploaded_file)

        self.assertIn("Synthetic candidate", text)
        self.assertIn("Data analysis | Python", text)

    def test_rejects_empty_and_scanned_pdf(self):
        empty = SimpleUploadedFile("empty.pdf", b"")
        scanned = make_pdf(text="")

        with self.assertRaisesMessage(DocumentParseError, "empty"):
            extract_document_text(empty.name, empty)
        with self.assertRaisesMessage(DocumentParseError, "Scanned PDFs require OCR"):
            extract_document_text(scanned.name, scanned)

    def test_rejects_encrypted_pdf(self):
        writer = PdfWriter()
        writer.append_pages_from_reader(PdfReader(BytesIO(make_pdf().read())))
        writer.encrypt("synthetic-test-password")
        encrypted = BytesIO()
        writer.write(encrypted)
        uploaded_file = SimpleUploadedFile("encrypted.pdf", encrypted.getvalue())

        with self.assertRaisesMessage(DocumentParseError, "Encrypted PDFs"):
            extract_document_text(uploaded_file.name, uploaded_file)

    def test_rejects_malformed_and_unsupported_documents(self):
        malformed = SimpleUploadedFile("bad.pdf", b"%PDF-not-valid\n%%EOF")
        unsupported = SimpleUploadedFile("resume.txt", b"not a supported document")

        with self.assertRaises(DocumentParseError):
            extract_document_text(malformed.name, malformed)
        with self.assertRaisesMessage(DocumentParseError, "Only PDF and DOCX"):
            extract_document_text(unsupported.name, unsupported)

    def test_rejects_malformed_and_empty_docx(self):
        malformed = SimpleUploadedFile("bad.docx", b"not a zip")
        empty = make_docx(paragraphs=())

        with self.assertRaisesMessage(DocumentParseError, "malformed or encrypted"):
            extract_document_text(malformed.name, malformed)
        with self.assertRaisesMessage(DocumentParseError, "No extractable text"):
            extract_document_text(empty.name, empty)

    @override_settings(MAX_RESUME_SIZE_BYTES=10)
    def test_rejects_oversized_document(self):
        uploaded_file = make_pdf()

        with self.assertRaisesMessage(DocumentParseError, "5 MB limit"):
            extract_document_text(uploaded_file.name, uploaded_file)


class TextPreprocessingTests(SimpleTestCase):
    def test_normalization_preserves_meaningful_technical_punctuation(self):
        from screening.preprocessing import normalize_for_matching

        normalized = normalize_for_matching(" C++   .NET  Power BI CI/CD  ")

        self.assertEqual(normalized, "c++ .net power bi ci/cd")