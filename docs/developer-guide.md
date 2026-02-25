# APC Mini MK2 - Developer Guide

Technical reference for developers who want to understand, modify, or extend this MIDI Remote Script.

---

## Table of Contents

- [Architecture Overview](#architecture-overview)
- [Class Hierarchy](#class-hierarchy)
- [File Reference](#file-reference)
- [Hardware Handshake Protocol](#hardware-handshake-protocol)
- [APC Protocol Overrides](#apc-protocol-overrides)
- [Component Lifecycle](#component-lifecycle)
- [Framework Patterns](#framework-patterns)
- [MIDI Protocol Details](#midi-protocol-details)
- [Skin and LED System](#skin-and-led-system)
- [Drum Group Internals](#drum-group-internals)
- [Mixer and Channel Strip](#mixer-and-channel-strip)
- [Send Toggle Component](#send-toggle-component)
- [Button and Control Creation](#button-and-control-creation)
- [Priority System](#priority-system)
- [Pad Mode SysEx Detection](#pad-mode-sysex-detection)
- [Python 2.7 Constraints](#python-27-constraints)
- [Debugging](#debugging)

---

## Architecture Overview

The script is a custom MIDI Remote Script for Ableton Live 10 that bridges the APC Mini MK2 (officially Live 11+ only) to Live 10's `_Framework` and `_APC` APIs.

```
Ableton Live 10
  └── _Framework (ControlSurface, Layer, Session, Modes, ...)
  └── _APC (APC base class, MixerComponent, DeviceComponent, ...)
  └── APC_mini_mk2/ (this script)
        ├── __init__.py              Entry point
        ├── APC_mini_mk2.py          Main control surface class
        ├── SkinMK2.py               RGB LED color/skin system
        ├── MixerComponent.py        Mixer with return tracks
        ├── SendToggleComponent.py   Send index cycling
        └── DrumGroupComponent.py    Drum rack pad integration
```

All `_Framework`, `_APC`, and `Live` imports are only available inside Ableton's embedded Python runtime. The script cannot be run or tested outside Ableton.

---

## Class Hierarchy

```
_Framework.ControlSurface.OptimizedControlSurface
    │
_APC.APC
    │
    └── APC_mini_mk2  (multiple inheritance from both)

_APC.MixerComponent ──► MixerComponent (custom)
_APC.ChanStripComponent ──► ChanStripComponent (custom)
_Framework.ControlSurfaceComponent ──► DrumGroupComponent
_Framework.ControlSurfaceComponent ──► SendToggleComponent
_Framework.Skin.Skin ◄── MK2Colors, StopButtons
_Framework.ButtonElement.Color ◄── MK2Color ◄── MK2Pulse, MK2Blink
```

`APC_mini_mk2` uses **multiple inheritance** from both `APC` (for the Akai handshake protocol) and `OptimizedControlSurface` (for framework performance optimizations). Python 2's MRO resolves method calls through `APC` first, then `OptimizedControlSurface`.

---

## File Reference

### `__init__.py`

Entry point for Ableton's script loader. Exports:

- **`create_instance(c_instance)`** - Called by Ableton to create the control surface. Returns an `APC_mini_mk2` instance.
- **`get_capabilities()`** - Returns a dict describing the controller (vendor ID `2536`, product ID `79`, model name `APC mini mk2`) and port configuration (input: notes/CC/script/remote, output: script/remote).

### `APC_mini_mk2.py`

Main control surface class. Creates all controls, components, and mode configurations in `__init__()` within a `component_guard()` block.

### `SkinMK2.py`

Defines the RGB LED color system via `MK2Color` subclasses and skin definitions.

### `MixerComponent.py`

Custom mixer that includes return tracks and suppresses `reset_button_on_exchange`.

### `SendToggleComponent.py`

Cycles through send indices when the send mode button is pressed repeatedly.

### `DrumGroupComponent.py`

Manages drum rack pad translations, LED feedback, and scrolling. Uses direct MIDI output to bypass framework LED management.

---

## Hardware Handshake Protocol

The APC Mini MK2 uses a simplified version of Akai's APC handshake.

### Sequence

```
1. Ableton calls refresh_state()
     └── _update_hardware()
           ├── set_highlighting_session_component(None)    # Disable session highlight
           ├── _set_components_enabled(False)               # Disable all components
           └── _send_midi(F0 7E 00 06 01 F7)              # Universal SysEx Identity Request

2. Hardware responds with Identity Reply
     └── receive_midi() → super().receive_midi()
           └── _on_identity_response(midi_bytes)
                 ├── Check bytes[5] == 71 (0x47, Akai manufacturer ID)
                 ├── Check bytes[6] == 79 (0x4F, APC Mini MK2 product ID)
                 ├── _set_components_enabled(True)          # Enable all components
                 ├── set_highlighting_session_component(session)  # Show session rect
                 ├── _update_pad_mode_leds()                # Set pad mode indicators
                 └── log_message('Identity confirmed')
```

### SysEx Messages

| Direction | Bytes | Description |
|-----------|-------|-------------|
| To hardware | `F0 7E 00 06 01 F7` | Universal Identity Request |
| From hardware | `F0 7E ... 47 4F ... F7` | Identity Reply (manufacturer 0x47, product 0x4F) |

---

## APC Protocol Overrides

The `_APC.APC` base class expects an older APC protocol. Several methods are overridden to disable features the MK2 doesn't support:

| Method | Override | Reason |
|--------|----------|--------|
| `_product_model_id_byte()` | Returns `79` | MK2 product ID (0x4F) |
| `_should_combine()` | Returns `False` | Disables the APC session/arrangement combine mode |
| `_send_dongle_challenge()` | No-op | MK2 has no dongle authentication |
| `_on_handshake_successful()` | No-op | Not needed since dongle is bypassed |
| `_send_introduction_message()` | No-op | MK2 doesn't understand the Ableton mode SysEx intro message that older APCs expect |

---

## Component Lifecycle

### Initialization (`__init__`)

All component creation happens inside `with self.component_guard():` which suppresses framework callbacks (e.g., listener notifications, LED updates) during setup to prevent partial state issues.

```python
with self.component_guard():
    self._create_controls()         # Create all MIDI elements
    self._session = ...             # Session component (disabled)
    self._mixer = ...               # Mixer component (disabled)
    self._device = ...              # Device component (disabled)
    self._session.set_mixer(...)    # Link session to mixer
    self._drum_group = ...          # Drum group component (disabled)
    self._encoder_modes = ...       # Fader mode switcher (disabled)
    self._track_modes = ...         # Track button mode switcher (disabled)
```

All components start **disabled** (`is_enabled=False`). They are enabled only after a successful identity response from the hardware.

### Enable/Disable (`_set_components_enabled`)

Called with `True` after handshake and `False` on disconnect/refresh:

```python
def _set_components_enabled(self, enable):
    with self.component_guard():
        self._session.set_enabled(enable)
        self._mixer.set_enabled(enable)
        self._device.set_enabled(enable)
        self._encoder_modes.set_enabled(enable)
        self._track_modes.set_enabled(enable)
        if enable:
            # Subscribe to track changes, trigger drum group check
            self._on_selected_track_changed.subject = self.song().view
            self._on_selected_track_changed()
        else:
            # Unsubscribe all listeners, disable drum group
            self._drum_group.set_enabled(False)
            self._on_selected_track_changed.subject = None
            self._on_devices_changed.subject = None
```

### Track/Device Change Listeners

Two listeners manage drum group activation:

1. **`_on_selected_track_changed`** - Fires when the user selects a different track. Subscribes `_on_devices_changed` to the new track and calls `_update_drum_group_device()`.
2. **`_on_devices_changed`** - Fires when devices are added/removed on the selected track. Calls `_update_drum_group_device()`.

`_update_drum_group_device()` scans the selected track's devices for the first one where `device.can_have_drum_pads` is `True`. If found, the drum group is enabled with that device. Otherwise, it's disabled.

---

## Framework Patterns

### Layer

`Layer` binds controls to component properties. When a component is enabled, it "grabs" the controls defined in its layer. When disabled, it releases them.

```python
# Session grabs scene buttons, clip matrix, navigation buttons
session = SessionComponent(
    layer=Layer(
        scene_launch_buttons=...,
        clip_launch_buttons=...,
        track_bank_left_button=...,
    )
)
```

### AddLayerMode

`AddLayerMode` wraps a component + layer pair for use with `ModesComponent`. When a mode is selected, its layer is added to the component. When deselected, the layer is removed.

```python
knob_modes.add_mode(u'volume', AddLayerMode(
    self._mixer, Layer(volume_controls=parameter_knobs_matrix)))
knob_modes.add_mode(u'pan', AddLayerMode(
    self._mixer, Layer(pan_controls=parameter_knobs_matrix)))
```

### ModesComponent

`ModesComponent` manages mutually exclusive modes. Each mode has a name and one or more `AddLayerMode` entries. Setting `selected_mode` activates that mode's layers and deactivates the previous mode's layers.

Mode buttons are assigned via a layer on the `ModesComponent` itself:

```python
knob_modes.layer = Layer(
    volume_button=self._volume_button,
    pan_button=self._pan_button,
    send_button=self._send_button,
    device_button=self._device_button,
)
```

The convention is: a button named `<mode_name>_button` selects the mode `<mode_name>`.

### ComboElement

`ComboElement` creates a virtual button that only fires when a modifier is held:

```python
def make_shifted_button(self, button):
    return ComboElement(button, modifiers=[self._shift_button])
```

The shift button must use `resource_type=SharedResource` so multiple `ComboElement` instances can reference it simultaneously. Without this, only one component could "own" the shift button at a time.

### subject_slot / subject_slot_group

Decorators for registering listeners on Live API objects:

```python
@subject_slot(u'selected_track')
def _on_selected_track_changed(self):
    # Fires when song().view.selected_track changes
    ...

@subject_slot_group(u'solo')
def _on_solo_changed(self, pad):
    # Fires when any registered pad's solo state changes
    ...
```

The `.subject` property controls what object is being listened to. Set to `None` to unsubscribe.

### SimpleLayerOwner

Registers unused controls to prevent MIDI feedback. Without this, unused buttons would not be "owned" by any component and could cause unhandled MIDI messages:

```python
self.register_disconnectable(SimpleLayerOwner(
    layer=Layer(_unused_buttons=self.wrap_matrix(self._unused_buttons))
))
```

### depends Decorator

Dependency injection for framework-provided functions:

```python
@depends(set_pad_translations=None, request_rebuild_midi_map=None)
def __init__(self, ..., set_pad_translations=None, request_rebuild_midi_map=None, ...):
```

The framework injects `set_pad_translations` and `request_rebuild_midi_map` at construction time.

---

## MIDI Protocol Details

### Control Mapping

| Element | MIDI Type | Channel | Identifier(s) |
|---------|-----------|---------|----------------|
| Pad Grid (8x8) | Note On/Off | 0 | 0-63 |
| Track Buttons | Note On/Off | 0 | 100-107 |
| Scene Launch | Note On/Off | 0 | 112-119 |
| Shift | Note On/Off | 0 | 122 |
| Faders 1-8 | CC | 0 | 48-55 |
| Master Fader | CC | 0 | 56 |

### Pad Grid Note Calculation

Notes are laid out so the top row has the highest notes:

```
formula: note = column + 8 * (7 - scene_index)

Row 0 (top):    56 57 58 59 60 61 62 63
Row 1:          48 49 50 51 52 53 54 55
Row 2:          40 41 42 43 44 45 46 47
Row 3:          32 33 34 35 36 37 38 39
Row 4:          24 25 26 27 28 29 30 31
Row 5:          16 17 18 19 20 21 22 23
Row 6:           8  9 10 11 12 13 14 15
Row 7 (bottom):  0  1  2  3  4  5  6  7
```

### Drum Pad MIDI (Hardware Drum Mode)

When the hardware is in drum pad mode, pads transmit on **channel 9** with notes **64-127**:

```
Hardware layout (4x4 bottom-left quadrant):
Top row:    88 89 90 91
Row 2:      80 81 82 83
Row 3:      72 73 74 75
Bottom row: 64 65 66 67

Formula: note = 64 + column + row * 8
  (row 0 = bottom, row 3 = top)
```

LED feedback for drum pads is also sent on channel 9. The status byte is `0x99` (Note On, channel 9).

---

## Skin and LED System

### RGB LED Architecture

The APC Mini MK2 uses **velocity values** to select colors and **MIDI channels** to select brightness/effects:

| MIDI Channel (zero-indexed) | Effect |
|------------------------------|--------|
| 0 | 10% brightness |
| 1 | Half brightness (50%) |
| 5 | Full brightness (100%) |
| 9 | Pulse animation |
| 13 | Blink animation |

### Color Velocity Values

| Constant | Value | Color |
|----------|-------|-------|
| `OFF` | 0 | LED off |
| `GREY` | 1 | Dim grey |
| `WHITE` | 3 | Bright white |
| `RED` | 5 | Red |
| `AMBER` | 9 | Orange/amber |
| `YELLOW` | 13 | Yellow |
| `GREEN` | 21 | Green |
| `OCEAN` | 41 | Cyan/teal |
| `BLUE` | 45 | Blue |

### MK2Color Class Hierarchy

```
_Framework.ButtonElement.Color
  └── MK2Color(color_value, channel)
        ├── MK2Pulse(color_value)    # channel = 9 (pulse)
        └── MK2Blink(color_value)    # channel = 13 (blink)
```

`MK2Color.draw(interface)` calls `interface.send_value(color_value, force=True, channel=channel)` to send a note-on with the specified velocity on the specified MIDI channel.

### Skin Definitions

Three skins are created and used for different control groups:

| Skin | Created By | Used For |
|------|-----------|----------|
| `_color_skin` | `make_mk2_skin()` → `Skin(MK2Colors)` | Pad grid, scene buttons |
| `_default_skin` | `make_default_skin()` → `Skin(MK2Colors)` | General use (same as color) |
| `_stop_button_skin` | `make_mk2_stop_button_skin()` → `Skin(StopButtons)` | Track buttons (bottom row) |

**`MK2Colors` skin classes:**

| Class | States | Used By |
|-------|--------|---------|
| `DefaultButton` | On (white), Off, Disabled | Generic buttons |
| `Session` | ClipStopped (amber), ClipStarted (green pulse), ClipRecording (red pulse), ClipTriggeredPlay (green blink), ClipTriggeredRecord (red blink), ClipEmpty, Scene, SceneTriggered (green blink), StopClip (white), StopClipTriggered (green blink) | Session component |
| `Zooming` | Selected (amber), Stopped (red), Playing (green), Empty | Zooming component (defined but unused in this script) |
| `DrumGroup` | PadEmpty, PadFilled (yellow), PadSelected (blue), PadSelectedNotSoloed (ocean), PadMuted (amber), PadMutedSelected (blue), PadSoloed (green), PadSoloedSelected (ocean), PadAction (red) | Drum group (defined in skin but LED feedback uses direct MIDI instead) |

**`StopButtons` skin** is a minimal skin for the bottom track buttons, containing only `DefaultButton` and `Session.StopClip` / `Session.StopClipTriggered` states.

> **Note:** The `DrumGroup` skin colors are defined but not used by the `DrumGroupComponent`. The drum group sends LED feedback via direct MIDI (`_send_led()`) rather than through the framework's skin system. This is because drum pad LEDs need to be sent on channel 9 (the hardware drum LED channel), which the standard `ButtonElement` skin path doesn't support.

---

## Drum Group Internals

### Pad Translation Table

The drum group sets up a 4x4 pad translation table mapping hardware notes to the drum rack grid:

```python
def _build_pad_translations(self):
    translations = []
    for hw_row in range(4):
        grid_row = 3 - hw_row           # Flip rows
        for col in range(4):
            hw_note = 64 + col + hw_row * 8
            translations.append((col, grid_row, hw_note, channel))
    return tuple(translations)
```

The row flip ensures hardware bottom row (notes 64-67) maps to grid row 3 (visual bottom in Ableton's drum rack view), matching user expectations where low notes are at the bottom.

Translations are applied via `set_pad_translations()` (injected by the framework) and the MIDI map is rebuilt with `request_rebuild_midi_map()`.

### LED Feedback (Direct MIDI)

Drum pad LEDs bypass the framework's `ButtonElement` system entirely. Instead, `_send_led()` sends raw MIDI:

```python
def _send_led(self, note, color):
    self._send_midi_fn((0x99, note, color))  # Note On, channel 9
```

This is necessary because:
1. The hardware only displays drum pad LEDs on channel 9
2. The framework's skin system sends on channel 0 by default
3. The drum pad `ButtonElement`s are managed by the session component (for clip launching), not the drum group

### LED Color Logic

```python
def _color_for_pad(self, pad):
    has_content = len(pad.chains) > 0
    if not has_content: return OFF       # 0
    if pad.solo:        return GREEN     # 21
    if pad.mute:        return AMBER     # 9
    return YELLOW                        # 13
```

Priority order: empty > solo > mute > filled.

### Fallback States

- **No drum device / no visible pads:** All 16 pad LEDs show static YELLOW
- **Disconnect:** All 16 pad LEDs are turned OFF

### Scrolling

Scroll position is managed by the Live API (`drum_group_device.view.drum_pads_scroll_position`):

- Range: 0 to 28
- Step size: 4 (one row of pads)
- Scroll up increases position, scroll down decreases
- The `_on_drum_pads_scroll_position_changed` listener fires when position changes, triggering LED refresh

### Listener Registration

Per-pad listeners for solo/mute changes use `subject_slot_group`:

```python
@subject_slot_group(u'solo')
def _on_solo_changed(self, pad):
    self._update_led_feedback()

@subject_slot_group(u'mute')
def _on_mute_changed(self, pad):
    self._update_led_feedback()
```

`replace_subjects()` is called whenever visible pads change to re-register listeners on the new pad set.

---

## Mixer and Channel Strip

### MixerComponent

Extends `_APC.MixerComponent` with:

1. **Return track inclusion** - The `_APC.MixerComponent` base class includes return tracks in its strip layout. Faders can control return track volume/pan/sends when the session view is scrolled to show return tracks.

2. **Send index auto-initialization:**
   ```python
   def on_num_sends_changed(self):
       if self.send_index is None and self.num_sends > 0:
           self.send_index = 0
   ```
   This callback is invoked by the framework when return tracks are added/removed. It ensures the send index is set to 0 (Send A) the first time sends become available, preventing a `None` index.

### ChanStripComponent

Extends `_APC.ChanStripComponent` with one override:

```python
def __init__(self, *a, **k):
    self.reset_button_on_exchange = nop
    super(ChanStripComponent, self).__init__(*a, **k)
```

`reset_button_on_exchange` is set to `nop` (a no-op function from `_Framework.Util`) **before** `super().__init__()`. This suppresses the base class's behavior of resetting button states when a channel strip exchanges its track assignment. Without this, switching between track button modes (solo, mute, arm, etc.) causes visual glitches as the base class tries to reset buttons during the mode transition.

---

## Send Toggle Component

A minimal component that cycles through available send buses:

```python
class SendToggleComponent(ControlSurfaceComponent):
    toggle_control = ButtonControl()

    def __init__(self, mixer, *args, **kwargs):
        super(SendToggleComponent, self).__init__(*args, **kwargs)
        self.mixer = mixer
        self.last_number_of_sends = self.mixer.num_sends
        self.set_toggle_button = self.toggle_control.set_control_element

    def inc_send_index(self):
        if self.mixer.num_sends:
            self.mixer.send_index = (self.mixer.send_index + 1) % self.mixer.num_sends

    @toggle_control.pressed
    def toggle_button_pressed(self, _button):
        self.inc_send_index()
```

Key details:
- Uses `ButtonControl` decorator pattern (modern `_Framework` style) instead of `subject_slot`
- The `set_toggle_button` property is aliased to `toggle_control.set_control_element` for use in `Layer` definitions
- Wraparound: send index cycles `0 → 1 → ... → N-1 → 0`
- The component is part of the `send` fader mode and is only active when send mode is selected
- Created with `priority=1` in its layer so it captures the send button press before the `ModesComponent` (which would just re-select the already-active send mode)

> **Note:** `last_number_of_sends` is stored in `__init__` but never read. It may be a leftover from the `APC_Key_25` reference implementation.

---

## Button and Control Creation

### Factory Functions

```python
def make_button(channel, identifier, skin=None, **k):
    return ButtonElement(True, MIDI_NOTE_TYPE, channel, identifier, skin=skin, **k)

def make_slider(channel, identifier, **k):
    return SliderElement(MIDI_CC_TYPE, channel, identifier, **k)
```

- `ButtonElement(True, ...)` - The first `True` parameter means the button is momentary (sends note-on on press, note-off on release)
- All buttons are created on channel 0, with skins assigned based on their role

### Partial Application

Controls are created using `functools.partial` to preset the skin:

```python
make_color_button = partial(make_button, skin=self._color_skin)
make_stop_button = partial(make_button, skin=self._stop_button_skin)
```

### Naming Convention

All controls receive descriptive names for debug logging:

| Pattern | Example | Used For |
|---------|---------|----------|
| `Shift_Button` | `Shift_Button` | Shift modifier |
| `%d_Clip_%d_Button` | `3_Clip_5_Button` | Pad grid (track_clip) |
| `Scene_Launch_%d` | `Scene_Launch_1` | Scene buttons (1-indexed) |
| `Track_Button_%d` | `Track_Button_1` | Bottom row buttons (1-indexed) |
| `Fader_%d` | `Fader_1` | Channel faders (1-indexed) |
| `Master_Fader` | `Master_Fader` | Master fader |

### wrap_matrix Helper

Converts a flat list of controls into a `ButtonMatrixElement` with a single row:

```python
@classmethod
def wrap_matrix(cls, control_list, wrapper=nop):
    return ButtonMatrixElement(rows=[list(map(wrapper, control_list))])
```

This is used whenever the framework expects a matrix (e.g., `stop_track_clip_buttons`, `volume_controls`) but we have a flat list of controls.

---

## Priority System

The framework uses numeric priorities to resolve conflicts when multiple components want the same control:

| Component | Priority | Controls |
|-----------|----------|----------|
| Session | 0 (default) | Up/Down/Left/Right navigation, scene buttons, clip matrix |
| Drum Group Layer | 1 | Up/Down navigation (scroll_up_button, scroll_down_button) |
| SendToggleComponent Layer | 1 | Send button (toggle_button) |

**How it works:**
- When the drum group is enabled (track has a drum rack), it grabs the Up/Down buttons from the session component because its layer has `priority=1` vs the session's default `priority=0`
- When the drum group is disabled (no drum rack), it releases the buttons and they fall back to the session component automatically
- The `SendToggleComponent` uses `priority=1` to intercept the send button press before `ModesComponent` when already in send mode, allowing repeated presses to cycle sends

---

## Pad Mode SysEx Detection

The APC Mini MK2 hardware sends a SysEx message when the user switches pad modes using the hardware button:

```
Format: F0 47 7F 4F 62 00 01 <mode> F7
         │  │   │  │  │      │
         │  │   │  │  │      └── Mode byte
         │  │   │  │  └── Pad mode message ID
         │  │   │  └── Product ID (0x4F = 79)
         │  │   └── All devices
         │  └── Manufacturer ID (0x47 = 71, Akai)
         └── SysEx start

Mode values:
  0 = Session (clip launch grid)
  1 = Note (keyboard/scale mode)
  2 = Drum (4x4 drum pad mode)
  3 = Note Edit
```

Detection in `receive_midi()`:

```python
def receive_midi(self, midi_bytes):
    if len(midi_bytes) == 9 and midi_bytes[0] == 240:
        if tuple(midi_bytes[:7]) == PAD_MODE_SYSEX_HEADER:
            pad_mode = midi_bytes[7]
            self._current_pad_mode = pad_mode
            self._update_pad_mode_leds()
            if pad_mode == PAD_MODE_DRUM:
                self._drum_group.refresh_led_feedback()
    super(APC_mini_mk2, self).receive_midi(midi_bytes)
```

When drum mode is entered, `refresh_led_feedback()` is called to resend all drum pad LED colors since the hardware may have cleared them during the mode switch.

Pad mode indicator LEDs (Scene buttons 6-7) are updated via direct MIDI on channel 5 (full brightness):

```python
def _update_pad_mode_leds(self):
    drum_color = GREEN if self._current_pad_mode == PAD_MODE_DRUM else OFF
    note_color = GREEN if self._current_pad_mode == PAD_MODE_NOTE else OFF
    self._send_midi((0x90 | FULL_BRIGHTNESS_CHANNEL, 117, drum_color))
    self._send_midi((0x90 | FULL_BRIGHTNESS_CHANNEL, 118, note_color))
```

---

## Python 2.7 Constraints

Ableton Live 10 embeds Python 2.7. All code must follow these rules:

| Feature | Python 2.7 | Python 3 Equivalent |
|---------|------------|---------------------|
| Range loops | `xrange()` | `range()` |
| Super calls | `super(ClassName, self).method()` | `super().method()` |
| String formatting | `u'text %s' % var` or `.format()` | f-strings |
| String literals | `u'string'` prefix | Plain `'string'` |
| Future imports | Required: `absolute_import, print_function, unicode_literals` | Not needed |
| `map()` | Returns a list | Returns an iterator |

Every `.py` file must start with:
```python
from __future__ import absolute_import, print_function, unicode_literals
```

---

## Debugging

### Log Output

Use `self.log_message(u'text')` anywhere in the control surface class. Output goes to:

- **Windows:** `%AppData%\Ableton\Live 10\Preferences\Log.txt`
- **macOS:** `~/Library/Preferences/Ableton/Live 10/Log.txt`

Search for `APC mini mk2` or `RemoteScriptError` in the log.

### Syntax Check (Without Ableton)

```bash
python -c "import py_compile; py_compile.compile('APC_mini_mk2/APC_mini_mk2.py')"
```

This only checks syntax, not import resolution (since `_Framework` is unavailable outside Ableton).

### Common Issues

| Symptom | Likely Cause |
|---------|-------------|
| Script doesn't load | Syntax error, missing `__init__.py`, folder name mismatch |
| `RemoteScriptError` in log | Runtime error in the script (check traceback) |
| LEDs don't update | Output port not set, `Remote` not enabled, skin misconfiguration |
| Buttons unresponsive | Control not registered in any layer, wrong MIDI note/channel |
| Drum pads don't light up | Not in drum pad mode, no drum rack on track, `_send_midi_fn` is None |
| Mode switch causes glitch | Missing `reset_button_on_exchange = nop` or priority conflict |

## Disclaimer

This software is provided "as is", without warranty of any kind. The author is not responsible for any damage to your computer, Ableton Live installation, or any other problems that may occur from using this script. Use at your own risk.
