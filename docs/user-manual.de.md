# APC Mini MK2 - Benutzerhandbuch

Vollständiges Benutzerhandbuch für das APC Mini MK2 Ableton Live 10 MIDI Remote Script.

---

## Inhaltsverzeichnis

- [Erste Schritte](#erste-schritte)
- [Controller-Layout-Übersicht](#controller-layout-übersicht)
- [Clip-Launch-Grid](#clip-launch-grid)
- [Scene-Launch-Buttons](#scene-launch-buttons)
- [Track-Buttons](#track-buttons)
- [Fader](#fader)
- [Shift-Button](#shift-button)
- [Session-Navigation](#session-navigation)
- [Fader-Modi](#fader-modi)
- [Track-Button-Modi](#track-button-modi)
- [Drum-Rack-Modus](#drum-rack-modus)
- [Pad-Modus-Anzeigen](#pad-modus-anzeigen)
- [LED-Farbreferenz](#led-farbreferenz)
- [Vollständige Button-Referenz](#vollständige-button-referenz)
- [Bekannte Einschränkungen](#bekannte-einschränkungen)
- [Fehlerbehebung](#fehlerbehebung)

---

## Erste Schritte

Nach der [Installation des Scripts](../README-DE.md#installation-windows) verbinde deinen APC Mini MK2 per USB und konfiguriere ihn in Ableton Live:

1. Gehe zu **Options > Preferences > Link MIDI**
2. Unter **Control Surface** wähle **APC_mini_mk2**
3. Setze **Input** auf "APC mini mk2"
4. Setze **Output** auf "APC mini mk2"
5. Aktiviere **Track** und **Remote** für beide MIDI-Ein- und Ausgangsports

Der Controller führt einen Handshake mit Ableton durch und alle LEDs aktualisieren sich, um deine aktuelle Session widerzuspiegeln.

---

## Controller-Layout-Übersicht

```
┌──────────────────────────────────────────────────┐
│                                                  │
│   8x8 Clip Launch Pad Grid              Scene    │
│   (Notes 0-63)                          Launch   │
│                                         Buttons  │
│   Zeilen: 8 Szenen                      (rechts) │
│   Spalten: 8 Tracks                              │
│                                                  │
│                                                  │
│                                                  │
├──────────────────────────────────────────────────┤
│  Track Buttons (untere Reihe)              [SHIFT] │
├──────────────────────────────────────────────────┤
│  Fader 1-8                          Master Fader │
└──────────────────────────────────────────────────┘
```

---

## Clip-Launch-Grid

Das 8x8 Pad-Grid steuert das Clip-Launching in Abletons Session-Ansicht.

**Aktionen:**
- **Pad drücken** - Clip in diesem Slot starten
- **Leeres Pad drücken** - Clip auf diesem Track stoppen
- **Shift + Pad drücken** - Clip-Slot auswählen (ohne zu starten)

**LED-Farben:**
| LED-Status | Bedeutung |
|------------|-----------|
| Amber (dauerhaft) | Clip gestoppt |
| Grün (pulsierend) | Clip spielt |
| Rot (pulsierend) | Clip nimmt auf |
| Grün (blinkend) | Clip für Wiedergabe ausgelöst |
| Rot (blinkend) | Clip für Aufnahme ausgelöst |
| Aus | Leerer Slot |

---

## Scene-Launch-Buttons

Die 8 Buttons in der rechten Spalte starten ganze Szenen (alle Clips in einer Reihe gleichzeitig).

**Aktionen:**
- **Scene-Button drücken** - Diese Szene starten

**LED-Farben:**
| LED-Status | Bedeutung |
|------------|-----------|
| Grün (blinkend) | Szene ausgelöst |
| Aus | Leerlauf / keine Szene |

---

## Track-Buttons

Die 8 Buttons in der unteren Reihe haben je nach aktivem Modus verschiedene Funktionen (siehe [Track-Button-Modi](#track-button-modi)).

**Standardmodus: Clip Stop**
- Drücke einen Track-Button, um den laufenden Clip auf diesem Track zu stoppen.

**LED-Farben (Clip-Stop-Modus):**
| LED-Status | Bedeutung |
|------------|-----------|
| Weiß (dauerhaft) | Track hat einen laufenden Clip (drücken zum Stoppen) |
| Grün (blinkend) | Stop ausgelöst |
| Aus | Kein Clip auf diesem Track aktiv |

---

## Fader

Die 8 Kanal-Fader und 1 Master-Fader steuern verschiedene Parameter je nach aktivem Fader-Modus.

- **Fader 1-8** - Steuern Parameter der 8 sichtbaren Tracks (modusabhängig)
- **Master Fader** - Steuert immer die Master-Lautstärke, unabhängig vom Fader-Modus

---

## Shift-Button

Der **Shift**-Button (unten rechts) ist ein momentaner Modifier. Halte ihn gedrückt und drücke andere Buttons, um auf Zweitfunktionen zuzugreifen:

- **Shift + Track-Buttons 1-4** - Fader-Modus wechseln
- **Shift + Track-Buttons 5-8** - Session-Grid navigieren
- **Shift + Scene-Buttons 1-5** - Track-Button-Modus wechseln
- **Shift + Scene-Button 8** - Alle Clips stoppen

---

## Session-Navigation

Navigiere durch deine Ableton-Session, um Tracks und Szenen jenseits des sichtbaren 8x8-Grids zu erreichen.

| Tastenkombination | Aktion |
|-------------------|--------|
| **Shift + Track 5** | Session-Ansicht nach **oben** verschieben (frühere Szenen) |
| **Shift + Track 6** | Session-Ansicht nach **unten** verschieben (spätere Szenen) |
| **Shift + Track 7** | Session-Ansicht nach **links** verschieben (frühere Tracks) |
| **Shift + Track 8** | Session-Ansicht nach **rechts** verschieben (spätere Tracks) |

Das Session-Highlight-Rechteck in Abletons Session-Ansicht aktualisiert sich, um den aktuell gesteuerten 8x8-Bereich anzuzeigen.

> **Hinweis:** Wenn ein Drum Rack auf dem ausgewählten Track aktiv ist, werden die Hoch/Runter-Buttons für das [Drum-Pad-Scrolling](#drum-rack-modus) umfunktioniert anstatt für die Session-Navigation. Die Links/Rechts-Navigation bleibt unverändert.

---

## Fader-Modi

Wechsle, was die 8 Kanal-Fader steuern. Halte **Shift** und drücke einen Track-Button, um den Modus zu wechseln.

| Tastenkombination | Modus | Fader steuern |
|-------------------|-------|---------------|
| **Shift + Track 1** | **Volume** | Track-Lautstärke (Standard) |
| **Shift + Track 2** | **Pan** | Track-Panning (links/rechts) |
| **Shift + Track 3** | **Send** | Send-Pegel des aktiven Send-Busses |
| **Shift + Track 4** | **Device** | Parameter des ausgewählten Geräts |

### Volume-Modus (Standard)
Jeder Fader steuert die Lautstärke des zugehörigen Tracks.

### Pan-Modus
Jeder Fader steuert das Panning des zugehörigen Tracks. Mittelposition = Center-Pan.

### Send-Modus
Jeder Fader steuert den Send-Pegel für den aktuell ausgewählten Send-Bus (z.B. Send A, Send B).

**Sends durchschalten:** Drücke **Shift + Track 3** erneut im Send-Modus, um zum nächsten Send-Bus zu wechseln. Zum Beispiel:
- Erstes Drücken: Wechsel in den Send-Modus (Send A)
- Zweites Drücken: Weiter zu Send B
- Drittes Drücken: Weiter zu Send C
- ...und so weiter, nach dem letzten Send zurück zu Send A

Der Send-Index wird automatisch initialisiert, sobald Sends erstmals verfügbar sind.

### Device-Modus
Jeder Fader steuert einen Parameter des aktuell ausgewählten Geräts (Effekt/Instrument) auf dem ausgewählten Track. Die Geräteauswahl folgt automatisch der Track-Auswahl — wenn du einen neuen Track auswählst, aktualisieren sich die Fader, um das ausgewählte Gerät dieses Tracks zu steuern.

---

## Track-Button-Modi

Wechsle die Funktion der 8 unteren Track-Buttons. Halte **Shift** und drücke einen Scene-Button, um den Modus zu wechseln.

| Tastenkombination | Modus | Track-Button-Funktion |
|-------------------|-------|----------------------|
| **Shift + Scene 1** | **Clip Stop** | Laufenden Clip auf jedem Track stoppen (Standard) |
| **Shift + Scene 2** | **Solo** | Solo an/aus für jeden Track |
| **Shift + Scene 3** | **Mute** | Mute an/aus für jeden Track |
| **Shift + Scene 4** | **Arm** | Aufnahmebereitschaft an/aus für jeden Track |
| **Shift + Scene 5** | **Select** | Track auswählen |

### Clip-Stop-Modus (Standard)
Drücke einen Track-Button, um den aktuell laufenden Clip auf diesem Track zu stoppen. Die LED zeigt Weiß, wenn ein Clip läuft und gestoppt werden kann.

### Solo-Modus
Drücke einen Track-Button, um Solo für diesen Track ein-/auszuschalten.

### Mute-Modus
Drücke einen Track-Button, um Mute für diesen Track ein-/auszuschalten. Das Mute-Feedback ist invertiert: Die LED leuchtet, wenn der Track **nicht** stummgeschaltet ist (aktiv).

### Arm-Modus
Drücke einen Track-Button, um die Aufnahmebereitschaft für diesen Track ein-/auszuschalten.

### Select-Modus
Drücke einen Track-Button, um diesen Track als aktiven Track auszuwählen. Dies beeinflusst, welche Geräteparameter im Device-Fader-Modus angezeigt werden.

### Alle Clips stoppen

| Tastenkombination | Aktion |
|-------------------|--------|
| **Shift + Scene 8** | Alle Clips auf allen Tracks stoppen |

---

## Drum-Rack-Modus

Wenn du einen Track auswählst, der ein **Drum Rack**-Gerät enthält, aktiviert der Controller automatisch die Drum-Rack-Integration.

### Funktionsweise

1. Wähle einen Track mit einem Drum-Rack-Instrument
2. Wechsle die Hardware in den **Drum-Pad-Modus** über den eingebauten Pad-Modus-Button des APC Mini MK2
3. Der 4x4 Drum-Pad-Bereich (unteres linkes Viertel des Pad-Grids) wird spielbar
4. LED-Feedback zeigt den Status jedes Drum-Pads

### Drum-Pad-LED-Farben

| LED-Farbe | Bedeutung |
|-----------|-----------|
| Gelb | Pad hat Inhalt (Chains/Samples geladen) |
| Grün | Pad ist auf Solo geschaltet |
| Amber | Pad ist stummgeschaltet |
| Aus | Pad ist leer |

### Drum-Pads scrollen

Während ein Drum Rack aktiv ist, werden die Session-Navigations-Hoch/Runter-Buttons für das Drum-Pad-Scrolling umfunktioniert:

| Tastenkombination | Aktion |
|-------------------|--------|
| **Shift + Track 5** | Drum-Pads um 4 Noten nach **oben** scrollen |
| **Shift + Track 6** | Drum-Pads um 4 Noten nach **unten** scrollen |

So kannst du auf alle 128 MIDI-Noten im Drum Rack zugreifen, 16 Pads gleichzeitig (4x4-Grid). Der Scrollbereich ist 0-28 (in 4er-Schritten).

### Automatisches Verhalten

- **Track-Wechsel:** Wenn du zu einem Track mit Drum Rack wechselst, aktiviert sich der Drum-Modus automatisch. Beim Wegwechseln wird er deaktiviert.
- **Geräteänderungen:** Wenn du ein Drum Rack zum ausgewählten Track hinzufügst oder entfernst, aktualisiert sich der Modus entsprechend.
- **LED-Aktualisierung:** Wenn du die Hardware in den Drum-Pad-Modus schaltest, werden die LED-Zustände automatisch aktualisiert, um die aktuellen Pad-Status anzuzeigen.

---

## Pad-Modus-Anzeigen

Die APC Mini MK2 Hardware unterstützt mehrere Pad-Modi (Session, Drum, Note). Scene-Buttons 6 und 7 dienen als visuelle Anzeigen:

| Button | Leuchtet wenn |
|--------|--------------|
| Scene-Button 6 (Note 117) | Drum-Pad-Modus ist aktiv |
| Scene-Button 7 (Note 118) | Note-Modus ist aktiv |

Diese LEDs leuchten grün, wenn der jeweilige Modus aktiv ist, und sind ansonsten aus. Der Modus wird über SysEx-Nachrichten der Hardware erkannt.

> **Bekannte Einschränkung:** Diese Anzeige-LEDs können gelegentlich durch die LED-Updates der Session-Komponente überschrieben werden. Siehe [Bekannte Einschränkungen](#bekannte-einschränkungen).

---

## LED-Farbreferenz

Der APC Mini MK2 verwendet RGB-LEDs mit geschwindigkeitsbasierten Farben und kanalbasierten Effekten.

### Farben

| Farbe | Beschreibung |
|-------|-------------|
| Aus | LED nicht beleuchtet |
| Grau | Schwaches Grau |
| Weiß | Helles Weiß |
| Rot | Rot |
| Amber | Orange/Amber |
| Gelb | Gelb |
| Grün | Grün |
| Ocean | Cyan/Türkis |
| Blau | Blau |

### LED-Effekte

| Effekt | Beschreibung |
|--------|-------------|
| Dauerhaft | Konstante Farbe (volle Helligkeit) |
| Pulsierend | Sanftes Ein-/Ausblenden |
| Blinkend | Schnelles An/Aus |

---

## Vollständige Button-Referenz

### Direkte Funktionen (ohne Shift)

| Bedienelement | MIDI | Funktion |
|---------------|------|----------|
| Pad Grid (8x8) | Notes 0-63 | Clips starten/stoppen |
| Scene-Buttons 1-8 | Notes 112-119 | Szenen starten |
| Track-Buttons 1-8 | Notes 100-107 | Modusabhängig (Standard: Clip Stop) |
| Fader 1-8 | CC 48-55 | Modusabhängig (Standard: Volume) |
| Master Fader | CC 56 | Master-Lautstärke (immer) |
| Shift | Note 122 | Halten für Zweitfunktionen |

### Shift + Track-Buttons

| Tastenkombination | MIDI | Funktion |
|-------------------|------|----------|
| Shift + Track 1 | Note 100 | Fader-Modus: Volume |
| Shift + Track 2 | Note 101 | Fader-Modus: Pan |
| Shift + Track 3 | Note 102 | Fader-Modus: Send (erneut drücken zum Durchschalten) |
| Shift + Track 4 | Note 103 | Fader-Modus: Device |
| Shift + Track 5 | Note 104 | Session/Drum Scroll hoch |
| Shift + Track 6 | Note 105 | Session/Drum Scroll runter |
| Shift + Track 7 | Note 106 | Session links |
| Shift + Track 8 | Note 107 | Session rechts |

### Shift + Scene-Buttons

| Tastenkombination | MIDI | Funktion |
|-------------------|------|----------|
| Shift + Scene 1 | Note 112 | Track-Modus: Clip Stop |
| Shift + Scene 2 | Note 113 | Track-Modus: Solo |
| Shift + Scene 3 | Note 114 | Track-Modus: Mute |
| Shift + Scene 4 | Note 115 | Track-Modus: Arm |
| Shift + Scene 5 | Note 116 | Track-Modus: Select |
| Shift + Scene 6 | Note 117 | (Nicht belegt - Drum-Modus-Anzeige) |
| Shift + Scene 7 | Note 118 | (Nicht belegt - Note-Modus-Anzeige) |
| Shift + Scene 8 | Note 119 | Alle Clips stoppen |

---

## Bekannte Einschränkungen

### Pad-Modus-Anzeige-LEDs
Die Drum- (Scene 6) und Note- (Scene 7) Pad-Modus-Anzeige-LEDs bleiben nicht zuverlässig an. Die Session-Komponente besitzt alle 8 Scene-Launch-Buttons und sendet kontinuierlich ihren eigenen LED-Status, wodurch manuelle LED-Updates überschrieben werden.

### Select-Modus Track-LED
Im Select-Modus aktualisiert sich die LED-Anzeige auf den Track-Buttons nicht dynamisch, wenn der ausgewählte Track wechselt. Der korrekte LED-Status wird beim Betreten oder erneuten Betreten des Select-Modus angezeigt, aber das Drücken eines anderen Track-Buttons verschiebt die LED-Markierung nicht sofort. Dies liegt daran, dass das Framework von Live 10 intern `turn_on()`/`turn_off()` verwendet, was auf MIDI-Kanal 0 sendet (10% Helligkeit - nahezu unsichtbar auf den RGB-LEDs des MK2).

---

## Fehlerbehebung

### Controller wird nicht erkannt
- Stelle sicher, dass der Ordner exakt `APC_mini_mk2` heißt (Groß-/Kleinschreibung beachten)
- Stelle sicher, dass der Ordner `__init__.py` enthält
- Starte Ableton nach dem Kopieren der Dateien neu
- Prüfe, ob der Controller per USB angeschlossen und vom Betriebssystem erkannt wird

### Kein LED-Feedback
- Überprüfe, ob der Output-Port in den Einstellungen auf "APC mini mk2" gesetzt ist
- Prüfe, ob **Remote** für den Ausgangsport aktiviert ist

### Fader reagieren nicht
- Stelle sicher, dass der richtige Fader-Modus ausgewählt ist (Shift + Track 1-4)
- Im Device-Modus stelle sicher, dass ein Gerät auf dem aktuellen Track ausgewählt ist

### Drum-Pads funktionieren nicht
- Überprüfe, ob der ausgewählte Track ein Drum Rack enthält
- Wechsle die Hardware über den eingebauten Modus-Button des APC Mini MK2 in den Drum-Pad-Modus
- Prüfe, ob das Drum Rack Pads mit geladenen Samples hat

### Send-Fader funktionieren nicht
- Stelle sicher, dass deine Session mindestens einen Return-Track hat (Send A, Send B, etc.)
- Drücke Shift + Track 3, um in den Send-Modus zu wechseln, dann erneut drücken, um durch die verfügbaren Sends zu schalten

### Logs überprüfen
- **Windows:** `%AppData%\Ableton\Live 10\Preferences\Log.txt`
- **macOS:** `~/Library/Preferences/Ableton/Live 10/Log.txt`

Suche nach Zeilen, die `APC mini mk2` enthalten, um Statusmeldungen des Scripts zu sehen.

## Haftungsausschluss

Diese Software wird "wie besehen" zur Verfügung gestellt, ohne jegliche Gewährleistung. Der Autor übernimmt keine Haftung für Schäden an deinem Computer, deiner Ableton Live Installation oder sonstige Probleme, die durch die Nutzung dieses Scripts entstehen können. Die Nutzung erfolgt auf eigene Gefahr.
