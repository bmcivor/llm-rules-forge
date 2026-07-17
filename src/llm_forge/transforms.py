"""Post-concatenation output transforms.

Each transform is a pure ``str -> str`` function. They run against the
combined output of the bundle before writing to stdout, stripping
developer-facing scaffolding that shouldn't reach the LLM prompt.

Run this module directly (``python -m llm_forge.transforms``) to execute
the inline assertions — they cover the shapes actually present in the
rules repo today.
"""
import re


_INHERITS_BLOCK = re.compile(
    r"\*\*Inherits from:\*\*[^\n]*"
    r"(?:\n- [^\n]*)*"
    r"\n\n?",
)

_META_FOOTER = re.compile(
    r"\n+---\n+\*This [^\n]*\.\*\s*",
)


def strip_inheritance_blocks(text: str) -> str:
    """Remove `**Inherits from:**` blocks — both inline (`**Inherits from:** path`)
    and multi-line (header followed by a tight bullet list).

    The trailing blank line is consumed so the surrounding content collapses
    naturally. Content bullets that follow a blank line are left alone.
    """
    return _INHERITS_BLOCK.sub("", text)


def strip_meta_footers(text: str) -> str:
    """Remove the `---` horizontal rule + `*This file is inherited by…*`
    (or `*This file contains …*`, `*This directory's files all inherit…*`)
    footer block that ends every source file.

    Matches the whole footer including preceding blank lines so the file
    ends cleanly on its last real content line.
    """
    return _META_FOOTER.sub("", text)


def _selftest() -> None:
    """Inline assertions for the shapes present in the current rules repo."""
    multiline = (
        "# Agent — Certainty\n"
        "\n"
        "**Inherits from:**\n"
        "- `../base.md` (root base rules)\n"
        "- `./base.md` (agent base)\n"
        "\n"
        "- Distinguish facts from inferences\n"
    )
    expected_multiline = (
        "# Agent — Certainty\n"
        "\n"
        "- Distinguish facts from inferences\n"
    )
    assert strip_inheritance_blocks(multiline) == expected_multiline, (
        strip_inheritance_blocks(multiline)
    )

    inline = (
        "# Agent-mode base\n"
        "\n"
        "Rules for LLMs.\n"
        "\n"
        "**Inherits from:** `../base.md`\n"
        "\n"
        "The agent ruleset is split into focused files.\n"
    )
    expected_inline = (
        "# Agent-mode base\n"
        "\n"
        "Rules for LLMs.\n"
        "\n"
        "The agent ruleset is split into focused files.\n"
    )
    assert strip_inheritance_blocks(inline) == expected_inline, (
        strip_inheritance_blocks(inline)
    )

    unaffected = (
        "# Section\n"
        "\n"
        "- Distinguish X\n"
        "- Distinguish Y\n"
    )
    assert strip_inheritance_blocks(unaffected) == unaffected

    footered = (
        "# Git rules\n"
        "\n"
        "- To view the content of the current commit, use `git show`.\n"
        "\n"
        "---\n"
        "\n"
        "*This file contains git-specific rules.*\n"
    )
    expected_footered = (
        "# Git rules\n"
        "\n"
        "- To view the content of the current commit, use `git show`."
    )
    assert strip_meta_footers(footered) == expected_footered, (
        strip_meta_footers(footered)
    )

    inherit_footer = (
        "# Base\n"
        "\n"
        "content\n"
        "\n"
        "---\n"
        "\n"
        "*This file is inherited by all tool-specific and language-specific rule files.*\n"
        "\n"
    )
    expected_inherit_footer = (
        "# Base\n"
        "\n"
        "content"
    )
    assert strip_meta_footers(inherit_footer) == expected_inherit_footer, (
        strip_meta_footers(inherit_footer)
    )

    no_footer = "# Section\n\n- Content only, no footer.\n"
    assert strip_meta_footers(no_footer) == no_footer

    print("transforms selftest ok")


if __name__ == "__main__":
    _selftest()
