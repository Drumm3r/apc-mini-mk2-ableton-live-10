from __future__ import absolute_import, print_function, unicode_literals
from functools import partial
from _Framework.ButtonMatrixElement import ButtonMatrixElement
from _Framework.ControlSurface import OptimizedControlSurface
from _Framework.ComboElement import ComboElement
from _Framework.Layer import Layer, SimpleLayerOwner
from _Framework.ModesComponent import AddLayerMode, ModesComponent
from _Framework.SessionComponent import SessionComponent
from _Framework.Resource import SharedResource
from _Framework.SubjectSlot import subject_slot
from _Framework.Util import nop
from _Framework.InputControlElement import MIDI_NOTE_TYPE, MIDI_CC_TYPE
from _Framework.ButtonElement import ButtonElement
from _Framework.SliderElement import SliderElement
from _APC.APC import APC, MANUFACTURER_ID
from _APC.DeviceComponent import DeviceComponent
from .SkinMK2 import make_mk2_skin, make_default_skin, make_mk2_stop_button_skin
from .SendToggleComponent import SendToggleComponent
from .MixerComponent import MixerComponent
from .DrumGroupComponent import DrumGroupComponent

SESSION_WIDTH = 8
SESSION_HEIGHT = 8

# APC Mini MK2 MIDI note/CC assignments
SHIFT_NOTE = 122
TRACK_BUTTON_NOTES = range(100, 108)  # Bottom row buttons
SCENE_LAUNCH_NOTES = range(112, 120)  # Right column buttons
FADER_CCS = range(48, 56)             # Channel faders
MASTER_FADER_CC = 56                  # Master fader
DRUM_CHANNEL = 9                      # Hardware drum mode MIDI channel

# SysEx header for pad mode change messages from the hardware
# Format: F0 47 7F 4F 62 00 01 <mode> F7
# mode: 0=session, 1=note, 2=drum, 3=note_edit
PAD_MODE_SYSEX_HEADER = (240, 71, 127, 79, 98, 0, 1)
PAD_MODE_SESSION = 0
PAD_MODE_NOTE = 1
PAD_MODE_DRUM = 2

DRUM_MODE_BUTTON_NOTE = 117   # Scene launch button index 5
NOTE_MODE_BUTTON_NOTE = 118   # Scene launch button index 6


def make_button(channel, identifier, skin=None, **k):
    """Create a button element (Note type)."""
    return ButtonElement(True, MIDI_NOTE_TYPE, channel, identifier, skin=skin, **k)


def make_slider(channel, identifier, **k):
    """Create a slider element (CC type)."""
    return SliderElement(MIDI_CC_TYPE, channel, identifier, **k)


class APC_mini_mk2(APC, OptimizedControlSurface):
    """Control surface script for APC Mini MK2 with Ableton Live 10.

    Inherits from APC (for handshake/hardware protocol) and
    OptimizedControlSurface (for framework base).

    Provides:
    - 8x8 clip launch grid with RGB LED feedback
    - 8 scene launch buttons
    - 8 track buttons (multi-mode: clip stop, solo, mute, arm, select)
    - 8 channel faders (multi-mode: volume, pan, send, device)
    - 1 master fader
    - Shift modifier for mode switching and navigation
    """

    def __init__(self, *a, **k):
        self._current_pad_mode = PAD_MODE_SESSION
        super(APC_mini_mk2, self).__init__(*a, **k)
        self._suppress_session_highlight = False
        self._suppress_send_midi = False
        self._color_skin = make_mk2_skin()
        self._default_skin = make_default_skin()
        self._stop_button_skin = make_mk2_stop_button_skin()
        with self.component_guard():
            self._create_controls()
            self._session = self._create_session()
            self._mixer = self._create_mixer()
            self._device = self._create_device_component()
            self.set_device_component(self._device)
            self._session.set_mixer(self._mixer)
            self._drum_group = self._create_drum_group()
            self._encoder_modes = self._create_encoder_modes()
            self._track_modes = self._create_track_button_modes()
            self.register_disconnectable(SimpleLayerOwner(
                layer=Layer(_unused_buttons=self.wrap_matrix(self._unused_buttons))
            ))

    # --- Helper methods ---

    def make_shifted_button(self, button):
        """Create a combo element that requires shift to be held."""
        return ComboElement(button, modifiers=[self._shift_button])

    @classmethod
    def wrap_matrix(cls, control_list, wrapper=nop):
        """Wrap a flat list of controls into a single-row ButtonMatrixElement."""
        return ButtonMatrixElement(rows=[list(map(wrapper, control_list))])

    def get_matrix_button(self, column, row):
        return self._matrix_buttons[row][column]

    # --- Controls ---

    def _create_controls(self):
        make_color_button = partial(make_button, skin=self._color_skin)
        make_stop_button = partial(make_button, skin=self._stop_button_skin)

        # Shift button (shared resource so it can be used as modifier)
        self._shift_button = make_button(
            0, SHIFT_NOTE,
            resource_type=SharedResource,
            name=u'Shift_Button'
        )

        # 8x8 pad matrix (notes 0-63, rows flipped so top row = high notes)
        def matrix_note(col, row):
            return col + SESSION_WIDTH * (SESSION_HEIGHT - row - 1)

        self._matrix_buttons = [
            [make_color_button(0, matrix_note(track, scene),
                               name=u'%d_Clip_%d_Button' % (track, scene))
             for track in xrange(SESSION_WIDTH)]
            for scene in xrange(SESSION_HEIGHT)
        ]
        self._session_matrix = ButtonMatrixElement(
            name=u'Button_Matrix',
            rows=self._matrix_buttons
        )

        # Scene launch buttons (right column, notes 112-119)
        self._scene_launch_buttons = [
            make_color_button(0, SCENE_LAUNCH_NOTES[index],
                              name=u'Scene_Launch_%d' % (index + 1))
            for index in xrange(SESSION_HEIGHT)
        ]

        # Track buttons (bottom row, notes 100-107)
        self._select_buttons = [
            make_stop_button(0, TRACK_BUTTON_NOTES[index],
                             name=u'Track_Button_%d' % (index + 1))
            for index in xrange(SESSION_WIDTH)
        ]

        # Faders (CC 48-55)
        self._parameter_knobs = [
            make_slider(0, FADER_CCS[index],
                        name=u'Fader_%d' % (index + 1))
            for index in xrange(SESSION_WIDTH)
        ]

        # Master fader (CC 56)
        self._master_volume_control = make_slider(
            0, MASTER_FADER_CC, name=u'Master_Fader'
        )

        # Shifted track buttons for navigation (Shift + Track 4-7)
        self._up_button = self.make_shifted_button(self._select_buttons[4])
        self._down_button = self.make_shifted_button(self._select_buttons[5])
        self._left_button = self.make_shifted_button(self._select_buttons[6])
        self._right_button = self.make_shifted_button(self._select_buttons[7])

        # Shifted track buttons for fader modes (Shift + Track 0-3)
        self._volume_button = self.make_shifted_button(self._select_buttons[0])
        self._pan_button = self.make_shifted_button(self._select_buttons[1])
        self._send_button = self.make_shifted_button(self._select_buttons[2])
        self._device_button = self.make_shifted_button(self._select_buttons[3])

        # Shifted scene buttons for track button modes (Shift + Scene 0-4)
        self._stop_button = self.make_shifted_button(self._scene_launch_buttons[0])
        self._solo_button = self.make_shifted_button(self._scene_launch_buttons[1])
        self._mute_button = self.make_shifted_button(self._scene_launch_buttons[2])
        self._arm_button = self.make_shifted_button(self._scene_launch_buttons[3])
        self._select_button = self.make_shifted_button(self._scene_launch_buttons[4])

        # Stop all clips (Shift + Scene 7)
        self._stop_all_button = self.make_shifted_button(self._scene_launch_buttons[7])

        # Unused shifted scene buttons (5, 6) - register to prevent MIDI feedback
        self._unused_buttons = [
            self.make_shifted_button(self._scene_launch_buttons[i])
            for i in (5, 6)
        ]

    # --- Session ---

    def _create_session(self):
        session = SessionComponent(
            SESSION_WIDTH, SESSION_HEIGHT,
            auto_name=True,
            enable_skinning=True,
            is_enabled=False,
            layer=Layer(
                scene_launch_buttons=self.wrap_matrix(self._scene_launch_buttons),
                clip_launch_buttons=self._session_matrix,
                stop_all_clips_button=self._stop_all_button,
                track_bank_left_button=self._left_button,
                track_bank_right_button=self._right_button,
                scene_bank_up_button=self._up_button,
                scene_bank_down_button=self._down_button,
            )
        )
        # Allow shift-click to select clip slots
        for scene_index in xrange(SESSION_HEIGHT):
            for track_index in xrange(SESSION_WIDTH):
                slot = session.scene(scene_index).clip_slot(track_index)
                slot.layer = Layer(select_button=self._shift_button)
        return session

    # --- Mixer ---

    def _create_mixer(self):
        mixer = MixerComponent(
            SESSION_WIDTH,
            auto_name=True,
            is_enabled=False,
            invert_mute_feedback=True,
        )
        mixer.master_strip().layer = Layer(
            volume_control=self._master_volume_control
        )
        return mixer

    # --- Device ---

    def _create_device_component(self):
        return DeviceComponent(
            name=u'Device_Component',
            is_enabled=False,
            device_selection_follows_track_selection=True,
        )

    # --- Fader Modes ---

    def _create_encoder_modes(self):
        knob_modes = ModesComponent(name=u'Knob Modes', is_enabled=False)
        parameter_knobs_matrix = self.wrap_matrix(self._parameter_knobs)
        send_toggle_component = SendToggleComponent(
            self._mixer,
            name=u'Toggle Send',
            is_enabled=False,
            layer=Layer(toggle_button=self._send_button, priority=1),
        )
        knob_modes.add_mode(u'volume', AddLayerMode(
            self._mixer, Layer(volume_controls=parameter_knobs_matrix)))
        knob_modes.add_mode(u'pan', AddLayerMode(
            self._mixer, Layer(pan_controls=parameter_knobs_matrix)))
        knob_modes.add_mode(u'send', [
            AddLayerMode(self._mixer, Layer(send_controls=parameter_knobs_matrix)),
            send_toggle_component,
        ])
        knob_modes.add_mode(u'device', AddLayerMode(
            self._device, Layer(parameter_controls=parameter_knobs_matrix)))
        knob_modes.selected_mode = u'volume'
        knob_modes.layer = Layer(
            volume_button=self._volume_button,
            pan_button=self._pan_button,
            send_button=self._send_button,
            device_button=self._device_button,
        )
        return knob_modes

    # --- Track Button Modes ---

    def _create_track_button_modes(self):
        track_button_modes = ModesComponent(
            name=u'Track Button Modes', is_enabled=False
        )
        select_button_matrix = self.wrap_matrix(self._select_buttons)
        track_button_modes.add_mode(u'clip_stop', AddLayerMode(
            self._session, Layer(stop_track_clip_buttons=select_button_matrix)))
        track_button_modes.add_mode(u'solo', AddLayerMode(
            self._mixer, layer=Layer(solo_buttons=select_button_matrix)))
        track_button_modes.add_mode(u'mute', AddLayerMode(
            self._mixer, layer=Layer(mute_buttons=select_button_matrix)))
        track_button_modes.add_mode(u'arm', AddLayerMode(
            self._mixer, layer=Layer(arm_buttons=select_button_matrix)))
        track_button_modes.add_mode(u'select', AddLayerMode(
            self._mixer, layer=Layer(track_select_buttons=select_button_matrix)))
        track_button_modes.selected_mode = u'clip_stop'
        track_button_modes.layer = Layer(
            clip_stop_button=self._stop_button,
            solo_button=self._solo_button,
            mute_button=self._mute_button,
            arm_button=self._arm_button,
            select_button=self._select_button,
        )
        return track_button_modes

    # --- Drum Group ---

    def _create_drum_group(self):
        # Priority=1 so the drum group grabs up/down buttons from the
        # session component (priority=0) when enabled on a drum rack track.
        # When disabled, buttons return to the session automatically.
        return DrumGroupComponent(
            send_midi_fn=self._send_midi,
            translation_channel=DRUM_CHANNEL,
            name=u'Drum_Group',
            is_enabled=False,
            layer=Layer(
                scroll_up_button=self._up_button,
                scroll_down_button=self._down_button,
                priority=1,
            )
        )

    @subject_slot(u'selected_track')
    def _on_selected_track_changed(self):
        track = self.song().view.selected_track
        self._on_devices_changed.subject = track
        self._update_drum_group_device()

    @subject_slot(u'devices')
    def _on_devices_changed(self):
        self._update_drum_group_device()

    def _update_drum_group_device(self):
        track = self.song().view.selected_track
        drum_device = None
        for device in track.devices:
            if device.can_have_drum_pads:
                drum_device = device
                break
        self._drum_group.set_drum_group_device(drum_device)
        self._drum_group.set_enabled(drum_device is not None)

    # --- Enable/Disable ---

    def _set_components_enabled(self, enable):
        with self.component_guard():
            self._session.set_enabled(enable)
            self._mixer.set_enabled(enable)
            self._device.set_enabled(enable)
            self._encoder_modes.set_enabled(enable)
            self._track_modes.set_enabled(enable)
            if enable:
                # Drum group is enabled/disabled by _update_drum_group_device
                # based on whether the selected track has a drum rack.
                self._on_selected_track_changed.subject = self.song().view
                self._on_selected_track_changed()
            else:
                self._drum_group.set_enabled(False)
                self._on_selected_track_changed.subject = None
                self._on_devices_changed.subject = None

    # --- Pad Mode SysEx Detection ---

    def receive_midi(self, midi_bytes):
        """Override to detect pad mode SysEx from the hardware.
        When switching to drum mode, resend drum LED state.
        SysEx format: F0 47 7F 4F 62 00 01 <mode> F7"""
        if len(midi_bytes) == 9 and midi_bytes[0] == 240:
            if tuple(midi_bytes[:7]) == PAD_MODE_SYSEX_HEADER:
                pad_mode = midi_bytes[7]
                self._current_pad_mode = pad_mode
                self._update_pad_mode_leds()
                if pad_mode == PAD_MODE_DRUM:
                    self._drum_group.refresh_led_feedback()
        super(APC_mini_mk2, self).receive_midi(midi_bytes)

    def _update_pad_mode_leds(self):
        """Send LED feedback to the Drum and Note pad mode buttons."""
        from .SkinMK2 import FULL_BRIGHTNESS_CHANNEL, GREEN, OFF
        drum_color = GREEN if self._current_pad_mode == PAD_MODE_DRUM else OFF
        note_color = GREEN if self._current_pad_mode == PAD_MODE_NOTE else OFF
        self._send_midi((0x90 | FULL_BRIGHTNESS_CHANNEL, DRUM_MODE_BUTTON_NOTE, drum_color))
        self._send_midi((0x90 | FULL_BRIGHTNESS_CHANNEL, NOTE_MODE_BUTTON_NOTE, note_color))

    # --- APC Protocol Overrides ---

    def _product_model_id_byte(self):
        return 79

    def _should_combine(self):
        return False

    def _send_dongle_challenge(self):
        # MK2 does not use dongle authentication
        pass

    def _on_handshake_successful(self):
        # Not needed since we bypass dongle
        pass

    def _send_introduction_message(self, mode_byte=None):
        # MK2 does not need the Ableton mode SysEx introduction.
        # The original message format is not understood by MK2 hardware.
        pass

    def _update_hardware(self):
        """Called on refresh_state to re-identify the controller."""
        self.set_highlighting_session_component(None)
        self._set_components_enabled(False)
        self._send_midi((240, 126, 0, 6, 1, 247))

    def _on_identity_response(self, midi_bytes):
        """Handle the MIDI identity response from the controller.
        Simplified for MK2: skip dongle challenge, enable components directly.

        The MK2 responds with manufacturer ID 71 (0x47 = Akai) and
        product model ID 79 (0x4F = APC mini mk2)."""
        if midi_bytes[5] == MANUFACTURER_ID and midi_bytes[6] == self._product_model_id_byte():
            self._identity_response_pending = False
            self._set_components_enabled(True)
            self.set_highlighting_session_component(self._session)
            self._update_pad_mode_leds()
            self.log_message(u'APC mini mk2: Identity confirmed, components enabled')
