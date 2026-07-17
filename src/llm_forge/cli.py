"""Entry point for the ``llm-forge`` command.

Chunk 1 skeleton: only ``--help`` and ``--version`` do anything meaningful.
Subsequent chunks port the bash ``generate.sh`` behaviour behind this same
entry point.
"""
import argparse

from llm_forge import __version__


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
    parser.parse_args()
    parser.print_help()


if __name__ == "__main__":
    main()
