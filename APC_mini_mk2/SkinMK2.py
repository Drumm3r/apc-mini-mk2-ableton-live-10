from __future__ import absolute_import, print_function, unicode_literals
from _Framework.Skin import Skin
from _Framework.ButtonElement import Color

# APC Mini MK2 RGB LED System
# The MK2 uses velocity values to select colors and MIDI channels to select effects:
#   Channel 0 (zero-indexed): 10% brightness
#   Channel 1: Half brightness
#   Channel 5: Full brightness (6 in 1-indexed / zero-indexed 5)
#   Channel 9: Pulse animation
#   Channel 13: Blink animation
#
# We subclass Color to send on a specific MIDI channel for LED feedback.

FULL_BRIGHTNESS_CHANNEL = 5
HALF_BRIGHTNESS_CHANNEL = 1
PULSE_CHANNEL = 9
BLINK_CHANNEL = 13
DRUM_LED_CHANNEL = 9

# Color velocity values (from APC Mini MK2 color palette)
OFF = 0
GREY = 1
WHITE = 3
RED = 5
AMBER = 9
YELLOW = 13
GREEN = 21
OCEAN = 41
BLUE = 45


class MK2Color(Color):
    """Sends a note-on with a specific velocity (color) on a specific channel (brightness/effect)."""

    def __init__(self, color_value, channel=FULL_BRIGHTNESS_CHANNEL):
        super(MK2Color, self).__init__(color_value)
        self._color_value = color_value
        self._channel = channel

    def draw(self, interface):
        """Draw the color to the LED via the interface's send_value method."""
        interface.send_value(self._color_value, force=True, channel=self._channel)


class MK2Pulse(MK2Color):
    """Pulsing LED animation."""

    def __init__(self, color_value):
        super(MK2Pulse, self).__init__(color_value, channel=PULSE_CHANNEL)


class MK2Blink(MK2Color):
    """Blinking LED animation."""

    def __init__(self, color_value):
        super(MK2Blink, self).__init__(color_value, channel=BLINK_CHANNEL)


# Skin color definitions for session view clip states
class MK2Colors:

    class DefaultButton:
        On = MK2Color(WHITE)
        Off = MK2Color(OFF)
        Disabled = MK2Color(OFF)

    class Session:
        ClipStopped = MK2Color(AMBER)
        ClipStarted = MK2Pulse(GREEN)
        ClipRecording = MK2Pulse(RED)
        ClipTriggeredPlay = MK2Blink(GREEN)
        ClipTriggeredRecord = MK2Blink(RED)
        ClipEmpty = MK2Color(OFF)
        Scene = MK2Color(OFF)
        SceneTriggered = MK2Blink(GREEN)
        NoScene = MK2Color(OFF)
        StopClip = MK2Color(WHITE)
        StopClipTriggered = MK2Blink(GREEN)
        RecordButton = MK2Color(OFF)

    class Zooming:
        Selected = MK2Color(AMBER)
        Stopped = MK2Color(RED)
        Playing = MK2Color(GREEN)
        Empty = MK2Color(OFF)

    class DrumGroup:
        PadEmpty = MK2Color(OFF)
        PadFilled = MK2Color(YELLOW)
        PadSelected = MK2Color(BLUE)
        PadSelectedNotSoloed = MK2Color(OCEAN)
        PadMuted = MK2Color(AMBER)
        PadMutedSelected = MK2Color(BLUE)
        PadSoloed = MK2Color(GREEN)
        PadSoloedSelected = MK2Color(OCEAN)
        PadAction = MK2Color(RED)


class StopButtons:

    class DefaultButton:
        On = MK2Color(WHITE)
        Off = MK2Color(OFF)
        Disabled = MK2Color(OFF)

    class Session:
        StopClip = MK2Color(WHITE)
        StopClipTriggered = MK2Blink(GREEN)


def make_mk2_skin():
    return Skin(MK2Colors)


def make_mk2_stop_button_skin():
    return Skin(StopButtons)


def make_default_skin():
    """Default skin for non-RGB buttons (track buttons, shift, etc.)."""
    return Skin(MK2Colors)
