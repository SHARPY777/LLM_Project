"""File-system tools for reading, listing, writing, and searching resume files.

The functions in this module intentionally return JSON-serializable dictionaries or
lists so they can be used directly as LLM tool results.
"""

from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SUPPORTED_EXTENSIONS = {".pdf", ".txt", ".docx"}
CONTEXT_CHARACTERS = 160


def _iso_timestamp(timestamp: float) -> str:
    return datetime.fromtimestamp(timestamp, tz=timezone.utc).isoformat()


def _file_metadata(path: Path, extra: dict[str, Any] | None = None) -> dict[str, Any]:
    stat = path.stat()
    created_timestamp = getattr(stat, "st_birthtime", stat.st_ctime)
    metadata: dict[str, Any] = {
        "name": path.name,
        "path": str(path),
        "extension": path.suffix.lower(),
        "size_bytes": stat.st_size,
        "modified_at": _iso_timestamp(stat.st_mtime),
        "created_at": _iso_timestamp(created_timestamp),
    }
    if extra:
        metadata.update(extra)
    return metadata


def _read_error(filepath: str, message: str) -> dict[str, Any]:
    return {
        "success": False,
        "filepath": filepath,
        "content": "",
        "metadata": {},
        "error": message,
    }


def _read_txt(path: Path) -> str:
    data = path.read_bytes()
    for encoding in ("utf-8-sig", "utf-8", "latin-1"):
        try:
            return data.decode(encoding)
        except UnicodeDecodeError:
            continue
    raise ValueError("Unable to decode the text file")


def _read_pdf(path: Path) -> tuple[str, dict[str, Any]]:
    try:
        from pypdf import PdfReader
    except ImportError as exc:
        raise RuntimeError("PDF support requires the pypdf package") from exc

    reader = PdfReader(str(path))
    if reader.is_encrypted:
        try:
            reader.decrypt("")
        except Exception as exc:
            raise ValueError("The PDF is encrypted and could not be opened") from exc

    pages = []
    for page_number, page in enumerate(reader.pages, start=1):
        try:
            pages.append(page.extract_text() or "")
        except Exception as exc:
            raise ValueError(f"Unable to extract text from PDF page {page_number}") from exc

    return "\n".join(pages).strip(), {"page_count": len(reader.pages)}


def _read_docx(path: Path) -> tuple[str, dict[str, Any]]:
    try:
        from docx import Document
    except ImportError as exc:
        raise RuntimeError("DOCX support requires the python-docx package") from exc

    document = Document(str(path))
    parts = [paragraph.text for paragraph in document.paragraphs if paragraph.text.strip()]

    for table in document.tables:
        for row in table.rows:
            cells = [cell.text.strip() for cell in row.cells if cell.text.strip()]
            if cells:
                parts.append(" | ".join(cells))

    metadata = {
        "paragraph_count": len(document.paragraphs),
        "table_count": len(document.tables),
    }
    return "\n".join(parts).strip(), metadata


def read_file(filepath: str) -> dict:
    """Read a PDF, TXT, or DOCX file and return its text plus metadata.

    Args:
        filepath: Path to the file to read.

    Returns:
        A dictionary containing success, filepath, content, metadata, and error.
    """
    try:
        path = Path(filepath).expanduser().resolve()
    except (TypeError, OSError) as exc:
        return _read_error(str(filepath), f"Invalid file path: {exc}")

    if not path.exists():
        return _read_error(str(path), "File not found")
    if not path.is_file():
        return _read_error(str(path), "Path is not a file")

    extension = path.suffix.lower()
    if extension not in SUPPORTED_EXTENSIONS:
        supported = ", ".join(sorted(SUPPORTED_EXTENSIONS))
        return _read_error(str(path), f"Unsupported file type '{extension}'. Supported types: {supported}")

    try:
        format_metadata: dict[str, Any] = {}
        if extension == ".txt":
            content = _read_txt(path)
        elif extension == ".pdf":
            content, format_metadata = _read_pdf(path)
        else:
            content, format_metadata = _read_docx(path)

        format_metadata.update(
            {
                "character_count": len(content),
                "word_count": len(content.split()),
                "line_count": len(content.splitlines()),
            }
        )
        return {
            "success": True,
            "filepath": str(path),
            "content": content,
            "metadata": _file_metadata(path, format_metadata),
            "error": None,
        }
    except (OSError, ValueError, RuntimeError) as exc:
        return _read_error(str(path), str(exc))
    except Exception as exc:  # Defensive boundary for third-party parsers.
        return _read_error(str(path), f"Unable to read file: {exc}")


def list_files(directory: str, extension: str = None) -> list:
    """List files directly inside a directory, optionally filtered by extension.

    Args:
        directory: Directory to inspect.
        extension: Optional extension filter such as '.pdf' or 'pdf'.

    Returns:
        A list of file metadata dictionaries. Returns an empty list when the
        directory does not exist or cannot be read.
    """
    try:
        path = Path(directory).expanduser().resolve()
        if not path.is_dir():
            return []

        normalized_extension = None
        if extension:
            normalized_extension = extension.lower()
            if not normalized_extension.startswith("."):
                normalized_extension = f".{normalized_extension}"

        files = []
        for item in path.iterdir():
            if not item.is_file():
                continue
            if normalized_extension and item.suffix.lower() != normalized_extension:
                continue
            try:
                files.append(_file_metadata(item.resolve()))
            except OSError:
                continue
        return sorted(files, key=lambda file: file["name"].lower())
    except (TypeError, OSError):
        return []


def write_file(filepath: str, content: str) -> dict:
    """Write text content to a file, creating parent directories when needed.

    Existing files are overwritten. Content is written as UTF-8 text.
    """
    if not isinstance(content, str):
        return {
            "success": False,
            "filepath": str(filepath),
            "bytes_written": 0,
            "error": "Content must be a string",
        }

    try:
        path = Path(filepath).expanduser().resolve()
        missing_parents = [parent for parent in reversed(path.parents) if not parent.exists()]
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        encoded_length = len(content.encode("utf-8"))
        return {
            "success": True,
            "filepath": str(path),
            "bytes_written": encoded_length,
            "created_directories": [str(parent) for parent in missing_parents],
            "metadata": _file_metadata(path),
            "error": None,
        }
    except (TypeError, OSError) as exc:
        return {
            "success": False,
            "filepath": str(filepath),
            "bytes_written": 0,
            "error": str(exc),
        }


def search_in_file(filepath: str, keyword: str) -> dict:
    """Search a file case-insensitively and return matches with context."""
    if not isinstance(keyword, str) or not keyword.strip():
        return {
            "success": False,
            "filepath": filepath,
            "keyword": keyword,
            "match_count": 0,
            "matches": [],
            "error": "Keyword must be a non-empty string",
        }

    file_result = read_file(filepath)
    if not file_result["success"]:
        return {
            "success": False,
            "filepath": file_result["filepath"],
            "keyword": keyword,
            "match_count": 0,
            "matches": [],
            "error": file_result["error"],
        }

    content = file_result["content"]
    searchable_content = content.lower()
    searchable_keyword = keyword.lower()
    matches = []
    position = 0

    while True:
        start = searchable_content.find(searchable_keyword, position)
        if start == -1:
            break
        end = start + len(keyword)
        context_start = max(0, start - CONTEXT_CHARACTERS)
        context_end = min(len(content), end + CONTEXT_CHARACTERS)
        matches.append(
            {
                "index": len(matches),
                "start": start,
                "end": end,
                "line_number": content.count("\n", 0, start) + 1,
                "match": content[start:end],
                "context": content[context_start:context_end].strip(),
            }
        )
        position = end

    return {
        "success": True,
        "filepath": file_result["filepath"],
        "keyword": keyword,
        "match_count": len(matches),
        "matches": matches,
        "error": None,
    }
