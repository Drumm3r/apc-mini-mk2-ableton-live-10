# APC Mini MK2 - Entwicklerhandbuch

Technische Referenz für Entwickler, die dieses MIDI Remote Script verstehen, modifizieren oder erweitern möchten.

---

## Inhaltsverzeichnis

- [Architektur-Überblick](#architektur-überblick)
- [Klassenhierarchie](#klassenhierarchie)
- [Dateireferenz](#dateireferenz)
- [Hardware-Handshake-Protokoll](#hardware-handshake-protokoll)
- [APC-Protokoll-Overrides](#apc-protokoll-overrides)
- [Komponenten-Lebenszyklus](#komponenten-lebenszyklus)
- [Framework-Patterns](#framework-patterns)
- [MIDI-Protokoll-Details](#midi-protokoll-details)
- [Skin- und LED-System](#skin--und-led-system)
- [Drum-Group-Interna](#drum-group-interna)
- [Mixer und Channel Strip](#mixer-und-channel-strip)
- [Send Toggle Component](#send-toggle-component)
- [Button- und Control-Erstellung](#button--und-control-erstellung)
- [Prioritäts-System](#prioritäts-system)
- [Pad-Modus-SysEx-Erkennung](#pad-modus-sysex-erkennung)
- [Python 2.7 Einschränkungen](#python-27-einschränkungen)
- [Debugging](#debugging)

---

## Architektur-Überblick

Das Script ist ein benutzerdefiniertes MIDI Remote Script für Ableton Live 10, das den APC Mini MK2 (offiziell erst ab Live 11) über die `_Framework`- und `_APC`-APIs von Live 10 nutzbar macht.

```
Ableton Live 10
  └── _Framework (ControlSurface, Layer, Session, Modes, ...)
  └── _APC (APC base class, MixerComponent, DeviceComponent, ...)
  └── APC_mini_mk2/ (dieses Script)
        ├── __init__.py              Einstiegspunkt
        ├── APC_mini_mk2.py          Haupt-Control-Surface-Klasse
        ├── SkinMK2.py               RGB-LED-Farb-/Skin-System
        ├── MixerComponent.py        Mixer mit Return-Tracks
        ├── SendToggleComponent.py   Send-Index-Durchschaltung
        └── DrumGroupComponent.py    Drum-Rack-Pad-Integration
```

Alle `_Framework`-, `_APC`- und `Live`-Imports sind nur innerhalb von Abletons eingebetteter Python-Laufzeitumgebung verfügbar. Das Script kann nicht außerhalb von Ableton ausgeführt oder getestet werden.

---

## Klassenhierarchie

```
_Framework.ControlSurface.OptimizedControlSurface
    │
_APC.APC
    │
    └── APC_mini_mk2  (Mehrfachvererbung von beiden)

_APC.MixerComponent ──► MixerComponent (benutzerdefiniert)
_APC.ChanStripComponent ──► ChanStripComponent (benutzerdefiniert)
_Framework.ControlSurfaceComponent ──► DrumGroupComponent
_Framework.ControlSurfaceComponent ──► SendToggleComponent
_Framework.Skin.Skin ◄── MK2Colors, StopButtons
_Framework.ButtonElement.Color ◄── MK2Color ◄── MK2Pulse, MK2Blink
```

`APC_mini_mk2` verwendet **Mehrfachvererbung** von sowohl `APC` (für das Akai-Handshake-Protokoll) als auch `OptimizedControlSurface` (für Framework-Performance-Optimierungen). Python 2's MRO löst Methodenaufrufe zuerst über `APC`, dann über `OptimizedControlSurface` auf.

---

## Dateireferenz

### `__init__.py`

Einstiegspunkt für Abletons Script-Loader. Exportiert:

- **`create_instance(c_instance)`** - Wird von Ableton aufgerufen, um die Control Surface zu erstellen. Gibt eine `APC_mini_mk2`-Instanz zurück.
- **`get_capabilities()`** - Gibt ein Dictionary zurück, das den Controller beschreibt (Vendor ID `2536`, Product ID `79`, Modellname `APC mini mk2`) sowie die Port-Konfiguration (Input: Notes/CC/Script/Remote, Output: Script/Remote).

### `APC_mini_mk2.py`

Haupt-Control-Surface-Klasse. Erstellt alle Controls, Komponenten und Modus-Konfigurationen in `__init__()` innerhalb eines `component_guard()`-Blocks.

### `SkinMK2.py`

Definiert das RGB-LED-Farbsystem über `MK2Color`-Unterklassen und Skin-Definitionen.

### `MixerComponent.py`

Benutzerdefinierter Mixer, der Return-Tracks einschließt und `reset_button_on_exchange` unterdrückt.

### `SendToggleComponent.py`

Schaltet durch Send-Indizes, wenn der Send-Modus-Button wiederholt gedrückt wird.

### `DrumGroupComponent.py`

Verwaltet Drum-Rack-Pad-Translations, LED-Feedback und Scrolling. Verwendet direkte MIDI-Ausgabe, um das Framework-LED-Management zu umgehen.

---

## Hardware-Handshake-Protokoll

Der APC Mini MK2 verwendet eine vereinfachte Version von Akais APC-Handshake.

### Ablauf

```
1. Ableton ruft refresh_state() auf
     └── _update_hardware()
           ├── set_highlighting_session_component(None)    # Session-Highlight deaktivieren
           ├── _set_components_enabled(False)               # Alle Komponenten deaktivieren
           └── _send_midi(F0 7E 00 06 01 F7)              # Universal SysEx Identity Request

2. Hardware antwortet mit Identity Reply
     └── receive_midi() → super().receive_midi()
           └── _on_identity_response(midi_bytes)
                 ├── Prüfe bytes[5] == 71 (0x47, Akai Hersteller-ID)
                 ├── Prüfe bytes[6] == 79 (0x4F, APC Mini MK2 Produkt-ID)
                 ├── _set_components_enabled(True)          # Alle Komponenten aktivieren
                 ├── set_highlighting_session_component(session)  # Session-Rechteck anzeigen
                 ├── _update_pad_mode_leds()                # Pad-Modus-Anzeigen setzen
                 └── log_message('Identity confirmed')
```

### SysEx-Nachrichten

| Richtung | Bytes | Beschreibung |
|----------|-------|-------------|
| Zur Hardware | `F0 7E 00 06 01 F7` | Universal Identity Request |
| Von Hardware | `F0 7E ... 47 4F ... F7` | Identity Reply (Hersteller 0x47, Produkt 0x4F) |

---

## APC-Protokoll-Overrides

Die `_APC.APC`-Basisklasse erwartet ein älteres APC-Protokoll. Mehrere Methoden werden überschrieben, um Features zu deaktivieren, die der MK2 nicht unterstützt:

| Methode | Override | Grund |
|---------|----------|-------|
| `_product_model_id_byte()` | Gibt `79` zurück | MK2 Produkt-ID (0x4F) |
| `_should_combine()` | Gibt `False` zurück | Deaktiviert den APC Session/Arrangement Combine-Modus |
| `_send_dongle_challenge()` | No-Op | MK2 hat keine Dongle-Authentifizierung |
| `_on_handshake_successful()` | No-Op | Nicht nötig, da Dongle umgangen wird |
| `_send_introduction_message()` | No-Op | MK2 versteht die Ableton-Modus-SysEx-Intro-Nachricht nicht, die ältere APCs erwarten |

---

## Komponenten-Lebenszyklus

### Initialisierung (`__init__`)

Alle Komponentenerstellung erfolgt innerhalb von `with self.component_guard():`, was Framework-Callbacks (z.B. Listener-Benachrichtigungen, LED-Updates) während des Setups unterdrückt, um partielle Zustandsprobleme zu vermeiden.

```python
with self.component_guard():
    self._create_controls()         # Alle MIDI-Elemente erstellen
    self._session = ...             # Session-Komponente (deaktiviert)
    self._mixer = ...               # Mixer-Komponente (deaktiviert)
    self._device = ...              # Device-Komponente (deaktiviert)
    self._session.set_mixer(...)    # Session mit Mixer verknüpfen
    self._drum_group = ...          # Drum-Group-Komponente (deaktiviert)
    self._encoder_modes = ...       # Fader-Modus-Umschalter (deaktiviert)
    self._track_modes = ...         # Track-Button-Modus-Umschalter (deaktiviert)
```

Alle Komponenten starten **deaktiviert** (`is_enabled=False`). Sie werden erst nach einer erfolgreichen Identity-Response der Hardware aktiviert.

### Aktivierung/Deaktivierung (`_set_components_enabled`)

Wird mit `True` nach dem Handshake und mit `False` bei Disconnect/Refresh aufgerufen:

```python
def _set_components_enabled(self, enable):
    with self.component_guard():
        self._session.set_enabled(enable)
        self._mixer.set_enabled(enable)
        self._device.set_enabled(enable)
        self._encoder_modes.set_enabled(enable)
        self._track_modes.set_enabled(enable)
        if enable:
            # Track-Änderungen abonnieren, Drum-Group-Check auslösen
            self._on_selected_track_changed.subject = self.song().view
            self._on_selected_track_changed()
        else:
            # Alle Listener abmelden, Drum-Group deaktivieren
            self._drum_group.set_enabled(False)
            self._on_selected_track_changed.subject = None
            self._on_devices_changed.subject = None
```

### Track-/Geräte-Änderungs-Listener

Zwei Listener verwalten die Drum-Group-Aktivierung:

1. **`_on_selected_track_changed`** - Wird ausgelöst, wenn der Benutzer einen anderen Track auswählt. Abonniert `_on_devices_changed` auf den neuen Track und ruft `_update_drum_group_device()` auf.
2. **`_on_devices_changed`** - Wird ausgelöst, wenn Geräte auf dem ausgewählten Track hinzugefügt/entfernt werden. Ruft `_update_drum_group_device()` auf.

`_update_drum_group_device()` durchsucht die Geräte des ausgewählten Tracks nach dem ersten, bei dem `device.can_have_drum_pads` `True` ist. Wenn gefunden, wird die Drum-Group mit diesem Gerät aktiviert. Andernfalls wird sie deaktiviert.

---

## Framework-Patterns

### Layer

`Layer` bindet Controls an Komponenten-Eigenschaften. Wenn eine Komponente aktiviert wird, "greift" sie sich die in ihrem Layer definierten Controls. Bei Deaktivierung gibt sie diese frei.

```python
# Session greift sich Scene-Buttons, Clip-Matrix, Navigations-Buttons
session = SessionComponent(
    layer=Layer(
        scene_launch_buttons=...,
        clip_launch_buttons=...,
        track_bank_left_button=...,
    )
)
```

### AddLayerMode

`AddLayerMode` umhüllt ein Komponente+Layer-Paar zur Verwendung mit `ModesComponent`. Wenn ein Modus ausgewählt wird, wird sein Layer zur Komponente hinzugefügt. Bei Abwahl wird der Layer entfernt.

```python
knob_modes.add_mode(u'volume', AddLayerMode(
    self._mixer, Layer(volume_controls=parameter_knobs_matrix)))
knob_modes.add_mode(u'pan', AddLayerMode(
    self._mixer, Layer(pan_controls=parameter_knobs_matrix)))
```

### ModesComponent

`ModesComponent` verwaltet sich gegenseitig ausschließende Modi. Jeder Modus hat einen Namen und einen oder mehrere `AddLayerMode`-Einträge. Das Setzen von `selected_mode` aktiviert die Layer dieses Modus und deaktiviert die Layer des vorherigen Modus.

Modus-Buttons werden über einen Layer auf dem `ModesComponent` selbst zugewiesen:

```python
knob_modes.layer = Layer(
    volume_button=self._volume_button,
    pan_button=self._pan_button,
    send_button=self._send_button,
    device_button=self._device_button,
)
```

Die Konvention lautet: Ein Button mit dem Namen `<mode_name>_button` wählt den Modus `<mode_name>`.

### ComboElement

`ComboElement` erstellt einen virtuellen Button, der nur auslöst, wenn ein Modifier gehalten wird:

```python
def make_shifted_button(self, button):
    return ComboElement(button, modifiers=[self._shift_button])
```

Der Shift-Button muss `resource_type=SharedResource` verwenden, damit mehrere `ComboElement`-Instanzen gleichzeitig darauf verweisen können. Ohne dies könnte nur eine Komponente den Shift-Button gleichzeitig "besitzen".

### subject_slot / subject_slot_group

Decorators zum Registrieren von Listenern auf Live-API-Objekten:

```python
@subject_slot(u'selected_track')
def _on_selected_track_changed(self):
    # Wird ausgelöst wenn song().view.selected_track sich ändert
    ...

@subject_slot_group(u'solo')
def _on_solo_changed(self, pad):
    # Wird ausgelöst wenn sich der Solo-Status eines registrierten Pads ändert
    ...
```

Die `.subject`-Eigenschaft steuert, welches Objekt beobachtet wird. Auf `None` setzen zum Abmelden.

### SimpleLayerOwner

Registriert unbenutzte Controls, um MIDI-Feedback zu verhindern. Ohne dies wären unbenutzte Buttons keiner Komponente zugeordnet und könnten unbehandelte MIDI-Nachrichten verursachen:

```python
self.register_disconnectable(SimpleLayerOwner(
    layer=Layer(_unused_buttons=self.wrap_matrix(self._unused_buttons))
))
```

### depends Decorator

Dependency Injection für vom Framework bereitgestellte Funktionen:

```python
@depends(set_pad_translations=None, request_rebuild_midi_map=None)
def __init__(self, ..., set_pad_translations=None, request_rebuild_midi_map=None, ...):
```

Das Framework injiziert `set_pad_translations` und `request_rebuild_midi_map` zur Konstruktionszeit.

---

## MIDI-Protokoll-Details

### Control-Mapping

| Element | MIDI-Typ | Kanal | Identifier |
|---------|----------|-------|------------|
| Pad Grid (8x8) | Note On/Off | 0 | 0-63 |
| Track-Buttons | Note On/Off | 0 | 100-107 |
| Scene Launch | Note On/Off | 0 | 112-119 |
| Shift | Note On/Off | 0 | 122 |
| Fader 1-8 | CC | 0 | 48-55 |
| Master Fader | CC | 0 | 56 |

### Pad-Grid-Notenberechnung

Noten sind so angeordnet, dass die oberste Reihe die höchsten Noten hat:

```
Formel: note = column + 8 * (7 - scene_index)

Row 0 (oben):   56 57 58 59 60 61 62 63
Row 1:          48 49 50 51 52 53 54 55
Row 2:          40 41 42 43 44 45 46 47
Row 3:          32 33 34 35 36 37 38 39
Row 4:          24 25 26 27 28 29 30 31
Row 5:          16 17 18 19 20 21 22 23
Row 6:           8  9 10 11 12 13 14 15
Row 7 (unten):   0  1  2  3  4  5  6  7
```

### Drum-Pad-MIDI (Hardware Drum-Modus)

Wenn die Hardware im Drum-Pad-Modus ist, senden die Pads auf **Kanal 9** mit den Noten **64-127**:

```
Hardware-Layout (4x4 unterer linker Quadrant):
Obere Reihe:  88 89 90 91
Reihe 2:      80 81 82 83
Reihe 3:      72 73 74 75
Untere Reihe: 64 65 66 67

Formel: note = 64 + column + row * 8
  (row 0 = unten, row 3 = oben)
```

LED-Feedback für Drum-Pads wird ebenfalls auf Kanal 9 gesendet. Das Status-Byte ist `0x99` (Note On, Kanal 9).

---

## Skin- und LED-System

### RGB-LED-Architektur

Der APC Mini MK2 verwendet **Velocity-Werte** zur Farbauswahl und **MIDI-Kanäle** zur Helligkeits-/Effektauswahl:

| MIDI-Kanal (nullindiziert) | Effekt |
|----------------------------|--------|
| 0 | 10% Helligkeit |
| 1 | Halbe Helligkeit (50%) |
| 5 | Volle Helligkeit (100%) |
| 9 | Puls-Animation |
| 13 | Blink-Animation |

### Farb-Velocity-Werte

| Konstante | Wert | Farbe |
|-----------|------|-------|
| `OFF` | 0 | LED aus |
| `GREY` | 1 | Schwaches Grau |
| `WHITE` | 3 | Helles Weiß |
| `RED` | 5 | Rot |
| `AMBER` | 9 | Orange/Amber |
| `YELLOW` | 13 | Gelb |
| `GREEN` | 21 | Grün |
| `OCEAN` | 41 | Cyan/Türkis |
| `BLUE` | 45 | Blau |

### MK2Color-Klassenhierarchie

```
_Framework.ButtonElement.Color
  └── MK2Color(color_value, channel)
        ├── MK2Pulse(color_value)    # channel = 9 (Puls)
        └── MK2Blink(color_value)    # channel = 13 (Blinken)
```

`MK2Color.draw(interface)` ruft `interface.send_value(color_value, force=True, channel=channel)` auf, um eine Note-On mit dem angegebenen Velocity auf dem angegebenen MIDI-Kanal zu senden.

### Skin-Definitionen

Drei Skins werden erstellt und für verschiedene Steuerungsgruppen verwendet:

| Skin | Erstellt durch | Verwendet für |
|------|---------------|--------------|
| `_color_skin` | `make_mk2_skin()` → `Skin(MK2Colors)` | Pad-Grid, Scene-Buttons |
| `_default_skin` | `make_default_skin()` → `Skin(MK2Colors)` | Allgemeine Verwendung (wie Color) |
| `_stop_button_skin` | `make_mk2_stop_button_skin()` → `Skin(StopButtons)` | Track-Buttons (untere Reihe) |

**`MK2Colors` Skin-Klassen:**

| Klasse | Zustände | Verwendet von |
|--------|----------|--------------|
| `DefaultButton` | On (Weiß), Off, Disabled | Generische Buttons |
| `Session` | ClipStopped (Amber), ClipStarted (Grün Puls), ClipRecording (Rot Puls), ClipTriggeredPlay (Grün Blink), ClipTriggeredRecord (Rot Blink), ClipEmpty, Scene, SceneTriggered (Grün Blink), StopClip (Weiß), StopClipTriggered (Grün Blink) | Session-Komponente |
| `Zooming` | Selected (Amber), Stopped (Rot), Playing (Grün), Empty | Zooming-Komponente (definiert aber in diesem Script nicht verwendet) |
| `DrumGroup` | PadEmpty, PadFilled (Gelb), PadSelected (Blau), PadSelectedNotSoloed (Ocean), PadMuted (Amber), PadMutedSelected (Blau), PadSoloed (Grün), PadSoloedSelected (Ocean), PadAction (Rot) | Drum-Group (im Skin definiert, aber LED-Feedback verwendet stattdessen direktes MIDI) |

**`StopButtons` Skin** ist ein minimaler Skin für die unteren Track-Buttons, der nur `DefaultButton`- und `Session.StopClip` / `Session.StopClipTriggered`-Zustände enthält.

> **Hinweis:** Die `DrumGroup`-Skin-Farben sind definiert, werden aber vom `DrumGroupComponent` nicht verwendet. Die Drum-Group sendet LED-Feedback über direktes MIDI (`_send_led()`) statt über das Skin-System des Frameworks. Der Grund ist, dass Drum-Pad-LEDs auf Kanal 9 (dem Hardware-Drum-LED-Kanal) gesendet werden müssen, was der Standard-`ButtonElement`-Skin-Pfad nicht unterstützt.

---

## Drum-Group-Interna

### Pad-Translations-Tabelle

Die Drum-Group erstellt eine 4x4-Pad-Translations-Tabelle, die Hardware-Noten auf das Drum-Rack-Grid abbildet:

```python
def _build_pad_translations(self):
    translations = []
    for hw_row in range(4):
        grid_row = 3 - hw_row           # Reihen umkehren
        for col in range(4):
            hw_note = 64 + col + hw_row * 8
            translations.append((col, grid_row, hw_note, channel))
    return tuple(translations)
```

Die Reihenumkehr stellt sicher, dass die unterste Hardware-Reihe (Noten 64-67) auf Grid-Reihe 3 (visuell unten in Abletons Drum-Rack-Ansicht) abgebildet wird, was den Benutzererwartungen entspricht, dass niedrige Noten unten sind.

Translations werden über `set_pad_translations()` (vom Framework injiziert) angewendet und die MIDI-Map wird mit `request_rebuild_midi_map()` neu aufgebaut.

### LED-Feedback (Direktes MIDI)

Drum-Pad-LEDs umgehen das `ButtonElement`-System des Frameworks vollständig. Stattdessen sendet `_send_led()` rohes MIDI:

```python
def _send_led(self, note, color):
    self._send_midi_fn((0x99, note, color))  # Note On, Kanal 9
```

Dies ist notwendig, weil:
1. Die Hardware Drum-Pad-LEDs nur auf Kanal 9 anzeigt
2. Das Skin-System des Frameworks standardmäßig auf Kanal 0 sendet
3. Die Drum-Pad-`ButtonElement`s von der Session-Komponente verwaltet werden (für Clip-Launching), nicht von der Drum-Group

### LED-Farblogik

```python
def _color_for_pad(self, pad):
    has_content = len(pad.chains) > 0
    if not has_content: return OFF       # 0
    if pad.solo:        return GREEN     # 21
    if pad.mute:        return AMBER     # 9
    return YELLOW                        # 13
```

Prioritätsreihenfolge: leer > solo > mute > gefüllt.

### Fallback-Zustände

- **Kein Drum-Gerät / keine sichtbaren Pads:** Alle 16 Pad-LEDs zeigen statisches GELB
- **Disconnect:** Alle 16 Pad-LEDs werden AUS geschaltet

### Scrolling

Die Scroll-Position wird von der Live-API verwaltet (`drum_group_device.view.drum_pads_scroll_position`):

- Bereich: 0 bis 28
- Schrittgröße: 4 (eine Reihe Pads)
- Nach oben scrollen erhöht die Position, nach unten verringert sie
- Der `_on_drum_pads_scroll_position_changed`-Listener wird bei Positionsänderung ausgelöst und triggert eine LED-Aktualisierung

### Listener-Registrierung

Pro-Pad-Listener für Solo-/Mute-Änderungen verwenden `subject_slot_group`:

```python
@subject_slot_group(u'solo')
def _on_solo_changed(self, pad):
    self._update_led_feedback()

@subject_slot_group(u'mute')
def _on_mute_changed(self, pad):
    self._update_led_feedback()
```

`replace_subjects()` wird aufgerufen, wann immer sich die sichtbaren Pads ändern, um Listener auf dem neuen Pad-Set neu zu registrieren.

---

## Mixer und Channel Strip

### MixerComponent

Erweitert `_APC.MixerComponent` um:

1. **Einbindung von Return-Tracks** - Die `_APC.MixerComponent`-Basisklasse schließt Return-Tracks in ihr Strip-Layout ein. Fader können Return-Track-Volume/Pan/Sends steuern, wenn die Session-Ansicht so gescrollt wird, dass Return-Tracks sichtbar sind.

2. **Automatische Send-Index-Initialisierung:**
   ```python
   def on_num_sends_changed(self):
       if self.send_index is None and self.num_sends > 0:
           self.send_index = 0
   ```
   Dieser Callback wird vom Framework aufgerufen, wenn Return-Tracks hinzugefügt/entfernt werden. Er stellt sicher, dass der Send-Index beim ersten Verfügbarwerden von Sends auf 0 (Send A) gesetzt wird, um einen `None`-Index zu vermeiden.

### ChanStripComponent

Erweitert `_APC.ChanStripComponent` mit einem Override:

```python
def __init__(self, *a, **k):
    self.reset_button_on_exchange = nop
    super(ChanStripComponent, self).__init__(*a, **k)
```

`reset_button_on_exchange` wird **vor** `super().__init__()` auf `nop` (eine No-Op-Funktion aus `_Framework.Util`) gesetzt. Dies unterdrückt das Verhalten der Basisklasse, Button-Zustände zurückzusetzen, wenn ein Channel Strip seine Track-Zuweisung tauscht. Ohne dies verursacht das Wechseln zwischen Track-Button-Modi (Solo, Mute, Arm, etc.) visuelle Glitches, da die Basisklasse versucht, Buttons während des Moduswechsels zurückzusetzen.

---

## Send Toggle Component

Eine minimale Komponente, die durch verfügbare Send-Busse durchschaltet:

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

Wichtige Details:
- Verwendet das `ButtonControl`-Decorator-Pattern (moderner `_Framework`-Stil) statt `subject_slot`
- Die `set_toggle_button`-Eigenschaft ist ein Alias für `toggle_control.set_control_element` zur Verwendung in `Layer`-Definitionen
- Wraparound: Send-Index durchläuft `0 → 1 → ... → N-1 → 0`
- Die Komponente ist Teil des `send`-Fader-Modus und nur aktiv, wenn der Send-Modus ausgewählt ist
- Wird mit `priority=1` in ihrem Layer erstellt, damit sie den Send-Button-Druck vor dem `ModesComponent` abfängt (der nur den bereits aktiven Send-Modus erneut auswählen würde)

> **Hinweis:** `last_number_of_sends` wird in `__init__` gespeichert, aber nie gelesen. Es ist möglicherweise ein Überbleibsel aus der `APC_Key_25`-Referenzimplementierung.

---

## Button- und Control-Erstellung

### Factory-Funktionen

```python
def make_button(channel, identifier, skin=None, **k):
    return ButtonElement(True, MIDI_NOTE_TYPE, channel, identifier, skin=skin, **k)

def make_slider(channel, identifier, **k):
    return SliderElement(MIDI_CC_TYPE, channel, identifier, **k)
```

- `ButtonElement(True, ...)` - Der erste `True`-Parameter bedeutet, dass der Button momentär ist (sendet Note-On beim Drücken, Note-Off beim Loslassen)
- Alle Buttons werden auf Kanal 0 erstellt, mit Skins je nach ihrer Rolle

### Partial Application

Controls werden mit `functools.partial` erstellt, um den Skin vorzubelegen:

```python
make_color_button = partial(make_button, skin=self._color_skin)
make_stop_button = partial(make_button, skin=self._stop_button_skin)
```

### Namenskonvention

Alle Controls erhalten beschreibende Namen für Debug-Logging:

| Pattern | Beispiel | Verwendet für |
|---------|----------|--------------|
| `Shift_Button` | `Shift_Button` | Shift-Modifier |
| `%d_Clip_%d_Button` | `3_Clip_5_Button` | Pad-Grid (Track_Clip) |
| `Scene_Launch_%d` | `Scene_Launch_1` | Scene-Buttons (1-indiziert) |
| `Track_Button_%d` | `Track_Button_1` | Untere Reihen-Buttons (1-indiziert) |
| `Fader_%d` | `Fader_1` | Kanal-Fader (1-indiziert) |
| `Master_Fader` | `Master_Fader` | Master-Fader |

### wrap_matrix Hilfsfunktion

Konvertiert eine flache Liste von Controls in ein `ButtonMatrixElement` mit einer einzelnen Reihe:

```python
@classmethod
def wrap_matrix(cls, control_list, wrapper=nop):
    return ButtonMatrixElement(rows=[list(map(wrapper, control_list))])
```

Dies wird verwendet, wann immer das Framework eine Matrix erwartet (z.B. `stop_track_clip_buttons`, `volume_controls`), wir aber eine flache Liste von Controls haben.

---

## Prioritäts-System

Das Framework verwendet numerische Prioritäten, um Konflikte zu lösen, wenn mehrere Komponenten dasselbe Control beanspruchen:

| Komponente | Priorität | Controls |
|------------|-----------|----------|
| Session | 0 (Standard) | Hoch/Runter/Links/Rechts-Navigation, Scene-Buttons, Clip-Matrix |
| Drum Group Layer | 1 | Hoch/Runter-Navigation (scroll_up_button, scroll_down_button) |
| SendToggleComponent Layer | 1 | Send-Button (toggle_button) |

**Funktionsweise:**
- Wenn die Drum-Group aktiviert ist (Track hat ein Drum Rack), übernimmt sie die Hoch/Runter-Buttons von der Session-Komponente, weil ihr Layer `priority=1` hat vs. die Session mit Standard-`priority=0`
- Wenn die Drum-Group deaktiviert ist (kein Drum Rack), gibt sie die Buttons frei und diese fallen automatisch an die Session-Komponente zurück
- Der `SendToggleComponent` verwendet `priority=1`, um den Send-Button-Druck vor `ModesComponent` abzufangen, wenn bereits im Send-Modus, was wiederholtes Drücken zum Durchschalten der Sends ermöglicht

---

## Pad-Modus-SysEx-Erkennung

Die APC Mini MK2 Hardware sendet eine SysEx-Nachricht, wenn der Benutzer die Pad-Modi über den Hardware-Button wechselt:

```
Format: F0 47 7F 4F 62 00 01 <mode> F7
         │  │   │  │  │      │
         │  │   │  │  │      └── Modus-Byte
         │  │   │  │  └── Pad-Modus-Nachrichten-ID
         │  │   │  └── Produkt-ID (0x4F = 79)
         │  │   └── Alle Geräte
         │  └── Hersteller-ID (0x47 = 71, Akai)
         └── SysEx Start

Modus-Werte:
  0 = Session (Clip-Launch-Grid)
  1 = Note (Keyboard/Scale-Modus)
  2 = Drum (4x4 Drum-Pad-Modus)
  3 = Note Edit
```

Erkennung in `receive_midi()`:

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

Beim Wechsel in den Drum-Modus wird `refresh_led_feedback()` aufgerufen, um alle Drum-Pad-LED-Farben erneut zu senden, da die Hardware diese während des Moduswechsels möglicherweise gelöscht hat.

Pad-Modus-Anzeige-LEDs (Scene-Buttons 6-7) werden über direktes MIDI auf Kanal 5 (volle Helligkeit) aktualisiert:

```python
def _update_pad_mode_leds(self):
    drum_color = GREEN if self._current_pad_mode == PAD_MODE_DRUM else OFF
    note_color = GREEN if self._current_pad_mode == PAD_MODE_NOTE else OFF
    self._send_midi((0x90 | FULL_BRIGHTNESS_CHANNEL, 117, drum_color))
    self._send_midi((0x90 | FULL_BRIGHTNESS_CHANNEL, 118, note_color))
```

---

## Python 2.7 Einschränkungen

Ableton Live 10 bettet Python 2.7 ein. Aller Code muss diese Regeln befolgen:

| Feature | Python 2.7 | Python 3 Äquivalent |
|---------|------------|---------------------|
| Range-Schleifen | `xrange()` | `range()` |
| Super-Aufrufe | `super(ClassName, self).method()` | `super().method()` |
| String-Formatierung | `u'text %s' % var` oder `.format()` | f-strings |
| String-Literale | `u'string'` Präfix | Einfaches `'string'` |
| Future-Imports | Erforderlich: `absolute_import, print_function, unicode_literals` | Nicht nötig |
| `map()` | Gibt eine Liste zurück | Gibt einen Iterator zurück |

Jede `.py`-Datei muss beginnen mit:
```python
from __future__ import absolute_import, print_function, unicode_literals
```

---

## Debugging

### Log-Ausgabe

Verwende `self.log_message(u'text')` überall in der Control-Surface-Klasse. Die Ausgabe geht an:

- **Windows:** `%AppData%\Ableton\Live 10\Preferences\Log.txt`
- **macOS:** `~/Library/Preferences/Ableton/Live 10/Log.txt`

Suche nach `APC mini mk2` oder `RemoteScriptError` im Log.

### Syntax-Check (ohne Ableton)

```bash
python -c "import py_compile; py_compile.compile('APC_mini_mk2/APC_mini_mk2.py')"
```

Dies prüft nur die Syntax, nicht die Import-Auflösung (da `_Framework` außerhalb von Ableton nicht verfügbar ist).

### Häufige Probleme

| Symptom | Wahrscheinliche Ursache |
|---------|------------------------|
| Script lädt nicht | Syntaxfehler, fehlende `__init__.py`, Ordnername stimmt nicht |
| `RemoteScriptError` im Log | Laufzeitfehler im Script (Traceback prüfen) |
| LEDs aktualisieren sich nicht | Output-Port nicht gesetzt, `Remote` nicht aktiviert, Skin-Fehlkonfiguration |
| Buttons reagieren nicht | Control in keinem Layer registriert, falsche MIDI-Note/Kanal |
| Drum-Pads leuchten nicht | Nicht im Drum-Pad-Modus, kein Drum Rack auf Track, `_send_midi_fn` ist None |
| Moduswechsel verursacht Glitch | Fehlende `reset_button_on_exchange = nop` oder Prioritäts-Konflikt |

## Haftungsausschluss

Diese Software wird "wie besehen" zur Verfügung gestellt, ohne jegliche Gewährleistung. Der Autor übernimmt keine Haftung für Schäden an deinem Computer, deiner Ableton Live Installation oder sonstige Probleme, die durch die Nutzung dieses Scripts entstehen können. Die Nutzung erfolgt auf eigene Gefahr.
