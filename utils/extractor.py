from pathlib import Path
import PyPDF2
import docx
import logging

log = logging.getLogger(__name__)

def extract_text(file_path: Path) -> str:
    ext = file_path.suffix.lower()
    try:
        if ext == ".pdf":
            with open(file_path, "rb") as f:
                reader = PyPDF2.PdfReader(f)
                return " ".join(p.extract_text() or "" for p in reader.pages)
        elif ext == ".docx":
            doc = docx.Document(file_path)
            return "\n".join(p.text for p in doc.paragraphs)
        elif ext in {".txt", ".md", ".py", ".js", ".java", ".html", ".csv", ".json"}:
            return file_path.read_text(encoding="utf-8", errors="ignore")
    except Exception as e:
        log.warning(f"Failed {file_path.name}: {e}")
    return ""