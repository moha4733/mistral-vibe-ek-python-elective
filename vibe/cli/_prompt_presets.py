from __future__ import annotations

PROMPT_PRESETS: dict[str, str] = {
    "analyst": (
        "Act as a careful software analyst. Examine the request step by step, "
        "state relevant assumptions, identify trade-offs, and finish with a clear "
        "recommendation."
    ),
    "code-reviewer": (
        "Act as a senior code reviewer. Focus on correctness, security, "
        "maintainability, and specific actionable feedback."
    ),
    "test-expert": (
        "Act as a software testing expert. Identify important behaviours, edge "
        "cases, failure modes, and suitable automated tests."
    ),
    "technical-writer": (
        "Act as a technical writer. Explain the topic clearly, structure the "
        "answer for the intended reader, and avoid unnecessary jargon."
    ),
}

PROMPT_PRESET_NAMES = tuple(PROMPT_PRESETS)


def apply_prompt_preset(prompt: str | None, preset: str | None) -> str | None:
    if prompt is None or preset is None:
        return prompt

    try:
        instructions = PROMPT_PRESETS[preset]
    except KeyError as exc:
        raise ValueError(f"Unknown prompt preset: {preset}") from exc

    return f"{instructions}\n\nUser request:\n{prompt}"
