from __future__ import absolute_import, print_function, unicode_literals
from _Framework.ControlSurfaceComponent import ControlSurfaceComponent
from _Framework.SubjectSlot import subject_slot, subject_slot_group
from _Framework.Dependency import depends
from .SkinMK2 import DRUM_LED_CHANNEL, OFF, YELLOW, AMBER, GREEN

DRUM_PADS_X = 4
DRUM_PADS_Y = 4
NUM_VISIBLE_PADS = DRUM_PADS_X * DRUM_PADS_Y

# Hardware drum mode input: pads send notes 64-127 on channel 9
DRUM_NOTE_OFFSET = 64

MAX_SCROLL_POSITION = 28
MIN_SCROLL_POSITION = 0
SCROLL_STEP = 4

# Static LED color for drum pads when no visible drum pad info
STATIC_PAD_COLOR = YELLOW

# Note-on status byte for the drum LED channel
NOTE_ON_DRUM_LED = 0x90 | DRUM_LED_CHANNEL


class DrumGroupComponent(ControlSurfaceComponent):
    """Manages drum rack pad translations, LED feedback, and scrolling
    for the APC Mini MK2 hardware drum mode (pads on channel 9, notes 64-127).

    LED feedback is sent via direct MIDI (note-on on channel 9) to avoid
    framework ButtonElement interference. The hardware displays LEDs on
    channel 9 notes 64+ only when in drum pad mode.

    Row mapping: Hardware bottom row (notes 64-67) maps to grid row 3
    (visual bottom), hardware top row (notes 88-91) maps to grid row 0
    (visual top). This matches the drum rack display where low notes
    are at the bottom.
    """

    @depends(set_pad_translations=None, request_rebuild_midi_map=None)
    def __init__(self, send_midi_fn=None, translation_channel=9, set_pad_translations=None, request_rebuild_midi_map=None, *a, **k):
        super(DrumGroupComponent, self).__init__(*a, **k)
        self._send_midi_fn = send_midi_fn
        self._translation_channel = translation_channel
        self._set_pad_translations = set_pad_translations
        self._request_rebuild_midi_map = request_rebuild_midi_map
        self._drum_group_device = None
        self._visible_drum_pads = []

    def _build_pad_translations(self):
        """Build the 4x4 pad translation table.

        Each entry is (col, grid_row, hardware_note, channel).
        Rows are flipped: hardware bottom (notes 64-67) maps to grid
        row 3 (visual bottom in drum rack).
        """
        translations = []
        for hw_row in xrange(DRUM_PADS_Y):
            grid_row = DRUM_PADS_Y - 1 - hw_row
            for col in xrange(DRUM_PADS_X):
                hw_note = DRUM_NOTE_OFFSET + col + hw_row * 8
                translations.append((col, grid_row, hw_note, self._translation_channel))
        return tuple(translations)

    def _apply_pad_translations(self):
        """Set pad translations and rebuild the MIDI map."""
        if self._drum_group_device is not None:
            self._set_pad_translations(self._build_pad_translations())
        else:
            self._set_pad_translations(None)
        self._request_rebuild_midi_map()

    # --- Device tracking ---

    def set_drum_group_device(self, device):
        """Set the drum rack device to track. Pass None to disconnect."""
        if self._drum_group_device == device:
            return
        self._drum_group_device = device
        self._apply_pad_translations()
        if device is not None:
            self._on_visible_drum_pads_changed.subject = device
            self._on_drum_pads_scroll_position_changed.subject = device.view
            self._update_visible_drum_pads()
        else:
            self._on_visible_drum_pads_changed.subject = None
            self._on_drum_pads_scroll_position_changed.subject = None
            self._on_solo_changed.replace_subjects([])
            self._on_mute_changed.replace_subjects([])
            self._visible_drum_pads = []
            self._clear_all_leds()

    def _update_visible_drum_pads(self):
        """Refresh the list of visible drum pads and register per-pad listeners."""
        if self._drum_group_device is None:
            self._visible_drum_pads = []
            self._on_solo_changed.replace_subjects([])
            self._on_mute_changed.replace_subjects([])
            return
        self._visible_drum_pads = list(self._drum_group_device.visible_drum_pads)
        self._on_solo_changed.replace_subjects(self._visible_drum_pads)
        self._on_mute_changed.replace_subjects(self._visible_drum_pads)
        self._update_led_feedback()

    def update(self):
        """Called by the framework when the component is enabled/disabled."""
        super(DrumGroupComponent, self).update()
        if self.is_enabled():
            self._apply_pad_translations()
            self._update_led_feedback()
        else:
            self._clear_all_leds()

    def refresh_led_feedback(self):
        """Public method to resend all drum pad LEDs.
        Called when the hardware switches to drum pad mode."""
        self._update_led_feedback()

    # --- Scroll buttons (Layer-managed) ---

    def set_scroll_up_button(self, button):
        """Called by the Layer when it grabs/releases the up button."""
        self._on_scroll_up_value.subject = button

    def set_scroll_down_button(self, button):
        """Called by the Layer when it grabs/releases the down button."""
        self._on_scroll_down_value.subject = button

    @subject_slot(u'value')
    def _on_scroll_up_value(self, value):
        if value > 0:
            self.scroll_up()

    @subject_slot(u'value')
    def _on_scroll_down_value(self, value):
        if value > 0:
            self.scroll_down()

    # --- Scrolling ---

    def scroll_up(self):
        """Scroll drum pads up by one page (4 notes)."""
        if self._drum_group_device is None:
            return
        position = self._drum_group_device.view.drum_pads_scroll_position
        new_position = min(position + SCROLL_STEP, MAX_SCROLL_POSITION)
        if new_position != position:
            self._drum_group_device.view.drum_pads_scroll_position = new_position

    def scroll_down(self):
        """Scroll drum pads down by one page (4 notes)."""
        if self._drum_group_device is None:
            return
        position = self._drum_group_device.view.drum_pads_scroll_position
        new_position = max(position - SCROLL_STEP, MIN_SCROLL_POSITION)
        if new_position != position:
            self._drum_group_device.view.drum_pads_scroll_position = new_position

    # --- LED Feedback (direct MIDI) ---

    def _led_note_for_pad(self, index):
        """Get the hardware LED note for a drum pad index (0-15).

        Pad index 0 = bottom-left (note 64), pad index 15 = top-right (note 91).
        Layout: row = index // 4, col = index % 4, note = 64 + col + row * 8.
        """
        col = index % DRUM_PADS_X
        row = index // DRUM_PADS_X
        return DRUM_NOTE_OFFSET + col + row * 8

    def _send_led(self, note, color):
        """Send a single drum pad LED color via direct MIDI."""
        if self._send_midi_fn is not None:
            self._send_midi_fn((NOTE_ON_DRUM_LED, note, color))

    def _update_led_feedback(self):
        """Send LED colors for all 4x4 drum pads via direct MIDI."""
        if not self.is_enabled() or self._send_midi_fn is None:
            return
        if self._drum_group_device is None or not self._visible_drum_pads:
            self._send_static_leds()
            return
        for index, pad in enumerate(self._visible_drum_pads):
            if index >= NUM_VISIBLE_PADS:
                break
            note = self._led_note_for_pad(index)
            color = self._color_for_pad(pad)
            self._send_led(note, color)

    def _color_for_pad(self, pad):
        """Determine LED color velocity for a drum pad based on its state."""
        has_content = len(pad.chains) > 0
        if not has_content:
            return OFF
        if pad.solo:
            return GREEN
        if pad.mute:
            return AMBER
        return YELLOW

    def _send_static_leds(self):
        """Light all 4x4 drum pad LEDs with a static color."""
        for index in xrange(NUM_VISIBLE_PADS):
            self._send_led(self._led_note_for_pad(index), STATIC_PAD_COLOR)

    def _clear_all_leds(self):
        """Turn off all 4x4 drum pad LEDs."""
        if self._send_midi_fn is None:
            return
        for index in xrange(NUM_VISIBLE_PADS):
            self._send_led(self._led_note_for_pad(index), OFF)

    # --- Subject slot listeners ---

    @subject_slot(u'visible_drum_pads')
    def _on_visible_drum_pads_changed(self):
        self._update_visible_drum_pads()

    @subject_slot(u'drum_pads_scroll_position')
    def _on_drum_pads_scroll_position_changed(self):
        self._update_visible_drum_pads()

    @subject_slot_group(u'solo')
    def _on_solo_changed(self, pad):
        self._update_led_feedback()

    @subject_slot_group(u'mute')
    def _on_mute_changed(self, pad):
        self._update_led_feedback()

    def disconnect(self):
        self._clear_all_leds()
        self.set_drum_group_device(None)
        super(DrumGroupComponent, self).disconnect()
