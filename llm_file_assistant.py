"""Command-line LLM file assistant using OpenRouter function/tool calling."""

import argparse
import json
import os
import sys
from typing import Any, Callable

from dotenv import load_dotenv
from openai import OpenAI

from fs_tools import list_files, read_file, search_in_file, write_file

OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"
DEFAULT_MODEL = "openrouter/free"

SYSTEM_PROMPT = """You are a careful file assistant for resume documents.

Rules:
- Use the available tools for every file-system fact; never invent file contents.
- When the user mentions the resumes folder without a path, use the relative path "resumes".
- List files before assuming which files exist.
- To create a summary, first read the source resume, then write a concise UTF-8 text summary.
- Only call write_file when the user explicitly asks to create, write, save, or update a file; never write files as a side effect of a read or search request.
- Unless the user specifies another destination, write summaries to summaries/<resume_stem>_summary.txt.
- Use multiple search_in_file calls when searching across several files.
- In the final response, clearly state what tools/actions were completed and include relevant paths.
"""

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "Read the text content and metadata from a PDF, TXT, or DOCX resume file.",
            "parameters": {
                "type": "object",
                "properties": {
                    "filepath": {
                        "type": "string",
                        "description": "Path to a .pdf, .txt, or .docx file.",
                    }
                },
                "required": ["filepath"],
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_files",
            "description": "List files directly inside a directory, with optional extension filtering.",
            "parameters": {
                "type": "object",
                "properties": {
                    "directory": {
                        "type": "string",
                        "description": "Directory to inspect.",
                    },
                    "extension": {
                        "type": "string",
                        "description": "Optional extension filter such as .pdf, .txt, or .docx. Omit for all files.",
                    },
                },
                "required": ["directory"],
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "write_file",
            "description": "Write UTF-8 text to a file, creating parent directories if needed.",
            "parameters": {
                "type": "object",
                "properties": {
                    "filepath": {
                        "type": "string",
                        "description": "Destination file path.",
                    },
                    "content": {
                        "type": "string",
                        "description": "Complete text content to write.",
                    },
                },
                "required": ["filepath", "content"],
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search_in_file",
            "description": "Search one PDF, TXT, or DOCX file case-insensitively and return matches with surrounding context.",
            "parameters": {
                "type": "object",
                "properties": {
                    "filepath": {
                        "type": "string",
                        "description": "Path to a .pdf, .txt, or .docx file.",
                    },
                    "keyword": {
                        "type": "string",
                        "description": "Non-empty keyword or phrase to find.",
                    },
                },
                "required": ["filepath", "keyword"],
                "additionalProperties": False,
            },
        },
    },
]

TOOL_FUNCTIONS: dict[str, Callable[..., Any]] = {
    "read_file": read_file,
    "list_files": list_files,
    "write_file": write_file,
    "search_in_file": search_in_file,
}

WRITE_INTENT_TERMS = ("write", "create", "save", "update", "generate", "produce")
WRITE_TARGET_TERMS = ("file", "summary", "report", "document", "output")


def user_requested_write(query: str) -> bool:
    """Return True when the query explicitly asks for file creation or modification."""
    normalized_query = query.lower()
    return any(term in normalized_query for term in WRITE_INTENT_TERMS) and any(
        term in normalized_query for term in WRITE_TARGET_TERMS
    )


def execute_tool(tool_name: str, arguments_json: str, allow_write: bool = False) -> str:
    """Execute one tool call and return a JSON string suitable for the LLM."""
    if tool_name not in TOOL_FUNCTIONS:
        return json.dumps({"success": False, "error": f"Unknown tool: {tool_name}"})
    if tool_name == "write_file" and not allow_write:
        return json.dumps(
            {
                "success": False,
                "error": "File writing was not explicitly requested by the user; answer without writing a file.",
            }
        )

    try:
        arguments = json.loads(arguments_json or "{}")
        if not isinstance(arguments, dict):
            raise ValueError("Tool arguments must be a JSON object")
    except (json.JSONDecodeError, ValueError) as exc:
        return json.dumps({"success": False, "error": f"Invalid tool arguments: {exc}"})

    try:
        result = TOOL_FUNCTIONS[tool_name](**arguments)
        return json.dumps(result, ensure_ascii=False)
    except TypeError as exc:
        return json.dumps({"success": False, "error": f"Invalid arguments for {tool_name}: {exc}"})
    except Exception as exc:
        return json.dumps({"success": False, "error": f"Tool execution failed: {exc}"})


def create_client() -> OpenAI:
    """Create an OpenRouter client using OPENROUTER_API_KEY."""
    load_dotenv()
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        raise RuntimeError(
            "OPENROUTER_API_KEY is not set. Copy .env.example to .env and add your key, "
            "or export OPENROUTER_API_KEY in your shell."
        )

    return OpenAI(
        base_url=OPENROUTER_BASE_URL,
        api_key=api_key,
        default_headers={"X-Title": "LLM File Assistant Assignment"},
    )


def run_agent(
    query: str,
    client: OpenAI,
    model: str,
    max_turns: int = 10,
    verbose: bool = True,
) -> str:
    """Run the tool-calling loop for one user query."""
    messages: list[dict[str, Any]] = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": query},
    ]
    allow_write = user_requested_write(query)

    for _ in range(max_turns):
        response = client.chat.completions.create(
            model=model,
            messages=messages,
            tools=TOOLS,
            tool_choice="auto",
            temperature=0.1,
            max_tokens=4000,
        )
        message = response.choices[0].message

        assistant_message: dict[str, Any] = {
            "role": "assistant",
            "content": message.content or "",
        }
        if message.tool_calls:
            assistant_message["tool_calls"] = [
                {
                    "id": tool_call.id,
                    "type": "function",
                    "function": {
                        "name": tool_call.function.name,
                        "arguments": tool_call.function.arguments,
                    },
                }
                for tool_call in message.tool_calls
            ]
        messages.append(assistant_message)

        if not message.tool_calls:
            return message.content or "The model returned an empty response."

        for tool_call in message.tool_calls:
            tool_name = tool_call.function.name
            arguments_json = tool_call.function.arguments or "{}"
            if verbose:
                print(f"[tool] {tool_name}({arguments_json})")
            tool_result = execute_tool(tool_name, arguments_json, allow_write=allow_write)
            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "name": tool_name,
                    "content": tool_result,
                }
            )

    raise RuntimeError(f"Tool-calling loop did not finish within {max_turns} turns")


def interactive_mode(client: OpenAI, model: str, max_turns: int, verbose: bool) -> None:
    print("LLM File Assistant")
    print("Type 'exit' or 'quit' to stop.")
    while True:
        try:
            query = input("\nYou> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye.")
            return
        if not query:
            continue
        if query.lower() in {"exit", "quit"}:
            print("Goodbye.")
            return
        answer = run_agent(query, client, model, max_turns=max_turns, verbose=verbose)
        print(f"\nAssistant> {answer}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Ask an LLM to inspect, search, read, and write resume files using tools."
    )
    parser.add_argument(
        "query",
        nargs="*",
        help="Natural-language query. If omitted, interactive mode starts.",
    )
    parser.add_argument(
        "--model",
        default=os.getenv("OPENROUTER_MODEL", DEFAULT_MODEL),
        help=f"OpenRouter model to use (default: {DEFAULT_MODEL}).",
    )
    parser.add_argument("--max-turns", type=int, default=10, help="Maximum LLM/tool rounds.")
    parser.add_argument("--quiet", action="store_true", help="Hide intermediate tool calls.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        client = create_client()
        verbose = not args.quiet
        if args.query:
            query = " ".join(args.query).strip()
            answer = run_agent(query, client, args.model, max_turns=args.max_turns, verbose=verbose)
            print(f"\nAssistant> {answer}")
        else:
            interactive_mode(client, args.model, args.max_turns, verbose)
        return 0
    except KeyboardInterrupt:
        print("\nInterrupted.")
        return 130
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
