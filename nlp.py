import os
import pdfplumber
import docx
import spacy

nlp = spacy.load("en_core_web_md")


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
        parts = [p.text for p in document.paragraphs if p.text]
        for table in document.tables:
            for row in table.rows:
                row_text = " ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
                if row_text:
                    parts.append(row_text)
        return "\n".join(parts).strip()

    raise ValueError(f"Unsupported file type '{ext or 'unknown'}'. Only .pdf and .docx are supported.")


def clean_text(text):
    if not text or not text.strip():
        return ""
    doc = nlp(text.lower())
    tokens = [
        token.lemma_.lower().strip()
        for token in doc
        if not token.is_stop
        and not token.is_punct
        and not token.is_space
        and not token.is_digit
        and not token.like_num
        and token.lemma_.strip()
    ]
    return " ".join(tokens)
