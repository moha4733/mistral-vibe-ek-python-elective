from __future__ import annotations

import argparse

import pytest

from vibe.cli import cli as cli_mod, programmatic as programmatic_mod
from vibe.cli._prompt_presets import PROMPT_PRESETS, apply_prompt_preset


def test_apply_prompt_preset_returns_unchanged_prompt_without_preset() -> None:
    assert apply_prompt_preset("Explain this", None) == "Explain this"


def test_apply_prompt_preset_returns_none_without_prompt() -> None:
    assert apply_prompt_preset(None, "analyst") is None


@pytest.mark.parametrize("preset", PROMPT_PRESETS)
def test_apply_prompt_preset_adds_instructions_and_preserves_request(
    preset: str,
) -> None:
    result = apply_prompt_preset("Explain this code", preset)

    assert result is not None
    assert result.startswith(PROMPT_PRESETS[preset])
    assert result.endswith("User request:\nExplain this code")


def test_apply_prompt_preset_rejects_unknown_name() -> None:
    with pytest.raises(ValueError, match="Unknown prompt preset: unknown"):
        apply_prompt_preset("Explain this", "unknown")


def test_programmatic_mode_sends_prompt_with_selected_preset(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    call: dict[str, object] = {}
    args = argparse.Namespace(
        prompt="Explain how the CLI works",
        prompt_preset="analyst",
        output="text",
        add_dir=[],
        agent="default",
        auto_approve=False,
        enabled_tools=None,
        disabled_tools=None,
        max_turns=None,
        max_price=None,
        max_tokens=None,
        trust=False,
        worktree=None,
        teleport=False,
        continue_session=False,
        resume=None,
    )

    def fake_run_programmatic(**kwargs: object) -> str:
        call.update(kwargs)
        return "done"

    monkeypatch.setattr(programmatic_mod, "run_programmatic", fake_run_programmatic)

    with pytest.raises(SystemExit) as exc_info:
        cli_mod._run_programmatic_mode(args, stdin_prompt=None)

    assert exc_info.value.code == 0
    prompt = call["prompt"]
    assert isinstance(prompt, str)
    assert prompt.startswith(PROMPT_PRESETS["analyst"])
    assert prompt.endswith("User request:\nExplain how the CLI works")
