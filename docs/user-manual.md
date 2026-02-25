# APC Mini MK2 - User Manual

Complete user manual for the APC Mini MK2 Ableton Live 10 MIDI Remote Script.

---

## Table of Contents

- [Getting Started](#getting-started)
- [Controller Layout Overview](#controller-layout-overview)
- [Clip Launch Grid](#clip-launch-grid)
- [Scene Launch Buttons](#scene-launch-buttons)
- [Track Buttons](#track-buttons)
- [Faders](#faders)
- [Shift Button](#shift-button)
- [Session Navigation](#session-navigation)
- [Fader Modes](#fader-modes)
- [Track Button Modes](#track-button-modes)
- [Drum Rack Mode](#drum-rack-mode)
- [Pad Mode Indicators](#pad-mode-indicators)
- [LED Color Reference](#led-color-reference)
- [Complete Button Reference](#complete-button-reference)
- [Known Limitations](#known-limitations)
- [Troubleshooting](#troubleshooting)

---

## Getting Started

After [installing the script](../README.md#installation-windows), connect your APC Mini MK2 via USB and configure it in Ableton Live:

1. Go to **Options > Preferences > Link MIDI**
2. Under **Control Surface**, select **APC_mini_mk2**
3. Set **Input** to "APC mini mk2"
4. Set **Output** to "APC mini mk2"
5. Enable **Track** and **Remote** for both input and output MIDI ports

The controller will perform a handshake with Ableton and all LEDs will update to reflect your current session.

---

## Controller Layout Overview

```
┌──────────────────────────────────────────────────┐
│                                                  │
│   8x8 Clip Launch Pad Grid              Scene    │
│   (Notes 0-63)                          Launch   │
│                                         Buttons  │
│   Rows: 8 scenes                        (right)  │
│   Columns: 8 tracks                              │
│                                                  │
│                                                  │
│                                                  │
├──────────────────────────────────────────────────┤
│  Track Buttons (bottom row)              [SHIFT] │
├──────────────────────────────────────────────────┤
│  Fader 1-8                          Master Fader │
└──────────────────────────────────────────────────┘
```

---

## Clip Launch Grid

The 8x8 pad grid controls clip launching in Ableton's Session View.

**Actions:**
- **Press a pad** - Launch the clip in that slot
- **Press an empty pad** - Stop the clip on that track
- **Shift + Press a pad** - Select the clip slot (without launching)

**LED Colors:**
| LED State | Meaning |
|-----------|---------|
| Amber (steady) | Clip stopped |
| Green (pulsing) | Clip playing |
| Red (pulsing) | Clip recording |
| Green (blinking) | Clip triggered for playback |
| Red (blinking) | Clip triggered for recording |
| Off | Empty slot |

---

## Scene Launch Buttons

The 8 buttons on the right column launch entire scenes (all clips in a row simultaneously).

**Actions:**
- **Press a scene button** - Launch that scene

**LED Colors:**
| LED State | Meaning |
|-----------|---------|
| Green (blinking) | Scene triggered |
| Off | Idle / no scene |

---

## Track Buttons

The 8 buttons at the bottom row have multiple functions depending on the active mode (see [Track Button Modes](#track-button-modes)).

**Default mode: Clip Stop**
- Press a track button to stop the clip playing on that track.

**LED Colors (Clip Stop mode):**
| LED State | Meaning |
|-----------|---------|
| White (steady) | Track has a playing clip (press to stop) |
| Green (blinking) | Stop triggered |
| Off | No clip playing on this track |

---

## Faders

The 8 channel faders and 1 master fader control various parameters depending on the active fader mode.

- **Faders 1-8** - Control parameters for the 8 visible tracks (mode-dependent)
- **Master Fader** - Always controls master track volume, regardless of fader mode

---

## Shift Button

The **Shift** button (bottom-right) is a momentary modifier. Hold it while pressing other buttons to access secondary functions:

- **Shift + Track Buttons 1-4** - Switch fader mode
- **Shift + Track Buttons 5-8** - Navigate the session grid
- **Shift + Scene Buttons 1-5** - Switch track button mode
- **Shift + Scene Button 8** - Stop all clips

---

## Session Navigation

Navigate around your Ableton session to access tracks and scenes beyond the visible 8x8 grid.

| Shortcut | Action |
|----------|--------|
| **Shift + Track 5** | Move session view **up** (earlier scenes) |
| **Shift + Track 6** | Move session view **down** (later scenes) |
| **Shift + Track 7** | Move session view **left** (earlier tracks) |
| **Shift + Track 8** | Move session view **right** (later tracks) |

The session highlight rectangle in Ableton's Session View updates to show which 8x8 area is currently controlled.

> **Note:** When a drum rack is active on the selected track, the Up/Down buttons are repurposed for [drum pad scrolling](#drum-rack-mode) instead of session navigation. Left/Right navigation remains unchanged.

---

## Fader Modes

Switch what the 8 channel faders control. Hold **Shift** and press a track button to change mode.

| Shortcut | Mode | Faders Control |
|----------|------|----------------|
| **Shift + Track 1** | **Volume** | Track volume levels (default) |
| **Shift + Track 2** | **Pan** | Track panning (left/right) |
| **Shift + Track 3** | **Send** | Send levels for the active send bus |
| **Shift + Track 4** | **Device** | Parameters of the selected device |

### Volume Mode (Default)
Each fader controls the volume of its corresponding track.

### Pan Mode
Each fader controls the panning of its corresponding track. Center position = center pan.

### Send Mode
Each fader controls the send level for the currently selected send bus (e.g., Send A, Send B).

**Cycling Sends:** Press **Shift + Track 3** again while already in Send mode to cycle to the next send bus. For example:
- First press: Switch to Send mode (Send A)
- Second press: Cycle to Send B
- Third press: Cycle to Send C
- ...and so on, wrapping back to Send A after the last send

The send index is automatically initialized when sends are first available.

### Device Mode
Each fader controls a parameter of the currently selected device (effect/instrument) on the selected track. Device selection follows track selection automatically - when you select a new track, the faders update to control that track's selected device.

---

## Track Button Modes

Switch the function of the 8 bottom track buttons. Hold **Shift** and press a scene button to change mode.

| Shortcut | Mode | Track Buttons Function |
|----------|------|----------------------|
| **Shift + Scene 1** | **Clip Stop** | Stop playing clip on each track (default) |
| **Shift + Scene 2** | **Solo** | Solo/unsolo each track |
| **Shift + Scene 3** | **Mute** | Mute/unmute each track |
| **Shift + Scene 4** | **Arm** | Arm/disarm each track for recording |
| **Shift + Scene 5** | **Select** | Select a track |

### Clip Stop Mode (Default)
Press a track button to stop the clip currently playing on that track. LED shows white when a clip is playing and can be stopped.

### Solo Mode
Press a track button to toggle solo on/off for that track.

### Mute Mode
Press a track button to toggle mute on/off for that track. Mute feedback is inverted: the LED lights up when the track is **not** muted (active).

### Arm Mode
Press a track button to toggle recording arm on/off for that track.

### Select Mode
Press a track button to select that track as the active track. This affects which track's device parameters are shown in Device fader mode.

### Stop All Clips

| Shortcut | Action |
|----------|--------|
| **Shift + Scene 8** | Stop all clips across all tracks |

---

## Drum Rack Mode

When you select a track that contains a **Drum Rack** device, the controller automatically enables drum rack integration.

### How It Works

1. Select a track with a Drum Rack instrument
2. Switch the hardware to **Drum pad mode** using the APC Mini MK2's built-in pad mode button
3. The 4x4 drum pad area (bottom-left quarter of the pad grid) becomes playable
4. LED feedback shows the state of each drum pad

### Drum Pad LED Colors

| LED Color | Meaning |
|-----------|---------|
| Yellow | Pad has content (chains/samples loaded) |
| Green | Pad is soloed |
| Amber | Pad is muted |
| Off | Pad is empty |

### Scrolling Drum Pads

While a drum rack is active, the session navigation Up/Down buttons are repurposed for drum pad scrolling:

| Shortcut | Action |
|----------|--------|
| **Shift + Track 5** | Scroll drum pads **up** by 4 notes |
| **Shift + Track 6** | Scroll drum pads **down** by 4 notes |

This lets you access all 128 MIDI notes in the drum rack, 16 pads at a time (4x4 grid). The scroll range is 0-28 (in steps of 4).

### Automatic Behavior

- **Track switching:** When you switch to a track with a drum rack, drum mode activates automatically. When you switch away, it deactivates.
- **Device changes:** If you add or remove a drum rack from the selected track, the mode updates accordingly.
- **LED refresh:** When you switch the hardware into drum pad mode, the LED state is automatically refreshed to show current pad states.

---

## Pad Mode Indicators

The APC Mini MK2 hardware supports multiple pad modes (Session, Drum, Note). Scene buttons 6 and 7 serve as visual indicators:

| Button | Lights Up When |
|--------|---------------|
| Scene Button 6 (Note 117) | Drum pad mode is active |
| Scene Button 7 (Note 118) | Note mode is active |

These LEDs turn green when their respective mode is active and turn off otherwise. The mode is detected via SysEx messages from the hardware.

> **Known Limitation:** These indicator LEDs may be intermittently overwritten by the Session component's LED updates. See [Known Limitations](#known-limitations).

---

## LED Color Reference

The APC Mini MK2 uses RGB LEDs with velocity-based colors and channel-based effects.

### Colors

| Color | Description |
|-------|-------------|
| Off | LED not lit |
| Grey | Dim grey |
| White | Bright white |
| Red | Red |
| Amber | Orange/amber |
| Yellow | Yellow |
| Green | Green |
| Ocean | Cyan/teal |
| Blue | Blue |

### LED Effects

| Effect | Description |
|--------|-------------|
| Steady | Constant color (full brightness) |
| Pulsing | Smooth fade in/out animation |
| Blinking | Rapid on/off flashing |

---

## Complete Button Reference

### Direct Functions (No Shift)

| Control | MIDI | Function |
|---------|------|----------|
| Pad Grid (8x8) | Notes 0-63 | Launch/stop clips |
| Scene Buttons 1-8 | Notes 112-119 | Launch scenes |
| Track Buttons 1-8 | Notes 100-107 | Mode-dependent (default: clip stop) |
| Faders 1-8 | CC 48-55 | Mode-dependent (default: volume) |
| Master Fader | CC 56 | Master volume (always) |
| Shift | Note 122 | Hold for secondary functions |

### Shift + Track Buttons

| Shortcut | MIDI | Function |
|----------|------|----------|
| Shift + Track 1 | Note 100 | Fader mode: Volume |
| Shift + Track 2 | Note 101 | Fader mode: Pan |
| Shift + Track 3 | Note 102 | Fader mode: Send (repeat to cycle) |
| Shift + Track 4 | Note 103 | Fader mode: Device |
| Shift + Track 5 | Note 104 | Session/Drum scroll Up |
| Shift + Track 6 | Note 105 | Session/Drum scroll Down |
| Shift + Track 7 | Note 106 | Session Left |
| Shift + Track 8 | Note 107 | Session Right |

### Shift + Scene Buttons

| Shortcut | MIDI | Function |
|----------|------|----------|
| Shift + Scene 1 | Note 112 | Track mode: Clip Stop |
| Shift + Scene 2 | Note 113 | Track mode: Solo |
| Shift + Scene 3 | Note 114 | Track mode: Mute |
| Shift + Scene 4 | Note 115 | Track mode: Arm |
| Shift + Scene 5 | Note 116 | Track mode: Select |
| Shift + Scene 6 | Note 117 | (Unused - Drum mode indicator) |
| Shift + Scene 7 | Note 118 | (Unused - Note mode indicator) |
| Shift + Scene 8 | Note 119 | Stop All Clips |

---

## Known Limitations

### Pad Mode Indicator LEDs
The Drum (Scene 6) and Note (Scene 7) pad mode indicator LEDs do not reliably stay lit. The Session component owns all 8 scene launch buttons and continuously sends its own LED state, overwriting manual LED updates.

### Select Mode Track LED
In Select mode, the LED indicator on track buttons does not dynamically update when the selected track changes. The correct LED state is shown when entering or re-entering select mode, but pressing a different track button won't move the LED highlight immediately. This is due to Live 10's framework using `turn_on()`/`turn_off()` internally, which sends on MIDI channel 0 (10% brightness - nearly invisible on the MK2's RGB LEDs).

---

## Troubleshooting

### Controller not detected
- Ensure the folder is named exactly `APC_mini_mk2` (case-sensitive)
- Make sure the folder contains `__init__.py`
- Restart Ableton after copying the files
- Check that the controller is connected via USB and recognized by the OS

### No LED feedback
- Verify that the Output port is set to "APC mini mk2" in Preferences
- Check that **Remote** is enabled for the output port

### Faders not responding
- Make sure the correct fader mode is selected (Shift + Track 1-4)
- In Device mode, ensure a device is selected on the current track

### Drum pads not working
- Verify the selected track contains a Drum Rack
- Switch the hardware to Drum pad mode using the APC Mini MK2's built-in mode button
- Check that the drum rack has pads with loaded samples

### Send faders not working
- Ensure your session has at least one return track (Send A, Send B, etc.)
- Press Shift + Track 3 to enter Send mode, then press again to cycle through available sends

### Checking Logs
- **Windows:** `%AppData%\Ableton\Live 10\Preferences\Log.txt`
- **macOS:** `~/Library/Preferences/Ableton/Live 10/Log.txt`

Look for lines containing `APC mini mk2` to see script status messages.

## Disclaimer

This software is provided "as is", without warranty of any kind. The author is not responsible for any damage to your computer, Ableton Live installation, or any other problems that may occur from using this script. Use at your own risk.
