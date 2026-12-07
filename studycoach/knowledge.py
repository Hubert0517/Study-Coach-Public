"""Knowledge base loading, safe document parsing, and provenance-preserving chunking."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import hashlib
import re


MAX_UPLOAD_BYTES = 10 * 1024 * 1024
MAX_PDF_PAGES = 100


@dataclass(frozen=True)
class Passage:
    id: str
    source: str
    location: str
    topic: str
    heading: str
    text: str

    @property
    def citation(self) -> str:
        return f"{self.source} · {self.location}"


def _make_passage(source: str, location: str, topic: str, heading: str, text: str) -> Passage:
    signature = hashlib.sha1(f"{source}|{location}|{text}".encode("utf-8")).hexdigest()[:12]
    return Passage(signature, source, location, topic, heading, text.strip())


def split_text(text: str, chunk_size: int = 850, overlap: int = 110) -> list[str]:
    """Split long passages on word boundaries and preserve a little adjacent context."""
    text = re.sub(r"[ \t]+", " ", text.strip())
    if not text:
        return []
    if chunk_size <= overlap or overlap < 0:
        raise ValueError("chunk_size must be larger than overlap >= 0")
    result = []
    cursor = 0
    while cursor < len(text):
        end = min(cursor + chunk_size, len(text))
        if end < len(text):
            space = text.rfind(" ", cursor + chunk_size // 2, end)
            if space > cursor:
                end = space
        piece = text[cursor:end].strip()
        if piece:
            result.append(piece)
        if end >= len(text):
            break
        cursor = max(cursor + 1, end - overlap)
    return result


def parse_markdown(name: str, content: str) -> list[Passage]:
    """Keep headings as provenance instead of concatenating an entire file."""
    title = Path(name).stem.replace("_", " ").replace("-", " ")
    topic, heading = title, title
    sections: list[tuple[str, str, str]] = []
    buffer: list[str] = []

    def flush() -> None:
        if buffer:
            body = "\n".join(buffer).strip()
            if body:
                sections.append((topic, heading, body))
            buffer.clear()

    for line in content.splitlines():
        match = re.match(r"^(#{1,3})\s+(.+)$", line.strip())
        if match:
            flush()
            heading = match.group(2).strip()
            if len(match.group(1)) == 1:
                topic = heading
        else:
            buffer.append(line)
    flush()
    passages: list[Passage] = []
    for current_topic, section_title, body in sections:
        for part in split_text(body):
            passages.append(_make_passage(name, f"section: {section_title}", current_topic, section_title, part))
    return passages


def load_builtin(directory: Path) -> list[Passage]:
    passages = []
    for doc in sorted(directory.glob("*.md")):
        # Skip macOS AppleDouble (._*) and hidden dotfiles on external USB drives
        if doc.name.startswith("."):
            continue
        passages.extend(parse_markdown(doc.name, doc.read_text(encoding="utf-8-sig", errors="replace")))
    if not passages:
        raise FileNotFoundError(f"No .md files in {directory}")
    return passages


def parse_upload(filename: str, content: bytes) -> list[Passage]:
    """PDF/text uploads remain in memory; this function never writes a file to disk."""
    if not content:
        raise ValueError("This file is empty.")
    if len(content) > MAX_UPLOAD_BYTES:
        raise ValueError("The file exceeds the 10 MB limit.")
    filename = Path(filename).name
    ext = Path(filename).suffix.lower()
    if ext in {".txt", ".md"}:
        try:
            decoded = content.decode("utf-8-sig")
        except UnicodeDecodeError as e:
            raise ValueError("Text files must be UTF-8 encoded.") from e
        return parse_markdown(filename, decoded)
    if ext in {".docx", ".pptx"}:
        from io import BytesIO
        from zipfile import ZipFile, BadZipFile
        try:
            with ZipFile(BytesIO(content)) as archive:
                members = archive.infolist()
                if len(members) > 5000 or sum(m.file_size for m in members) > 50 * 1024 * 1024:
                    raise ValueError("The expanded Office document is too large.")
            topic = Path(filename).stem.replace("_", " ")
            sections = []
            if ext == ".docx":
                from docx import Document
                doc = Document(BytesIO(content))
                sections = [("document", "\n".join(p.text for p in doc.paragraphs))]
                for table in doc.tables:
                    sections.append(("table", "\n".join(" | ".join(c.text for c in row.cells) for row in table.rows)))
            else:
                from pptx import Presentation
                deck = Presentation(BytesIO(content))
                if len(deck.slides) > 100:
                    raise ValueError("The presentation exceeds the 100-slide limit.")
                for i, slide in enumerate(deck.slides, 1):
                    text = "\n".join(shape.text for shape in slide.shapes if shape.has_text_frame)
                    sections.append((f"slide {i}", text))
            passages = [_make_passage(filename, loc, topic, topic, chunk)
                        for loc, text in sections for chunk in split_text(text)]
            if not passages:
                raise ValueError("No selectable text detected in this Office document.")
            return passages
        except ValueError:
            raise
        except Exception as e:
            raise ValueError("Unable to read this Office document.") from e
    if ext == ".pdf":
        import fitz
        try:
            pdf = fitz.open(stream=content, filetype="pdf")
        except Exception as e:
            raise ValueError("Unable to read this PDF.") from e
        with pdf:
            if len(pdf) > MAX_PDF_PAGES:
                raise ValueError("The PDF exceeds the 100-page limit.")
            passages: list[Passage] = []
            topic = Path(filename).stem.replace("_", " ")
            for i, page in enumerate(pdf):
                content_text = page.get_text("text")
                for chunk in split_text(content_text):
                    passages.append(_make_passage(filename, f"page {i+1}", topic, topic, chunk))
        if not passages:
            raise ValueError("No selectable text detected. Scanned PDFs require OCR, which is not included.")
        return passages
    raise ValueError("Supported file types: PDF, Markdown, plain text, DOCX and PPTX.")
