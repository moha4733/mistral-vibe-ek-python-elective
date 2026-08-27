"""Tests for the PetitChat shark animation."""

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


class TestSharkASCIIFrames:
    """Tests for the ASCII art shark frames."""

    def test_shark_frames_count(self) -> None:
        """Verify there are exactly 2 frames."""
        assert len(SHARK_FRAMES) == 2

    def test_shark_frames_are_strings(self) -> None:
        """Verify SHARK_FRAMES contains strings."""
        for frame in SHARK_FRAMES:
            assert isinstance(frame, str)

    def test_first_frame_is_closed_eye(self) -> None:
        """Verify the first frame has closed eye."""
        assert SHARK_FRAMES[0] == SHARK_CLOSED_EYE

    def test_second_frame_is_open_eye(self) -> None:
        """Verify the second frame has open eye."""
        assert SHARK_FRAMES[1] == SHARK_OPEN_EYE


class TestSharkFrameContent:
    """Tests for the content of shark frames."""

    def test_open_eye_has_O(self) -> None:
        """Verify open eye frame contains 'O' at the eye position."""
        lines = SHARK_OPEN_EYE.split("\n")
        eye_line = lines[2]  # Line 2 (0-indexed) has the eye
        # Eye is at position 9
        assert eye_line[9] == "O"

    def test_closed_eye_has_minus(self) -> None:
        """Verify closed eye frame contains '-' at the eye position."""
        lines = SHARK_CLOSED_EYE.split("\n")
        eye_line = lines[2]  # Line 2 (0-indexed) has the eye
        # Eye is at position 9
        assert eye_line[9] == "-"

    def test_both_frames_have_snd(self) -> None:
        """Verify both frames have the 'snd' attribution."""
        for frame in SHARK_FRAMES:
            assert "snd" in frame

    def test_both_frames_have_10_lines(self) -> None:
        """Verify both frames have 10 lines."""
        for frame in SHARK_FRAMES:
            lines = frame.split("\n")
            assert len(lines) == HEIGHT

    def test_frames_only_differ_at_eye_position(self) -> None:
        """Verify frames only differ at position 9 of line 2."""
        open_lines = SHARK_OPEN_EYE.split("\n")
        closed_lines = SHARK_CLOSED_EYE.split("\n")

        # All lines except line 2 should be identical
        for i in range(HEIGHT):
            if i != 2:
                assert open_lines[i] == closed_lines[i], f"Line {i} should be identical"

        # Line 2 should differ only at position 9
        open_line_2 = open_lines[2]
        closed_line_2 = closed_lines[2]
        for j in range(min(len(open_line_2), len(closed_line_2))):
            if j == 9:
                assert open_line_2[j] == "O"
                assert closed_line_2[j] == "-"
            else:
                assert open_line_2[j] == closed_line_2[j], (
                    f"Position {j} should be identical"
                )


class TestSharkBlinkingAnimation:
    """Tests for the shark blinking animation configuration."""

    def test_eyes_open_pause_frames_is_frozenset(self) -> None:
        """Verify EYES_OPEN_PAUSE_FRAMES is a frozenset."""
        assert isinstance(EYES_OPEN_PAUSE_FRAMES, frozenset)

    def test_eyes_open_pause_frames_contains_frame_1(self) -> None:
        """Verify frame 1 (open eye) is in EYES_OPEN_PAUSE_FRAMES."""
        assert 1 in EYES_OPEN_PAUSE_FRAMES

    def test_eyes_open_pause_frames_only_frame_1(self) -> None:
        """Verify only frame 1 is in EYES_OPEN_PAUSE_FRAMES for 2-frame cycle."""
        assert EYES_OPEN_PAUSE_FRAMES == frozenset({1})


class TestSharkDimensions:
    """Tests for the shark dimensions."""

    def test_height_is_10(self) -> None:
        """Verify HEIGHT is 10."""
        assert HEIGHT == 10

    def test_width_is_25(self) -> None:
        """Verify WIDTH is 25."""
        assert WIDTH == 25

    def test_all_frames_fit_within_dimensions(self) -> None:
        """Verify all frames fit within WIDTH x HEIGHT."""
        for frame in SHARK_FRAMES:
            lines = frame.split("\n")
            assert len(lines) == HEIGHT
            for line in lines:
                assert len(line) <= WIDTH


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


class TestPetitChatShark:
    """Integration tests for PetitChat with shark animation."""

    @pytest.mark.asyncio
    async def test_petit_chat_renders_without_animation(self) -> None:
        """Verify PetitChat renders correctly without animation."""
        petit_chat = PetitChat(animate=False)
        app = PetitChatHostApp(petit_chat)

        async with app.run_test():
            # Should have rendered the initial shark frame (closed eye)
            inner = petit_chat.query_one(".petit-chat")
            assert inner is not None
            content: str = inner.content  # type: ignore[attr-defined]
            assert content == SHARK_CLOSED_EYE

    @pytest.mark.asyncio
    async def test_petit_chat_animation_cycles(self) -> None:
        """Verify PetitChat animation cycles through frames."""
        from textual.widgets import Static

        petit_chat = PetitChat(animate=True)
        app = PetitChatHostApp(petit_chat)

        async with app.run_test():
            # Get initial render
            inner = petit_chat.query_one(".petit-chat", Static)

            # Wait for animation to complete at least one cycle
            # 2 frames * 0.16s = 0.32s, plus potential pause
            import asyncio

            await asyncio.sleep(0.5)

            # Content should be valid (either frame 0 or 1)
            current_content: str = inner.content  # type: ignore[attr-defined]
            assert current_content is not None
            assert len(current_content) > 0
            assert current_content in SHARK_FRAMES

    def test_petit_chat_freeze_stops_animation(self) -> None:
        """Verify freeze_animation method stops the timer."""
        petit_chat = PetitChat(animate=True)
        # Initially, timer should be None (not mounted yet)
        assert petit_chat._timer is None

        # After freeze is called (before mount), it should set freeze_requested
        petit_chat.freeze_animation()
        assert petit_chat._freeze_requested is True

    @pytest.mark.asyncio
    async def test_petit_chat_frame_toggles(self) -> None:
        """Verify PetitChat toggles between the two frames."""
        from textual.widgets import Static

        petit_chat = PetitChat(animate=True)
        app = PetitChatHostApp(petit_chat)

        async with app.run_test():
            inner = petit_chat.query_one(".petit-chat", Static)

            # Initial frame should be closed eye
            initial_content: str = inner.content  # type: ignore[attr-defined]
            assert initial_content == SHARK_CLOSED_EYE

            # Wait for one frame transition
            import asyncio

            await asyncio.sleep(FRAME_INTERVAL_S * 1.1)

            # Should now be open eye
            updated_content: str = inner.content  # type: ignore[attr-defined]
            assert updated_content == SHARK_OPEN_EYE
