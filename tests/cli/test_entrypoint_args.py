from __future__ import annotations

import pytest

from vibe.cli.entrypoint import parse_arguments


def _parse(monkeypatch: pytest.MonkeyPatch, argv: list[str]):
    monkeypatch.setattr("sys.argv", ["vibe", *argv])
    return parse_arguments()


def test_disabled_tools_defaults_to_none(monkeypatch: pytest.MonkeyPatch) -> None:
    args = _parse(monkeypatch, [])
    assert args.disabled_tools is None


def test_disabled_tools_appends_multiple(monkeypatch: pytest.MonkeyPatch) -> None:
    args = _parse(monkeypatch, ["--disabled-tools", "bash", "--disabled-tools", "web*"])
    assert args.disabled_tools == ["bash", "web*"]


def test_enabled_and_disabled_tools_are_independent(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    args = _parse(monkeypatch, ["--enabled-tools", "read", "--disabled-tools", "bash"])
    assert args.enabled_tools == ["read"]
    assert args.disabled_tools == ["bash"]


def test_prompt_preset_defaults_to_none(monkeypatch: pytest.MonkeyPatch) -> None:
    args = _parse(monkeypatch, [])
    assert args.prompt_preset is None


@pytest.mark.parametrize(
    "preset", ["analyst", "code-reviewer", "test-expert", "technical-writer"]
)
def test_prompt_preset_accepts_known_names(
    monkeypatch: pytest.MonkeyPatch, preset: str
) -> None:
    args = _parse(monkeypatch, ["--prompt-preset", preset, "Explain this code"])
    assert args.prompt_preset == preset
    assert args.initial_prompt == "Explain this code"


def test_prompt_preset_rejects_unknown_name(monkeypatch: pytest.MonkeyPatch) -> None:
    with pytest.raises(SystemExit) as exc_info:
        _parse(monkeypatch, ["--prompt-preset", "unknown"])

    assert exc_info.value.code == 2
