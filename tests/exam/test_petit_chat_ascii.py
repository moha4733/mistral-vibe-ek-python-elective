"""Feature tests for the PetitChat ASCII art shark implementation."""

from __future__ import annotations

import pytest
from textual.app import App, ComposeResult

from vibe.cli.textual_ui.widgets.banner.petit_chat import (
    EYES_OPEN_PAUSE_FRAMES,
    FRAME_INTERVAL_S,
    HEIGHT,
    SHARK_CLOSED_EYE,
    SHARK_FRAMES,
    SHARK_OPEN_EYE,
    WIDTH,
)


class TestSharkASCIIArt:
    """Tests for the ASCII art shark frames."""

    def test_shark_frames_count(self) -> None:
        """Verify there are exactly 2 frames (closed and open eye)."""
        assert len(SHARK_FRAMES) == 2

    def test_shark_open_eye_frame(self) -> None:
        """Verify the open eye frame matches approved artwork."""
        expected = r"""_________         .    .
(..       \_    ,  |\  /|
 \       O  \  /|  \ \/ /
  \______    \/ |   \  /
     vvvv\    \ |   /  |
     \^^^^  ==   \_/   |
      `\_   ===    \.  |
      / /\_   \ /      |
      |/   \_  \|      /
snd         \________/"""
        assert SHARK_OPEN_EYE == expected

    def test_shark_closed_eye_frame(self) -> None:
        """Verify the closed eye frame matches approved artwork."""
        expected = r"""_________         .    .
(..       \_    ,  |\  /|
 \       -  \  /|  \ \/ /
  \______    \/ |   \  /
     vvvv\    \ |   /  |
     \^^^^  ==   \_/   |
      `\_   ===    \.  |
      / /\_   \ /      |
      |/   \_  \|      /
snd         \________/"""
        assert SHARK_CLOSED_EYE == expected

    def test_frames_only_differ_at_eye(self) -> None:
        """Verify frames only differ at the eye position."""
        open_lines = SHARK_OPEN_EYE.split("\n")
        closed_lines = SHARK_CLOSED_EYE.split("\n")

        assert len(open_lines) == len(closed_lines)

        # Find the line with the eye (should be line 2)
        eye_line_idx = 2
        open_eye_line = open_lines[eye_line_idx]
        closed_eye_line = closed_lines[eye_line_idx]

        # The eye is at position 9 in line 2
        # Verify only this character differs
        for i, (open_char, closed_char) in enumerate(
            zip(open_eye_line, closed_eye_line, strict=True)
        ):
            if i == 9:
                assert open_char == "O"
                assert closed_char == "-"
            else:
                assert open_char == closed_char, (
                    f"Mismatch at line {eye_line_idx}, position {i}"
                )

    def test_all_other_lines_identical(self) -> None:
        """Verify all lines except the eye line are identical between frames."""
        open_lines = SHARK_OPEN_EYE.split("\n")
        closed_lines = SHARK_CLOSED_EYE.split("\n")

        for i, (open_line, closed_line) in enumerate(
            zip(open_lines, closed_lines, strict=True)
        ):
            if i == 2:  # Eye line
                continue
            assert open_line == closed_line, f"Line {i} differs unexpectedly"

    def test_snd_attribution_preserved(self) -> None:
        """Verify the 'snd' attribution is present in both frames."""
        for frame in SHARK_FRAMES:
            assert "snd" in frame
            # Verify it's at the end
            lines = frame.split("\n")
            last_line = lines[-1]
            assert last_line.startswith("snd")

    def test_height_is_10(self) -> None:
        """Verify HEIGHT constant is 10."""
        assert HEIGHT == 10

    def test_width_is_25(self) -> None:
        """Verify WIDTH constant is 25."""
        assert WIDTH == 25

    def test_eyes_open_pause_frames(self) -> None:
        """Verify EYES_OPEN_PAUSE_FRAMES contains frame index 1."""
        assert EYES_OPEN_PAUSE_FRAMES == frozenset({1})

    def test_frame_interval_preserved(self) -> None:
        """Verify FRAME_INTERVAL_S is still 0.16."""
        assert FRAME_INTERVAL_S == 0.16


class TestSharkFrameDimensions:
    """Tests for the dimensions of each frame."""

    def test_open_eye_frame_dimensions(self) -> None:
        """Verify open eye frame has correct dimensions."""
        lines = SHARK_OPEN_EYE.split("\n")
        assert len(lines) == HEIGHT
        for i, line in enumerate(lines):
            assert len(line) <= WIDTH, f"Line {i} exceeds WIDTH: {len(line)} > {WIDTH}"
        # At least one line should be exactly WIDTH
        assert any(len(line) == WIDTH for line in lines)

    def test_closed_eye_frame_dimensions(self) -> None:
        """Verify closed eye frame has correct dimensions."""
        lines = SHARK_CLOSED_EYE.split("\n")
        assert len(lines) == HEIGHT
        for i, line in enumerate(lines):
            assert len(line) <= WIDTH, f"Line {i} exceeds WIDTH: {len(line)} > {WIDTH}"

    def test_all_frames_same_dimensions(self) -> None:
        """Verify all frames have the same dimensions."""
        for frame in SHARK_FRAMES:
            lines = frame.split("\n")
            assert len(lines) == HEIGHT
            for line in lines:
                assert len(line) <= WIDTH


class TestSharkRenderedContent:
    """Tests for the rendered content of the shark."""

    def test_open_eye_frame_exact_lines(self) -> None:
        """Verify open eye frame has exact expected lines."""
        lines = SHARK_OPEN_EYE.split("\n")
        expected_lines = [
            "_________         .    .",
            "(..       \\_    ,  |\\  /|",
            " \\       O  \\  /|  \\ \\/ /",
            "  \\______    \\/ |   \\  /",
            "     vvvv\\    \\ |   /  |",
            "     \\^^^^  ==   \\_/   |",
            "      `\\_   ===    \\.  |",
            "      / /\\_   \\ /      |",
            "      |/   \\_  \\|      /",
            "snd         \\________/",
        ]
        assert lines == expected_lines

    def test_closed_eye_frame_exact_lines(self) -> None:
        """Verify closed eye frame has exact expected lines."""
        lines = SHARK_CLOSED_EYE.split("\n")
        expected_lines = [
            "_________         .    .",
            "(..       \\_    ,  |\\  /|",
            " \\       -  \\  /|  \\ \\/ /",
            "  \\______    \\/ |   \\  /",
            "     vvvv\\    \\ |   /  |",
            "     \\^^^^  ==   \\_/   |",
            "      `\\_   ===    \\.  |",
            "      / /\\_   \\ /      |",
            "      |/   \\_  \\|      /",
            "snd         \\________/",
        ]
        assert lines == expected_lines


class PetitChatHostApp(App[None]):
    """Test host app for PetitChat widget."""

    def __init__(self, petit_chat: PetitChat | None = None) -> None:
        super().__init__()
        self._petit_chat = petit_chat

    def compose(self) -> ComposeResult:
        if self._petit_chat:
            yield self._petit_chat


# Import PetitChat here to avoid circular import in type hint
from vibe.cli.textual_ui.widgets.banner.petit_chat import PetitChat


class TestPetitChatASCII:
    """Integration tests for PetitChat with ASCII art shark."""

    @pytest.mark.asyncio
    async def test_petit_chat_renders_initial_frame(self) -> None:
        """Verify PetitChat renders the initial closed eye frame."""
        petit_chat = PetitChat(animate=False)
        app = PetitChatHostApp(petit_chat)

        async with app.run_test():
            inner = petit_chat.query_one(".petit-chat")
            assert inner is not None
            content: str = inner.content  # type: ignore[attr-defined]
            # Initial frame should be closed eye
            assert content == SHARK_CLOSED_EYE

    @pytest.mark.asyncio
    async def test_petit_chat_renders_open_eye_when_configured(self) -> None:
        """Verify PetitChat can start with open eye frame."""
        petit_chat = PetitChat(animate=False)
        petit_chat._frame_index = 1  # Set to open eye frame
        app = PetitChatHostApp(petit_chat)

        async with app.run_test():
            inner = petit_chat.query_one(".petit-chat")
            content: str = inner.content  # type: ignore[attr-defined]
            assert content == SHARK_OPEN_EYE

    def test_petit_chat_freeze_stops_animation(self) -> None:
        """Verify freeze_animation method sets freeze_requested."""
        petit_chat = PetitChat(animate=True)
        assert petit_chat._freeze_requested is False
        petit_chat.freeze_animation()
        assert petit_chat._freeze_requested is True

    def test_petit_chat_has_correct_dimensions(self) -> None:
        """Verify PetitChat WIDTH and HEIGHT constants."""
        assert WIDTH == 25
        assert HEIGHT == 10
