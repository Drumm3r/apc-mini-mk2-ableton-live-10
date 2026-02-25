# APC Mini MK2 - Ableton Live 10 Control Surface Script

Benutzerdefiniertes MIDI Remote Script, das den **Akai APC Mini MK2** Controller vollständig mit **Ableton Live 10 Suite** nutzbar macht.

Der APC Mini MK2 wird offiziell erst ab Ableton Live 11 unterstützt. Dieses Script ermöglicht die Kompatibilität mit Live 10 über die integrierten `_Framework`- und `_APC`-Control-Surface-APIs.

## Funktionen

- **8x8 Clip-Launch-Grid** mit RGB-LED-Feedback (Farben spiegeln Clip-Status wider)
- **Scene Launch** (8 Szenen) mit Status-LEDs
- **Session-Navigation** über Shift + Track-Buttons
- **Mehrfach belegbare Track-Buttons**: Clip Stop, Solo, Mute, Arm, Track Select
- **Mehrfach belegbare Fader**: Volume, Pan, Send (mit Send-Index-Durchschaltung), Device Parameters
- **Master Fader** für die Master-Lautstärkeregelung
- **Shift-Modifier** für den Zugriff auf alle Zweitfunktionen
- **Drum Rack Integration** mit LED-Feedback und Pad-Scrolling

Eine vollständige Anleitung aller Funktionen findest du im **[Benutzerhandbuch](docs/user-manual.de.md)**.
Technische Details und Architektur findest du im **[Entwicklerhandbuch](docs/developer-guide.de.md)**.

## Installation (Windows)

1. Dieses Repository herunterladen oder klonen
2. Den Ordner `APC_mini_mk2/` an einen der folgenden Speicherorte kopieren:
   - **Empfohlen:** `C:\Users\<DeinBenutzername>\Documents\Ableton\User Library\Remote Scripts\`
     > Falls der Ordner `Remote Scripts` nicht existiert, erstelle ihn manuell. Das ist normal — Ableton erkennt ihn automatisch nach der Erstellung (erfordert Live 10.1.13+).
   - **Alternative:** `C:\ProgramData\Ableton\Live 10 Suite\Resources\MIDI Remote Scripts\`
3. Ableton Live 10 starten (oder neu starten)
4. Gehe zu **Options > Preferences > Link MIDI**
5. Unter **Control Surface** wähle **APC_mini_mk2**
6. Setze **Input** auf "APC mini mk2"
7. Setze **Output** auf "APC mini mk2"
8. Aktiviere **Track** und **Remote** für beide MIDI-Ein- und Ausgangsports

### Installation (macOS)

Kopiere den Ordner `APC_mini_mk2/` nach:
- `~/Music/Ableton/User Library/Remote Scripts/`
  > Erstelle den Ordner `Remote Scripts`, falls er nicht existiert.
- Oder: `/Applications/Ableton Live 10 Suite.app/Contents/App-Resources/MIDI Remote Scripts/`

## Button-Belegung

### Standardmodus
| Bedienelement | Funktion |
|---------------|----------|
| Pad Grid (8x8) | Clips starten/stoppen |
| Scene Buttons (rechts) | Szenen starten |
| Track Buttons (unten) | Track-Clips stoppen (Standardmodus) |
| Fader 1-8 | Track-Lautstärke (Standardmodus) |
| Master Fader | Master-Lautstärke |

### Shift + Track Buttons (Fader-Modi)
| Button | Fader-Modus |
|--------|-------------|
| Shift + Track 1 | Volume |
| Shift + Track 2 | Pan |
| Shift + Track 3 | Send (erneut drücken zum Durchschalten der Sends) |
| Shift + Track 4 | Device Parameters |

### Shift + Track Buttons (Navigation)
| Button | Aktion |
|--------|--------|
| Shift + Track 5 | Session hoch |
| Shift + Track 6 | Session runter |
| Shift + Track 7 | Session links |
| Shift + Track 8 | Session rechts |

### Shift + Scene Buttons (Track-Button-Modi)
| Button | Track-Button-Modus |
|--------|-------------------|
| Shift + Scene 1 | Clip Stop |
| Shift + Scene 2 | Solo |
| Shift + Scene 3 | Mute |
| Shift + Scene 4 | Arm |
| Shift + Scene 5 | Track Select |
| Shift + Scene 8 | Stop All Clips |

## Bekannte Einschränkungen

- **Pad-Modus-Anzeige-LEDs (Scene-Buttons 6-7):** Die Drum- (Note 117) und Note- (Note 118) Pad-Modus-Buttons leuchten nicht grün, wenn der jeweilige Modus aktiv ist. Die SessionComponent besitzt alle 8 Scene-Launch-Buttons und sendet kontinuierlich ihren eigenen LED-Status, wodurch manuelle LED-Updates überschrieben werden. Versuche, ausgehende MIDI-Nachrichten über einen `_send_midi`-Override abzufangen, waren nicht erfolgreich — der LED-Update-Pfad des Frameworks umgeht den Override in der Praxis, obwohl er theoretisch in der Aufrufkette liegt. Eine robuste Lösung würde wahrscheinlich erfordern, die Zuweisung der Scene-Buttons zur Session umzustrukturieren (z.B. dynamisches Entfernen der Buttons 5-6 aus dem Session-Layer in Nicht-Session-Modi), was eine erhebliche architektonische Änderung darstellt.

- **Select-Modus Track-LED:** Im Select-Modus (Shift + Scene 5) aktualisiert sich die LED-Anzeige auf den Track-Buttons nicht dynamisch, wenn der ausgewählte Track wechselt. Der korrekte LED-Status wird beim Betreten oder erneuten Betreten des Select-Modus angezeigt, aber das Drücken eines Track-Buttons zur Auswahl eines anderen Tracks verschiebt die LED-Markierung nicht sofort. Dies liegt daran, dass Ableton Live 10's `_Framework` intern `turn_on()`/`turn_off()` verwendet, was auf MIDI-Kanal 0 sendet (10% Helligkeit, nahezu unsichtbar auf den RGB-LEDs des MK2).

## Fehlerbehebung

### Controller wird nicht erkannt
- Stelle sicher, dass der Ordner exakt `APC_mini_mk2` heißt (Groß-/Kleinschreibung beachten)
- Stelle sicher, dass der Ordner `__init__.py` enthält
- Starte Ableton nach dem Kopieren der Dateien neu
- Prüfe, ob der Controller per USB angeschlossen und vom Betriebssystem erkannt wird

### Kein LED-Feedback
- Überprüfe, ob der Output-Port in den Einstellungen auf "APC mini mk2" gesetzt ist
- Prüfe, ob Remote für den Ausgangsport aktiviert ist

### Logs überprüfen
- **Windows:** `%AppData%\Ableton\Live 10\Preferences\Log.txt`
- **macOS:** `~/Library/Preferences/Ableton/Live 10/Log.txt`

Suche nach Zeilen, die "APC mini mk2" enthalten, um Statusmeldungen des Scripts zu sehen.

## Technische Details

- **Python-Version:** 2.7 (Abletons eingebettetes Python)
- **API:** `_Framework` + `_APC` Control-Surface-Bibliotheken
- **Basisklassen:** `_APC.APC` (Handshake-Protokoll) + `_Framework.ControlSurface.OptimizedControlSurface`
- **Vendor ID:** 2536 (Akai Professional)
- **Product ID:** 79 (APC Mini MK2)

## Haftungsausschluss

Diese Software wird "wie besehen" zur Verfügung gestellt, ohne jegliche Gewährleistung. Der Autor übernimmt keine Haftung für Schäden an deinem Computer, deiner Ableton Live Installation oder sonstige Probleme, die durch die Nutzung dieses Scripts entstehen können. Die Nutzung erfolgt auf eigene Gefahr.

## Lizenz

MIT-Lizenz - siehe [LICENSE](LICENSE)
