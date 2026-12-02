# LLM File Assistant

This project implements file-system tools and connects them to an LLM through OpenRouter's OpenAI-compatible function-calling API. The assistant can read PDF, TXT, and DOCX resumes, list files, search resume content, and create summary files.

## Project structure

```text
.
├── fs_tools.py                  # Core file-system tools
├── llm_file_assistant.py        # OpenRouter LLM tool-calling CLI
├── generate_sample_data.py      # Creates dummy PDF/TXT/DOCX resumes
├── make_demo_video.py           # Generates the terminal-style demo video
├── test_fs_tools.py             # Unit tests for the tools and write guardrail
├── demo_video.mp4               # Generated 2-minute demo artifact
├── demo_video_script.md         # Live screen-recording script
├── requirements.txt
├── .env.example
└── resumes/                     # Generated sample data
```

## Setup

Use Python 3.10 or newer.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Create a local environment file:

```bash
cp .env.example .env
```

Edit `.env` and set `OPENROUTER_API_KEY`. Do not commit the real key.

The default model is:

```text
openrouter/free
```

That is OpenRouter's free-model router. Free model availability and rate limits can change. If the router is unavailable, set another free tool-capable model in `.env`, for example:

```bash
OPENROUTER_MODEL=google/gemma-4-31b-it:free
```

or pass one directly:

```bash
python llm_file_assistant.py --model nvidia/nemotron-3.5-lightning:free "List the resumes"
```

## Generate sample data

```bash
python generate_sample_data.py
```

This creates eight dummy resumes in `resumes/` across PDF, TXT, and DOCX formats.

## Usage

Run a single query:

```bash
python llm_file_assistant.py "Read all resumes in the resumes folder"
```

```bash
python llm_file_assistant.py "Find resumes mentioning Python experience"
```

```bash
python llm_file_assistant.py "Create a summary file for resume_john_doe.pdf"
```

Start interactive mode:

```bash
python llm_file_assistant.py
```

Hide intermediate tool-call traces:

```bash
python llm_file_assistant.py --quiet "Find resumes mentioning Python experience"
```

When a query asks for a summary without specifying a destination, the assistant is instructed to write it to `summaries/<resume_stem>_summary.txt`.

As a deterministic safety guardrail, `write_file` is rejected unless the user's query explicitly asks to create, write, save, update, generate, or produce a file, summary, report, document, or output. Read-only prompts cannot accidentally modify files.

## Tool API

`fs_tools.py` exposes four functions:

- `read_file(filepath: str) -> dict`: reads PDF, TXT, or DOCX content and returns text plus metadata.
- `list_files(directory: str, extension: str = None) -> list`: lists direct child files and optional extension filtering.
- `write_file(filepath: str, content: str) -> dict`: writes UTF-8 content and creates missing directories.
- `search_in_file(filepath: str, keyword: str) -> dict`: performs case-insensitive search and returns matches with surrounding context.

Errors are returned as structured `success: false` responses rather than uncaught exceptions where practical.

## Verification

Run the unit tests:

```bash
pytest -q
```

You can also inspect a file directly:

```bash
python - <<'PY'
from pprint import pprint
from fs_tools import search_in_file
pprint(search_in_file('resumes/resume_john_doe.pdf', 'Python'))
PY
```

## Demo video

A 120-second terminal-style demo artifact is included:

```text
demo_video.mp4
```

Regenerate it after changing the project or dependencies:

```bash
python make_demo_video.py
```

The video shows sample-data generation, `list_files`, parallel `read_file` calls, repeated `search_in_file` calls, an explicit `write_file` operation, summary output, and the test result. It uses verified live command output but is rendered programmatically so no API key or unrelated screen content is captured.

If your instructor requires an actual screen recording, follow `demo_video_script.md`. Keep the terminal font large enough to read and avoid showing the contents of `.env` in the recording.
