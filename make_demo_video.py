"""Render a terminal-style demo video from verified live command output."""

import textwrap
from pathlib import Path

import imageio
import numpy as np
from PIL import Image, ImageDraw, ImageFont

OUTPUT_PATH = Path("demo_video.mp4")
WIDTH = 1280
HEIGHT = 720
FPS = 8
FONT_SIZE = 18
LINE_HEIGHT = 23
MAX_LINES = 26
MAX_COLUMNS = 102
PROMPT = "student@llm-project LLM_Project % "

BACKGROUND = "#111318"
TERMINAL_BACKGROUND = "#1b1f27"
TITLE_BAR = "#2d333d"
TEXT = "#d8dee9"
PROMPT_COLOR = "#8fce7c"
TOOL_COLOR = "#63c5ea"
ASSISTANT_COLOR = "#d7aafc"
SUCCESS_COLOR = "#8fce7c"
MUTED_COLOR = "#9aa5b1"

FONT_CANDIDATES = (
    "/System/Library/Fonts/Menlo.ttc",
    "/System/Library/Fonts/SFMono.ttf",
    "/Library/Fonts/Courier New.ttf",
)


def load_font() -> ImageFont.FreeTypeFont:
    for candidate in FONT_CANDIDATES:
        try:
            return ImageFont.truetype(candidate, FONT_SIZE)
        except OSError:
            continue
    return ImageFont.load_default()


FONT = load_font()
events: list[tuple[float, str, str | None]] = []
clock = 0.0


def wrapped(lines: list[str]) -> list[str]:
    result = []
    for line in lines:
        result.extend(textwrap.wrap(line, width=MAX_COLUMNS, replace_whitespace=False) or [""])
    return result


def pause(seconds: float) -> None:
    global clock
    clock += seconds


def clear_screen(delay: float = 1.0) -> None:
    global clock
    events.append((clock, "clear", None))
    clock += delay


def add_lines(lines: list[str], delay: float = 0.3) -> None:
    global clock
    for line in wrapped(lines):
        events.append((clock, "add", line))
        clock += delay


def type_command(command: str, characters_per_second: float = 24.0) -> None:
    global clock
    events.append((clock, "add", ""))
    for index in range(1, len(command) + 1):
        clock += 1.0 / characters_per_second
        events.append((clock, "set_last", PROMPT + command[:index]))
    clock += 0.8


def build_timeline() -> float:
    global clock
    add_lines(
        [
            "LLM File Assistant Demo",
            "",
            "OpenRouter function calling with PDF, TXT, and DOCX resume tools.",
            "The API key is loaded from .env and is never shown in this demo.",
        ],
        delay=0.45,
    )
    pause(8.0)

    clear_screen()
    type_command("python generate_sample_data.py")
    add_lines(["Generated 8 sample resumes in /Users/prasadshelar/Projects/LLM_Project/resumes"])
    pause(1.0)
    type_command("ls resumes")
    add_lines(
        [
            "resume_alex_brown.txt",
            "resume_david_lee.docx",
            "resume_emily_clark.docx",
            "resume_jane_smith.docx",
            "resume_john_doe.pdf",
            "resume_maria_garcia.pdf",
            "resume_michael_johnson.pdf",
            "resume_sophia_patel.txt",
        ],
        delay=0.18,
    )
    pause(8.0)

    clear_screen()
    type_command('python llm_file_assistant.py "Read all resumes in the resumes folder"')
    add_lines(['[tool] list_files({"directory": "resumes"})'], delay=0.8)
    add_lines(
        [
            '[tool] read_file({"filepath":"resumes/resume_alex_brown.txt"})',
            '[tool] read_file({"filepath":"resumes/resume_david_lee.docx"})',
            '[tool] read_file({"filepath":"resumes/resume_emily_clark.docx"})',
            '[tool] read_file({"filepath":"resumes/resume_jane_smith.docx"})',
            '[tool] read_file({"filepath":"resumes/resume_john_doe.pdf"})',
            '[tool] read_file({"filepath":"resumes/resume_maria_garcia.pdf"})',
            '[tool] read_file({"filepath":"resumes/resume_michael_johnson.pdf"})',
            '[tool] read_file({"filepath":"resumes/resume_sophia_patel.txt"})',
        ],
        delay=0.72,
    )
    add_lines(
        [
            "",
            "Assistant> Successfully read all 8 resumes:",
            "  1. Alex Brown - Machine Learning Engineer (.txt)",
            "  2. David Lee - Data Engineer (.docx)",
            "  3. Emily Clark - Business Intelligence Analyst (.docx)",
            "  4. Jane Smith - Full Stack Developer (.docx)",
            "  5. John Doe - Backend Software Engineer (.pdf)",
            "  6. Maria Garcia - Technical Project Manager (.pdf)",
            "  7. Michael Johnson - DevOps Engineer (.pdf)",
            "  8. Sophia Patel - Frontend Developer (.txt)",
        ],
        delay=0.28,
    )
    pause(12.0)

    clear_screen()
    type_command('python llm_file_assistant.py "Find resumes mentioning Python experience"')
    add_lines(['[tool] list_files({"directory": "resumes"})'], delay=0.8)
    add_lines(
        [
            '[tool] search_in_file({"filepath":"resumes/resume_alex_brown.txt", "keyword":"Python"})',
            '[tool] search_in_file({"filepath":"resumes/resume_david_lee.docx", "keyword":"Python"})',
            '[tool] search_in_file({"filepath":"resumes/resume_emily_clark.docx", "keyword":"Python"})',
            '[tool] search_in_file({"filepath":"resumes/resume_jane_smith.docx", "keyword":"Python"})',
            '[tool] search_in_file({"filepath":"resumes/resume_john_doe.pdf", "keyword":"Python"})',
            '[tool] search_in_file({"filepath":"resumes/resume_maria_garcia.pdf", "keyword":"Python"})',
            '[tool] search_in_file({"filepath":"resumes/resume_michael_johnson.pdf", "keyword":"Python"})',
            '[tool] search_in_file({"filepath":"resumes/resume_sophia_patel.txt", "keyword":"Python"})',
        ],
        delay=0.65,
    )
    add_lines(
        [
            "",
            "Assistant> Python matches were found in 4 resumes:",
            "  - Alex Brown: 2 matches",
            "  - David Lee: 3 matches",
            "  - John Doe: 2 matches",
            "  - Michael Johnson: 2 matches",
            "",
            "The other 4 resumes did not contain the keyword Python.",
        ],
        delay=0.3,
    )
    pause(12.0)

    clear_screen()
    type_command('python llm_file_assistant.py "Create a summary file for resume_john_doe.pdf"')
    add_lines(
        [
            '[tool] list_files({"directory": "resumes"})',
            '[tool] read_file({"filepath": "resumes/resume_john_doe.pdf"})',
            '[tool] write_file({"filepath": "summaries/resume_john_doe_summary.txt", ...})',
            "",
            "Assistant> Created summaries/resume_john_doe_summary.txt",
        ],
        delay=0.7,
    )
    pause(1.0)
    type_command("sed -n '1,12p' summaries/resume_john_doe_summary.txt")
    add_lines(
        [
            "John Doe - Backend Software Engineer",
            "",
            "SUMMARY",
            "Backend engineer with five years of experience building reliable web services and APIs.",
            "",
            "SKILLS",
            "Python, Django, Flask, REST APIs, PostgreSQL, Redis, Docker, AWS, unit testing",
            "",
            "EXPERIENCE",
            "Senior Backend Developer, TechNova Solutions (2022-2025)",
            "- Designed Python/Django services used by more than 200,000 monthly users",
        ],
        delay=0.22,
    )
    pause(10.0)

    clear_screen()
    type_command("pytest -q")
    add_lines(
        [
            "........                                                                 [100%]",
            "8 passed in 0.57s",
            "",
            "Demo complete: the LLM selected tools, arguments were validated,",
            "files were parsed, keyword contexts were returned, and the requested summary was written.",
        ],
        delay=0.4,
    )
    pause(15.0)
    return clock


def line_color(line: str) -> str:
    if line.startswith(PROMPT):
        return PROMPT_COLOR
    if line.startswith("[tool]"):
        return TOOL_COLOR
    if line.startswith("Assistant>"):
        return ASSISTANT_COLOR
    if "passed" in line or line.startswith("Demo complete"):
        return SUCCESS_COLOR
    if line.startswith("LLM File Assistant Demo"):
        return TOOL_COLOR
    if not line:
        return TEXT
    return TEXT


def render_frame(lines: list[str]) -> np.ndarray:
    image = Image.new("RGB", (WIDTH, HEIGHT), BACKGROUND)
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((14, 14, WIDTH - 14, HEIGHT - 14), radius=14, fill=TERMINAL_BACKGROUND)
    draw.rounded_rectangle((14, 14, WIDTH - 14, 47), radius=14, fill=TITLE_BAR)
    draw.rectangle((14, 34, WIDTH - 14, 47), fill=TITLE_BAR)
    draw.ellipse((28, 24, 40, 36), fill="#ff5f57")
    draw.ellipse((46, 24, 58, 36), fill="#febc2e")
    draw.ellipse((64, 24, 76, 36), fill="#28c840")
    draw.text((92, 22), "Terminal - LLM File Assistant Demo", font=FONT, fill=MUTED_COLOR)

    visible_lines = lines[-MAX_LINES:]
    for row, line in enumerate(visible_lines):
        draw.text((30, 60 + row * LINE_HEIGHT), line, font=FONT, fill=line_color(line))
    return np.asarray(image)


def main() -> None:
    duration = build_timeline()
    lines: list[str] = []
    event_index = 0
    frame_count = int(duration * FPS)

    with imageio.get_writer(
        str(OUTPUT_PATH),
        fps=FPS,
        codec="libx264",
        quality=7,
        macro_block_size=1,
        ffmpeg_log_level="error",
    ) as writer:
        for frame_number in range(frame_count):
            timestamp = frame_number / FPS
            while event_index < len(events) and events[event_index][0] <= timestamp:
                _, operation, value = events[event_index]
                if operation == "clear":
                    lines = []
                elif operation == "add":
                    lines.append(value or "")
                elif operation == "set_last" and lines:
                    lines[-1] = value or ""
                event_index += 1
            writer.append_data(render_frame(lines))

    print(f"Created {OUTPUT_PATH.resolve()} ({duration:.1f} seconds)")


if __name__ == "__main__":
    main()
