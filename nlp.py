import os
import pdfplumber
import docx


def extract_text(file):
    filename = getattr(file, "filename", None) or getattr(file, "name", None) or ""
    if not filename and isinstance(file, (str, os.PathLike)):
        filename = os.fspath(file)

    ext = os.path.splitext(str(filename))[1].lower()
    source = getattr(file, "stream", file)
    if hasattr(source, "seek"):
        source.seek(0)

    if ext == ".pdf":
        with pdfplumber.open(source) as pdf:
            pages = [page.extract_text() or "" for page in pdf.pages]
        return "\n".join(pages).strip()

    if ext == ".docx":
        document = docx.Document(source)
        paragraphs = [p.text for p in document.paragraphs if p.text]
        return "\n".join(paragraphs).strip()

    raise ValueError(f"Unsupported file type '{ext or 'unknown'}'. Only .pdf and .docx are supported.")
