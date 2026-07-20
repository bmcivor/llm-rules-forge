"""Entry point for the ``llm-forge`` command.

Ports ``generate.sh`` incrementally. Output is intended to match the bash
implementation byte-for-byte until later chunks introduce transforms.
"""
import argparse
import sys
from collections.abc import Iterable
from pathlib import Path

from llm_forge import __version__
from llm_forge.transforms import (
    downgrade_headings,
    strip_inheritance_blocks,
    strip_meta_footers,
)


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


def _files_in_tool_dir(tool: str) -> list[Path]:
    """Paths of Markdown files in a tool dir: ``base.md`` first (if present),
    then the rest sorted bytewise.
    """
    tool_dir = REPO_ROOT / tool

    files: list[Path] = []

    base = tool_dir / "base.md"
    if base.is_file():
        files.append(base)

    others = sorted(
        p for p in tool_dir.iterdir()
        if p.is_file() and p.suffix == ".md" and p.name != "base.md"
    )
    files.extend(others)

    return files


def _resolve_extra(arg: str) -> Path | None:
    """Look up an extra argument. Languages take precedence over module dirs,
    matching the bash order.
    """
    lang = REPO_ROOT / "languages" / f"{arg}.md"
    if lang.is_file():
        return lang

    module_base = REPO_ROOT / arg / "base.md"
    if module_base.is_file():
        return module_base

    return None


def _emit_files(files: Iterable[Path]) -> None:
    """Write each file's contents to stdout with a blank line between files,
    running the output transforms on each file first.
    """
    for f in files:
        if not f.is_file():
            continue

        content = f.read_text(encoding="utf-8")
        content = strip_inheritance_blocks(content)
        content = strip_meta_footers(content)
        content = downgrade_headings(content)

        sys.stdout.write(content)
        sys.stdout.write("\n")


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


def cmd_bundle(tool: str, extras: list[str]) -> None:
    """Bundle a tool directory's files plus any extras and emit to stdout."""
    if not (REPO_ROOT / tool).is_dir():
        sys.stderr.write(
            f"Error: Unknown tool '{tool}'. Use --list to see available options.\n"
        )
        raise SystemExit(1)

    files: list[Path] = [REPO_ROOT / "base.md"]
    files.extend(_files_in_tool_dir(tool))

    for arg in extras:
        extra = _resolve_extra(arg)
        if extra is not None:
            files.append(extra)
        else:
            sys.stderr.write(f"Warning: Unknown extra '{arg}', skipping.\n")

    _emit_files(files)


def cmd_all(extras: list[str]) -> None:
    """Bundle root base + every tool dir + every language file."""
    if extras:
        sys.stderr.write(
            f"Error: 'all' does not take extra arguments (got: {' '.join(extras)}).\n"
        )
        raise SystemExit(1)

    files: list[Path] = [REPO_ROOT / "base.md"]

    for tool in _tool_dirs():
        files.extend(_files_in_tool_dir(tool))

    lang_dir = REPO_ROOT / "languages"
    if lang_dir.is_dir():
        files.extend(sorted(
            p for p in lang_dir.iterdir() if p.is_file() and p.suffix == ".md"
        ))

    _emit_files(files)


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
    parser.add_argument(
        "tool",
        nargs="?",
        help="Tool directory name (see --list), or 'all' for the full bundle.",
    )
    parser.add_argument(
        "extras",
        nargs="*",
        help="Languages and modules to append after the tool bundle.",
    )

    args = parser.parse_args()

    if args.list:
        cmd_list()
        return

    if args.tool is None:
        parser.print_help()
        return

    if args.tool == "all":
        cmd_all(args.extras)
        return

    cmd_bundle(args.tool, args.extras)


if __name__ == "__main__":
    main()
