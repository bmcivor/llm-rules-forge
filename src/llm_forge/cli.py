"""Entry point for the ``llm-forge`` command.

Ports ``generate.sh`` incrementally. Output is intended to match the bash
implementation byte-for-byte until later chunks introduce transforms.
"""
import argparse
from pathlib import Path

from llm_forge import __version__


REPO_ROOT = Path(__file__).resolve().parent.parent.parent
EXCLUDED_TOOL_DIRS = {"docs", "languages"}


def _tool_dirs() -> list[str]:
    """Return directories at the repo root that contain at least one top-level
    ``.md`` file, sorted bytewise (matches ``LC_ALL=C sort`` in the bash).
    """
    names: list[str] = []

    for entry in REPO_ROOT.iterdir():
        if not entry.is_dir():
            continue

        if entry.name in EXCLUDED_TOOL_DIRS or entry.name.startswith("."):
            continue

        if any(p.is_file() and p.suffix == ".md" for p in entry.iterdir()):
            names.append(entry.name)

    return sorted(names)


def _tool_files(tool: str) -> list[str]:
    """Basenames (without ``.md``) of top-level Markdown files in a tool dir."""
    tool_dir = REPO_ROOT / tool
    return sorted(
        p.stem for p in tool_dir.iterdir() if p.is_file() and p.suffix == ".md"
    )


def _language_names() -> list[str]:
    """Basenames (without ``.md``) of Markdown files in ``languages/``."""
    lang_dir = REPO_ROOT / "languages"
    if not lang_dir.is_dir():
        return []
    return sorted(
        p.stem for p in lang_dir.iterdir() if p.is_file() and p.suffix == ".md"
    )


def cmd_list() -> None:
    """Print available tools and languages."""
    print("Tools (directories with one or more .md files):")
    for tool in _tool_dirs():
        files = " ".join(_tool_files(tool)) + " "
        print(f"  - {tool} -> {files}")

    print()
    print("Languages (use as extras):")
    for name in _language_names():
        print(f"  - {name}")

    print()
    print("Full bundle: llm-forge all")


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="llm-forge",
        description="Bundle rule Markdown files for LLM tools.",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    parser.add_argument(
        "-l", "--list",
        action="store_true",
        help="List available tools and languages.",
    )

    args = parser.parse_args()

    if args.list:
        cmd_list()
        return

    parser.print_help()


if __name__ == "__main__":
    main()
