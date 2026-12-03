from pathlib import Path
from zipfile import BadZipFile, ZipFile

from django.conf import settings
from django.core.exceptions import ValidationError


def validate_resume_upload(uploaded_file):
    """Validate allowed resume formats, size, and basic container structure."""
    extension = Path(uploaded_file.name).suffix.lower()
    if extension not in {".pdf", ".docx"}:
        raise ValidationError("Upload a PDF or DOCX resume.")

    if uploaded_file.size == 0:
        raise ValidationError("The uploaded file is empty.")
    if uploaded_file.size > settings.MAX_RESUME_SIZE_BYTES:
        raise ValidationError("The resume must be 5 MB or smaller.")

    try:
        uploaded_file.seek(0)
        if extension == ".pdf":
            header = uploaded_file.read(1024)
            uploaded_file.seek(max(0, uploaded_file.size - 2048))
            trailer = uploaded_file.read()
            if b"%PDF-" not in header or b"%%EOF" not in trailer:
                raise ValidationError("The PDF appears malformed or is not a PDF file.")
        else:
            uploaded_file.seek(0)
            with ZipFile(uploaded_file) as archive:
                names = set(archive.namelist())
                required_parts = {"[Content_Types].xml", "word/document.xml"}
                if not required_parts.issubset(names):
                    raise ValidationError("The DOCX file is missing required document parts.")
                if any(name.lower().endswith("vbaproject.bin") for name in names):
                    raise ValidationError("Macro-enabled documents are not accepted.")
    except BadZipFile as exc:
        raise ValidationError("The DOCX file appears malformed.") from exc
    finally:
        uploaded_file.seek(0)