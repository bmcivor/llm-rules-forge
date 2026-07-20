"""Profile loader for llm-forge.

A profile is a small TOML file at ``profiles/<name>.toml`` at the repo
root that declares what a bundle contains. Chunk 10 wires just the
parser; ``llm-forge build <profile>`` (chunk 11) uses it.

Schema:

    tool = "agent"                       # required, string
    extras = ["python", "git"]           # optional, list[str]

Run this module directly (``python -m llm_forge.profiles``) to execute
the inline assertions.
"""
import tempfile
import tomllib
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class Profile:
    """A named bundle recipe loaded from a TOML file."""

    name: str
    tool: str
    extras: list[str] = field(default_factory=list)


class ProfileError(Exception):
    """Raised when a profile file can't be loaded or is malformed."""


def load_profile(path: Path) -> Profile:
    """Load a profile from a TOML file. Filename stem is the profile name.

    Raises ``ProfileError`` with a message pointing at the file for any
    failure — missing file, malformed TOML, missing required field, or
    wrong-type value. Errors are loud so a broken profile doesn't produce
    a mysteriously-empty bundle.
    """
    if not path.is_file():
        raise ProfileError(f"Profile file not found: {path}")

    try:
        raw = tomllib.loads(path.read_text(encoding="utf-8"))
    except tomllib.TOMLDecodeError as e:
        raise ProfileError(f"Malformed TOML in {path}: {e}") from e

    if "tool" not in raw:
        raise ProfileError(
            f"Profile {path.name} is missing required field 'tool'"
        )

    tool = raw["tool"]
    if not isinstance(tool, str):
        raise ProfileError(
            f"Profile {path.name}: 'tool' must be a string, "
            f"got {type(tool).__name__}"
        )

    extras = raw.get("extras", [])
    if not isinstance(extras, list) or not all(isinstance(e, str) for e in extras):
        raise ProfileError(
            f"Profile {path.name}: 'extras' must be a list of strings"
        )

    return Profile(name=path.stem, tool=tool, extras=extras)


def _selftest() -> None:
    """Inline assertions covering the shapes a profile file can take."""
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)

        minimal = root / "minimal.toml"
        minimal.write_text('tool = "agent"\n')
        p = load_profile(minimal)
        assert p.name == "minimal"
        assert p.tool == "agent"
        assert p.extras == []

        full = root / "full.toml"
        full.write_text(
            'tool = "agent"\n'
            'extras = ["python", "git", "ticketing"]\n'
        )
        p = load_profile(full)
        assert p.name == "full"
        assert p.tool == "agent"
        assert p.extras == ["python", "git", "ticketing"]

        missing = root / "missing.toml"
        try:
            load_profile(missing)
        except ProfileError as e:
            assert "not found" in str(e)
        else:
            raise AssertionError("expected ProfileError for missing file")

        no_tool = root / "no_tool.toml"
        no_tool.write_text('extras = ["python"]\n')
        try:
            load_profile(no_tool)
        except ProfileError as e:
            assert "missing required field 'tool'" in str(e)
        else:
            raise AssertionError("expected ProfileError for missing tool")

        bad_tool_type = root / "bad_tool.toml"
        bad_tool_type.write_text("tool = 42\n")
        try:
            load_profile(bad_tool_type)
        except ProfileError as e:
            assert "must be a string" in str(e)
        else:
            raise AssertionError("expected ProfileError for wrong tool type")

        bad_extras = root / "bad_extras.toml"
        bad_extras.write_text(
            'tool = "agent"\n'
            'extras = "python"\n'
        )
        try:
            load_profile(bad_extras)
        except ProfileError as e:
            assert "list of strings" in str(e)
        else:
            raise AssertionError("expected ProfileError for wrong extras type")

        malformed = root / "malformed.toml"
        malformed.write_text('tool = "agent" bogus\n')
        try:
            load_profile(malformed)
        except ProfileError as e:
            assert "Malformed TOML" in str(e)
        else:
            raise AssertionError("expected ProfileError for malformed TOML")

    print("profiles selftest ok")


if __name__ == "__main__":
    _selftest()
