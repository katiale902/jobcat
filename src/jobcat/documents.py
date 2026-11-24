"""Extract resume text from bounded local uploads without storing original files."""

import io
import zipfile
from pathlib import PurePath

from docx import Document
from docx.opc.exceptions import PackageNotFoundError
from pypdf import PdfReader
from pypdf.errors import PdfReadError

from .database import database
from .jobs import JobcatError

MAX_UPLOAD = 5 * 1024 * 1024
MAX_EXTRACTED = 1024 * 1024
MAX_ARCHIVE_EXPANSION = 20 * 1024 * 1024


def extract_resume(filename: str, data: bytes) -> str:
    if not data or len(data) > MAX_UPLOAD:
        raise JobcatError("Resume must be nonempty and no larger than 5 MiB.")
    suffix = PurePath(filename).suffix.lower()
    try:
        if suffix == ".txt":
            text = data.decode("utf-8")
        elif suffix == ".pdf":
            if not data.startswith(b"%PDF-"):
                raise JobcatError("The PDF file header is invalid.")
            reader = PdfReader(io.BytesIO(data), strict=True)
            if reader.is_encrypted:
                raise JobcatError("Encrypted PDF resumes are not supported.")
            if len(reader.pages) > 50:
                raise JobcatError("PDF resumes may contain at most 50 pages.")
            text = "\n".join(page.extract_text() or "" for page in reader.pages)
        elif suffix == ".docx":
            with zipfile.ZipFile(io.BytesIO(data)) as archive:
                files = archive.infolist()
                if len(files) > 1000 or sum(f.file_size for f in files) > MAX_ARCHIVE_EXPANSION:
                    raise JobcatError("DOCX archive expands beyond the safety limit.")
            doc = Document(io.BytesIO(data))
            text = "\n".join(p.text for p in doc.paragraphs)
            for table in doc.tables:
                text += "\n" + "\n".join(
                    " | ".join(cell.text for cell in row.cells) for row in table.rows
                )
        else:
            raise JobcatError("Upload a PDF, DOCX, or UTF-8 plain text resume.")
    except (UnicodeDecodeError, PdfReadError, zipfile.BadZipFile, PackageNotFoundError, ValueError, KeyError) as exc:
        raise JobcatError("Unable to read this resume; check that it is a valid, unencrypted file.") from exc
    if not text.strip():
        raise JobcatError("No text could be extracted. Scanned PDFs require OCR before import.")
    if len(text.encode("utf-8")) > MAX_EXTRACTED:
        raise JobcatError("Extracted resume text exceeds 1 MiB.")
    return text


def save_resume(filename: str, data: bytes) -> int:
    text = extract_resume(filename, data)
    name = PurePath(filename.replace("\\", "/")).name[:255]
    with database() as conn:
        cursor = conn.execute(
            "INSERT INTO resumes (name, content) VALUES (?, ?)", (name, text)
        )
        return int(cursor.lastrowid)
