# Tests auf dem simulierten Handy

[English](../phone-tests.md) · [Italiano](../it/phone-tests.md) · **Deutsch** · [Français](../fr/phone-tests.md) · [Español](../es/phone-tests.md) · [Português](../pt/phone-tests.md) · [हिन्दी](../hi/phone-tests.md) · [简体中文](../zh/phone-tests.md) · [日本語](../ja/phone-tests.md)

Schreibe deine Tests in `tests/phonelab/phone_tests.py`. Jede Funktion, deren Name mit `test_` beginnt, ist ein Test und bekommt das `phone`.

```python
def test_play(phone):
    phone.show('menu')                     # direkt zu einem Bildschirm aus scenes.gd
    phone.tap('PlayButton')                # eine echte Berührung, in der Mitte des Knopfs
    phone.wait_for('the round starts', lambda game: game['page'] == 'game')
    phone.picture('round')                 # bleibt in den Ergebnissen
    phone.check('the score starts at zero', phone.game()['score'] == 0)
```

`game` ist das, was `state()` in der [Liste der Bildschirme](scenes.md) zurückgibt:

```gdscript
func state() -> Dictionary:
	return {"page": game.current_page(), "score": game.score}
```

Nur einige Tests startest du, indem du `play,language` in **Only** schreibst, oder mit `phone --only play,language`. `--skip-build` nimmt noch einmal die letzte Testkopie, das spart Zeit, während du einen Test schreibst. Wenn du das Spiel oder `scenes.gd` geändert hast, baue sie neu.

## Was das Handy kann

| Funktion | Was sie macht |
|---|---|
| `show(screen, language=None)` | geht direkt zu einem Bildschirm aus `scenes.gd` |
| `tap(name)` | berührt einen Knopf, einen Text oder ein Objekt der 3D-Welt, nach Node-Name, Pfad oder geschriebenem Text; `*` steht für alles, wie in `'Star*'` |
| `hold(name, seconds=1)` | hält einen Finger auf einem Knopf, einem Text oder einem 3D-Objekt: zum Laufen, Lenken, Aufladen |
| `tap_at(x, y)`, `swipe(x1, y1, x2, y2, seconds)` | berührt einen Punkt oder zieht einen Finger; in Pixeln des Bildschirms |
| `find(name)` | der sichtbare Knopf, Text oder das sichtbare 3D-Objekt: `x`, `y` (seine Mitte), `width`, `height`, `text`, `disabled`; oder `None` |
| `game()` | was `state()` zurückgibt |
| `screen()` | alles: Größe, sichtbare Knöpfe und Texte, und `game` |
| `wait_for(what, ready, seconds=20)` | wartet, bis `ready(game)` wahr ist, und gibt den Zustand zurück; passiert das nicht, endet der Test |
| `check(what, ok, extra='')` | notiert einen Fehler, wenn `ok` falsch ist, und macht weiter |
| `need(what, ok, extra='')` | dasselbe, aber der Test endet |
| `picture(name)` | macht ein Bild, prüft, dass es nicht schwarz ist, und gibt es als Pillow-Bild zurück |
| `home()`, `back_to_game()`, `back_button()` | die Home-Taste, die Rückkehr zum Spiel und die Zurück-Taste |
| `rotate(turns)` | 0 ist aufrecht, 1 ist eine Vierteldrehung |
| `close()`, `open()`, `reopen()` | schließt und öffnet das Spiel vollständig: eine gute Art, Spielstände zu testen |
| `clear_data()` | löscht, was das Spiel gespeichert hat, und schließt es; rufe danach `open()` auf |
| `frame_times(seconds)` | Abstände zwischen den Frames und Bilder pro Sekunde |

## Gut zu wissen

- Eine Berührung braucht etwa eine Zehntelsekunde, bis sie ankommt. Bei etwas, das sich bewegt, ziele dorthin, wo es sein wird: siehe `test_play` im Beispiel.
- Das simulierte Handy ist langsam und unregelmäßig. Warte mit `wait_for` auf einen Zustand, statt `time.sleep` zu benutzen.
- Die Tests laufen in der Reihenfolge, in der sie geschrieben sind, und das Spiel wird dazwischen nicht neu gestartet. Beginne jeden Test mit `show()` oder mit `clear_data()` und `open()`.
- Solange es läuft, schreibt das simulierte Handy 1 bis 2 GB temporäre Dateien. Phone Lab löscht sie beim Ausschalten des Handys und nach **Stop**; wurde ein Lauf anders unterbrochen, vor dem nächsten. Die Dateien anderer Emulatoren rührt es nicht an.

## Woher die Berührungen wissen, wohin

Die Testkopie deines Spiels hat einen Autoload mehr, `addons/phonelab/agent.gd`. Auf Anfrage schreibt er die Position von Knöpfen, Texten und 3D-Objekten in eine private Datei des Spiels, und Phone Lab liest sie über `adb`. Die Berührungen werden nicht im Spiel simuliert: Sie kommen von Android und nehmen deshalb denselben Weg wie ein Finger.

Der Helfer kommt in eine Kopie des Projekts, unter `.phonelab/copies`. Dein Projekt wird nicht verändert, und der Helfer entfernt sich selbst, falls er je in einer Release-Version landet.
