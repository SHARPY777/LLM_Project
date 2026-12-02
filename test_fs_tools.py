import json
from pathlib import Path

from docx import Document
from reportlab.pdfgen import canvas

from fs_tools import list_files, read_file, search_in_file, write_file
from llm_file_assistant import execute_tool, user_requested_write


def test_write_read_and_search_txt(tmp_path: Path):
    target = tmp_path / "nested" / "resume.txt"
    write_result = write_file(str(target), "Python developer\nBuilt Django APIs.")
    assert write_result["success"] is True
    assert target.exists()

    read_result = read_file(str(target))
    assert read_result["success"] is True
    assert "Python developer" in read_result["content"]
    assert read_result["metadata"]["extension"] == ".txt"

    search_result = search_in_file(str(target), "python")
    assert search_result["success"] is True
    assert search_result["match_count"] == 1
    assert "Python developer" in search_result["matches"][0]["context"]


def test_list_files_filters_by_extension(tmp_path: Path):
    (tmp_path / "one.txt").write_text("one", encoding="utf-8")
    (tmp_path / "two.pdf").write_bytes(b"not a real pdf")
    (tmp_path / "notes").mkdir()

    all_files = list_files(str(tmp_path))
    assert {item["name"] for item in all_files} == {"one.txt", "two.pdf"}

    txt_files = list_files(str(tmp_path), "txt")
    assert [item["name"] for item in txt_files] == ["one.txt"]


def test_read_pdf(tmp_path: Path):
    target = tmp_path / "sample.pdf"
    pdf = canvas.Canvas(str(target))
    pdf.drawString(72, 720, "Python automation experience")
    pdf.save()

    result = read_file(str(target))
    assert result["success"] is True
    assert "Python automation experience" in result["content"]
    assert result["metadata"]["page_count"] == 1


def test_read_docx(tmp_path: Path):
    target = tmp_path / "sample.docx"
    document = Document()
    document.add_paragraph("Data engineer with SQL and Python")
    document.save(str(target))

    result = read_file(str(target))
    assert result["success"] is True
    assert "SQL and Python" in result["content"]
    assert result["metadata"]["paragraph_count"] == 1


def test_errors_are_structured(tmp_path: Path):
    missing = read_file(str(tmp_path / "missing.txt"))
    assert missing["success"] is False
    assert missing["error"] == "File not found"

    unsupported = tmp_path / "image.jpg"
    unsupported.write_text("not supported", encoding="utf-8")
    unsupported_result = read_file(str(unsupported))
    assert unsupported_result["success"] is False
    assert "Unsupported file type" in unsupported_result["error"]

    bad_search = search_in_file(str(unsupported), "")
    assert bad_search["success"] is False
    assert bad_search["match_count"] == 0


def test_invalid_directory_returns_empty_list(tmp_path: Path):
    assert list_files(str(tmp_path / "missing")) == []


def test_write_tool_requires_explicit_user_intent(tmp_path: Path):
    target = tmp_path / "summary.txt"
    arguments = json.dumps({"filepath": str(target), "content": "summary"})

    denied = json.loads(execute_tool("write_file", arguments, allow_write=False))
    assert denied["success"] is False
    assert "not explicitly requested" in denied["error"]
    assert not target.exists()

    allowed = json.loads(execute_tool("write_file", arguments, allow_write=True))
    assert allowed["success"] is True
    assert target.read_text(encoding="utf-8") == "summary"


def test_write_intent_detection():
    assert user_requested_write("Create a summary file for resume_john_doe.pdf") is True
    assert user_requested_write("Save the report output") is True
    assert user_requested_write("Read all resumes in the resumes folder") is False
    assert user_requested_write("Find resumes mentioning Python") is False
