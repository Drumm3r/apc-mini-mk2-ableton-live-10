# APC Mini MK2 - Ableton Live 10 Control Surface Script

Custom MIDI Remote Script that makes the **Akai APC Mini MK2** controller fully functional with **Ableton Live 10 Suite**.

The APC Mini MK2 is officially supported only from Ableton Live 11 onwards. This script provides compatibility with Live 10 using its built-in `_Framework` and `_APC` control surface APIs.

## Features

- **8x8 Clip Launch Grid** with RGB LED feedback (colors reflect clip states)
- **Scene Launch** (8 scenes) with status LEDs
- **Session Navigation** via Shift + Track Buttons
- **Multi-Mode Track Buttons**: Clip Stop, Solo, Mute, Arm, Track Select
- **Multi-Mode Faders**: Volume, Pan, Send (with send index cycling), Device Parameters
- **Master Fader** for master volume control
- **Shift Modifier** for accessing all secondary functions
- **Drum Rack Integration** with LED feedback and pad scrolling

For a complete guide on all functions, see the **[User Manual](docs/user-manual.md)**.
For technical internals and architecture, see the **[Developer Guide](docs/developer-guide.md)**.

## Installation (Windows)

1. Download or clone this repository
2. Copy the `APC_mini_mk2/` folder to one of these locations:
   - **Recommended:** `C:\Users\<YourUsername>\Documents\Ableton\User Library\Remote Scripts\`
     > If the `Remote Scripts` folder doesn't exist, create it manually. This is normal — Ableton recognizes it automatically once created (requires Live 10.1.13+).
   - **Alternative:** `C:\ProgramData\Ableton\Live 10 Suite\Resources\MIDI Remote Scripts\`
3. Start (or restart) Ableton Live 10
4. Go to **Options > Preferences > Link MIDI**
5. Under **Control Surface**, select **APC_mini_mk2**
6. Set **Input** to "APC mini mk2"
7. Set **Output** to "APC mini mk2"
8. Enable **Track** and **Remote** for both MIDI input and output ports

### Installation (macOS)

Copy the `APC_mini_mk2/` folder to:
- `~/Music/Ableton/User Library/Remote Scripts/`
  > Create the `Remote Scripts` folder if it doesn't exist.
- Or: `/Applications/Ableton Live 10 Suite.app/Contents/App-Resources/MIDI Remote Scripts/`

## Button Mapping

### Default Mode
| Control | Function |
|---------|----------|
| Pad Grid (8x8) | Launch/stop clips |
| Scene Buttons (right) | Launch scenes |
| Track Buttons (bottom) | Stop track clips (default mode) |
| Faders 1-8 | Track volume (default mode) |
| Master Fader | Master volume |

### Shift + Track Buttons (Fader Modes)
| Button | Fader Mode |
|--------|-----------|
| Shift + Track 1 | Volume |
| Shift + Track 2 | Pan |
| Shift + Track 3 | Send (press again to cycle sends) |
| Shift + Track 4 | Device Parameters |

### Shift + Track Buttons (Navigation)
| Button | Action |
|--------|--------|
| Shift + Track 5 | Session Up |
| Shift + Track 6 | Session Down |
| Shift + Track 7 | Session Left |
| Shift + Track 8 | Session Right |

### Shift + Scene Buttons (Track Button Modes)
| Button | Track Button Mode |
|--------|------------------|
| Shift + Scene 1 | Clip Stop |
| Shift + Scene 2 | Solo |
| Shift + Scene 3 | Mute |
| Shift + Scene 4 | Arm |
| Shift + Scene 5 | Track Select |
| Shift + Scene 8 | Stop All Clips |

## Known Limitations

- **Pad mode indicator LEDs (Scene buttons 6-7):** The Drum (note 117) and Note (note 118) pad mode buttons do not light up green when their respective mode is active. The SessionComponent owns all 8 scene launch buttons and continuously sends its own LED state, overwriting any manual LED updates. Attempts to intercept outgoing MIDI via `_send_midi` override were unsuccessful — the framework's LED update path appears to bypass the override in practice despite being in the call chain theoretically. A robust fix would likely require restructuring how scene buttons are assigned to the session (e.g., dynamically removing buttons 5-6 from the session layer in non-session modes), which is a significant architectural change.

- **Select mode track LED:** In select mode (Shift + Scene 5), the LED indicator on the track buttons does not dynamically update when the selected track changes. The correct LED state is shown when entering or re-entering select mode, but pressing a track button to select a different track won't move the LED highlight immediately. This is due to Ableton Live 10's `_Framework` using `turn_on()`/`turn_off()` internally, which sends on MIDI channel 0 (10% brightness, nearly invisible on the MK2's RGB LEDs).

## Troubleshooting

### Controller not detected
- Ensure the folder is named exactly `APC_mini_mk2` (case-sensitive)
- Make sure the folder contains `__init__.py`
- Restart Ableton after copying the files
- Check that the controller is connected via USB and recognized by the OS

### No LED feedback
- Verify that the Output port is set to "APC mini mk2" in Preferences
- Check that Remote is enabled for the output port

### Checking logs
- **Windows:** `%AppData%\Ableton\Live 10\Preferences\Log.txt`
- **macOS:** `~/Library/Preferences/Ableton/Live 10/Log.txt`

Look for lines containing "APC mini mk2" to see script status messages.

## Technical Details

- **Python Version:** 2.7 (Ableton Live 10's embedded Python)
- **API:** `_Framework` + `_APC` control surface libraries
- **Base Classes:** `_APC.APC` (handshake protocol) + `_Framework.ControlSurface.OptimizedControlSurface`
- **Vendor ID:** 2536 (Akai Professional)
- **Product ID:** 79 (APC Mini MK2)

## Disclaimer

This software is provided "as is", without warranty of any kind. The author is not responsible for any damage to your computer, Ableton Live installation, or any other problems that may occur from using this script. Use at your own risk.

## License

MIT License - see [LICENSE](LICENSE)
