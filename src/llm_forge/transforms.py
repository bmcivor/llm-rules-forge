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


def strip_inheritance_blocks(text: str) -> str:
    """Remove `**Inherits from:**` blocks — both inline (`**Inherits from:** path`)
    and multi-line (header followed by a tight bullet list).

    The trailing blank line is consumed so the surrounding content collapses
    naturally. Content bullets that follow a blank line are left alone.
    """
    return _INHERITS_BLOCK.sub("", text)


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

    print("transforms selftest ok")


if __name__ == "__main__":
    _selftest()
