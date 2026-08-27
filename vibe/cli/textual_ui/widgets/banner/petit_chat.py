from __future__ import annotations

import random
from typing import Any

from textual.app import ComposeResult
from textual.timer import Timer
from textual.widgets import Static

FRAME_INTERVAL_S = 0.16
CYCLE_DELAY_MIN_S = 5.0
CYCLE_DELAY_MAX_S = 20.0

# ASCII art shark frames for blinking animation
# Artwork is 10 lines tall, 25 characters wide at maximum
# Only the eye character changes between frames: 'O' (open) vs '-' (closed)
# The eye is at line 2 (0-indexed), position 11
SHARK_OPEN_EYE = r"""_________         .    .
(..       \_    ,  |\  /|
 \       O  \  /|  \ \/ /
  \______    \/ |   \  /
     vvvv\    \ |   /  |
     \^^^^  ==   \_/   |
      `\_   ===    \.  |
      / /\_   \ /      |
      |/   \_  \|      /
snd         \________/"""

SHARK_CLOSED_EYE = r"""_________         .    .
(..       \_    ,  |\  /|
 \       -  \  /|  \ \/ /
  \______    \/ |   \  /
     vvvv\    \ |   /  |
     \^^^^  ==   \_/   |
      `\_   ===    \.  |
      / /\_   \ /      |
      |/   \_  \|      /
snd         \________/"""

# Animation frames: alternate between closed and open eye
# Starting with closed eye (index 0), then open eye (index 1)
# We'll toggle between these two states with the same timing as before
SHARK_FRAMES = [SHARK_CLOSED_EYE, SHARK_OPEN_EYE]

# Frame indices where eyes are open (frame 1 in our 2-frame cycle)
EYES_OPEN_PAUSE_FRAMES = frozenset({1})
MID_CYCLE_PAUSE_CHANCE = 0.25

# Dimensions of the ASCII art
HEIGHT = 10
WIDTH = 25


class PetitChat(Static):
    def __init__(self, animate: bool = True, **kwargs: Any) -> None:
        classes = kwargs.pop("classes", None)
        merged_classes = "banner-chat" if classes is None else f"banner-chat {classes}"
        super().__init__(**kwargs, classes=merged_classes)
        self._frame_index = 0
        self._do_animate = animate
        self._freeze_requested = False
        self._timer: Timer | None = None
        self._resume_frame: int | None = None

    def compose(self) -> ComposeResult:
        yield Static(SHARK_FRAMES[self._frame_index], classes="petit-chat")

    def on_mount(self) -> None:
        self._inner = self.query_one(".petit-chat", Static)
        if self._do_animate:
            self._timer = self.set_interval(
                FRAME_INTERVAL_S, self._apply_next_transition
            )

    def freeze_animation(self) -> None:
        self._freeze_requested = True

    def _apply_next_transition(self) -> None:
        if self._freeze_requested and self._frame_index == 0:
            if self._timer:
                self._timer.stop()
            self._timer = None
            return

        # Toggle between the two frames
        self._frame_index = (self._frame_index + 1) % len(SHARK_FRAMES)
        self._inner.update(SHARK_FRAMES[self._frame_index])

        if not self._may_stop():
            return

        if self._frame_index == 0 or (
            self._frame_index in EYES_OPEN_PAUSE_FRAMES
            and random.random() < MID_CYCLE_PAUSE_CHANCE
        ):
            self._pause_between_cycles()

    def _may_stop(self) -> bool:
        # After a stop, play one full cycle back to the frame we stopped at
        # before considering any new stop.
        if self._resume_frame is None:
            return True
        if self._frame_index == self._resume_frame:
            self._resume_frame = None
            return True
        return False

    def _pause_between_cycles(self) -> None:
        if self._timer:
            self._timer.stop()
        self._resume_frame = self._frame_index
        delay = random.uniform(CYCLE_DELAY_MIN_S, CYCLE_DELAY_MAX_S)
        self._timer = self.set_timer(delay, self._resume_animation)

    def _resume_animation(self) -> None:
        if self._freeze_requested:
            self._timer = None
            return
        self._timer = self.set_interval(FRAME_INTERVAL_S, self._apply_next_transition)
