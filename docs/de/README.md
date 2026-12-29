# Godot Phone Lab

[English](../../README.md) · [Italiano](../it/README.md) · **Deutsch** · [Français](../fr/README.md) · [Español](../es/README.md) · [Português](../pt/README.md) · [हिन्दी](../hi/README.md) · [简体中文](../zh/README.md) · [日本語](../ja/README.md)

Automatische Tests für das, was Spieler in einem Godot-Spiel sehen, in 2D oder in 3D. Phone Lab öffnet für dich jeden Bildschirm deines Spiels, in den gängigsten Handyformaten und in jeder Sprache, auf dem PC und auf einem simulierten Android-Handy, und sagt dir, was kaputtgegangen ist. Du drückst einen Knopf im Editor oder startest einen Befehl und liest eine kurze Zusammenfassung.

## Wofür es gut ist

Mit 10 Bildschirmen, 9 Sprachen und 4 Handyformaten gibt es nach jeder Änderung 360 Bildschirme anzusehen. Phone Lab sieht sie sich für dich an. Einige Beispiele für das, was es findet:

- Der Titel passt auf Englisch, aber auf Italienisch ist er länger und ragt aus dem Bildschirm.
- Ein Knopf landet auf einem anderen, nur auf kleinen Handys.
- Du hast das Menü geändert, und unbemerkt hat sich auch der Shop geändert: Du siehst vorher und jetzt, mit einem roten Rahmen.
- Ein Text wurde nie ins Deutsche übersetzt.
- Die neue Version ist langsamer als die vorherige.
- Auf dem Handy öffnet sich das Spiel nicht oder bleibt schwarz, wenn du vom Startbildschirm zurückkommst.

**Was es nicht macht**: Es sagt nicht, ob das Spiel Spaß macht, es entdeckt keinen Fehler in den Regeln, etwa einen falsch gezählten Punktestand, außer du schreibst einen Test dafür, und es ersetzt kein echtes Handy, wenn es um Geschwindigkeit, Akku, Werbung und Käufe geht.

**Was du machst**: Du prüfst einmal die Liste deiner Bildschirme, dann drückst du einen Knopf und liest das Ergebnis. Wenn du eine Änderung wolltest, nimmst du sie mit einem weiteren Knopf an.

## So funktioniert es, Schritt für Schritt

Beim ersten Mal, damit es läuft:

```mermaid
flowchart TD
    copy["Kopiere den Ordner addons/phonelab in dein Projekt"] --> plugin["Schalte das Plugin ein unter Projekteinstellungen > Plugins"]
    plugin --> check["Drücke <b>Check this computer</b>"]
    check --> missing{"Fehlt etwas?"}
    missing -- "ja" --> install["Installiere, was es nennt, etwa Python oder Pillow"]
    install --> check
    missing -- "nein" --> create["Drücke <b>Create the files</b>: es findet deine Bildschirme"]
    create --> list["Prüfe die Liste und ergänze die schwierigen Fälle"]
    list --> test["Drücke <b>Test screens</b>"]
    test --> right{"Stimmen die Bilder?"}
    right -- "nein" --> fix["Korrigiere das Spiel oder die Liste"]
    fix --> test
    right -- "ja" --> accept["Drücke <b>All pictures</b> und <b>Graphics work</b>: sie werden zur Referenz"]
```

Danach, nach jeder Änderung am Spiel:

```mermaid
flowchart TD
    change["Du änderst das Spiel und speicherst"] --> test["Drücke <b>Test screens</b>"]
    test --> opens["Es öffnet jeden Bildschirm, in jedem Handyformat und jeder Sprache"]
    opens --> compares["Es prüft Texte, Knöpfe und 3D-Objekte und vergleicht mit der Referenz"]
    compares --> says{"Was sagt die Zusammenfassung?"}
    says -- "<b>THERE ARE PROBLEMS</b>" --> fix["Korrigiere das Spiel"]
    says -- "<b>SOMETHING CHANGED</b>" --> wanted{"Wolltest du die Änderung?"}
    says -- "<b>ALL OK</b>" --> publish{"Willst du gleich veröffentlichen?"}
    wanted -- "nein" --> fix
    wanted -- "ja" --> accept["Nimm sie an: Sie wird zur neuen Referenz"]
    accept --> publish
    fix --> test
    publish -- "nein" --> change
    publish -- "ja" --> phone["Drücke <b>Test on phone</b> und <b>Compare speed</b>"]
    phone --> fine{"Ist alles in Ordnung?"}
    fine -- "nein" --> fix
    fine -- "ja" --> real["Probiere ein echtes Handy aus, dann veröffentliche"]
```

## Was es prüft

- **Layout**: Texte und Knöpfe außerhalb des Bildschirms, Texte, die aus ihrem Kasten ragen oder abgeschnitten sind, Überlappungen, Zeichen, die in der Schrift fehlen, fehlende Übersetzungen. Es funktioniert vom ersten Lauf an, ohne etwas zum Vergleichen.
- **Bilder**: Jeder Bildschirm wird mit seiner Referenz verglichen, mit einem roten Rahmen um das, was sich geändert hat.
- **3D-Welt**: Objekte, die verschwunden, neu oder an einem anderen Platz sind, Texte in der Welt, eine fehlende Kamera. [Was man wissen sollte](checks.md#3d).
- **Grafikarbeit**: Bildschirme, die von der Grafikkarte mehr verlangen als vorher oder die sich ohne Grund neu zeichnen.
- **Flüssigkeit**: diese Version gegen eine ältere, abwechselnd auf demselben Computer, für den Prozessor und für die Grafikkarte.
- **Simuliertes Handy**: echte Installation, echte Berührungen, Home-Taste, Drehung, Texte und Knöpfe unter der Kamera, Schließen und erneutes Öffnen, und deine eigenen Tests in wenigen Zeilen Python.

Dein Projekt wird nur gelesen: Die Testkopie für das Handy entsteht an einem anderen Ort. Deine Spielstände werden nicht angerührt.

![Das Panel im Editor, mit einem geänderten Bild](../images/panel.png)

## Was du brauchst

- Godot 4.8 ist die Version, mit der es ausprobiert wurde. Das Panel braucht mindestens Godot 4.6.
- Python 3.11 oder neuer, mit Pillow: `python -m pip install Pillow`
- Nur für das Handy: Android Studio mit einem simulierten Handy (ausprobiert wurde es mit Android 14) und eine Android-Exportvorlage, die in deinem Projekt funktioniert.

Es wurde unter Windows 11 ausprobiert. Der Code für macOS und Linux ist vorhanden, aber noch niemand hat ihn ausprobiert.

## In deinem Spiel verwenden

1. Kopiere den Ordner `addons/phonelab` in dein Projekt.
2. Aktiviere **Godot Phone Lab** unter Projekt > Projekteinstellungen > Plugins. Unten im Editor erscheint das Panel **Phone Lab**.
3. Drücke **Check this computer**: Es sagt dir, was fehlt. Drücke dann **Create the files**: Es legt `phonelab.toml` und `tests/phonelab` an, mit einer ersten Liste deiner Bildschirme, die aus dem Projekt gelesen wird.
4. Prüfe die Liste in `tests/phonelab/scenes.gd` und füge die schwierigen Fälle hinzu, die niemand erraten kann: ein verlorenes Spiel mit sehr hohem Punktestand, der längste Name, ein volles Inventar.

```gdscript
extends "res://addons/phonelab/scenes.gd"


func screens() -> Array:
	return ["menu", "shop", "game_over"]


func prepare(screen: String) -> void:
	match screen:
		"menu":
			pass  # die Hauptszene, wie sie sich öffnet
		"shop":
			await open_scene("res://shop.tscn")  # beim Lesen des Projekts gefunden
		"game_over":
			game.score = 9999  # ein schwieriger Fall, von Hand ergänzt
			game.show_page("game_over")
```

5. Speichere und drücke **Test screens**. Sieh dir die Bilder an und mache sie, wenn sie stimmen, mit **All pictures** und **Graphics work** zur Referenz.
6. Füge `addons/phonelab/*` und `tests/*` in deinen Exportvorlagen zu den auszuschließenden Dateien hinzu: Spieler brauchen sie nicht.

Wenn dein Spiel Werbung enthält, lies [dies](configuration.md#ads), bevor du **Test on phone** drückst.

## Knöpfe und Befehle

Alles, was das Panel macht, geht auch in einem Terminal im Ordner des Spiels, zum Beispiel in einem automatischen Build. Alle Befehle beginnen mit `python addons/phonelab/phonelab.py`.

| Knopf | Befehl | Was er macht |
|---|---|---|
| Create the files | `init` | legt die Dateien für ein neues Spiel an, mit einer ersten Liste seiner Bildschirme |
| Check this computer | `doctor` | sagt, was auf diesem Computer fehlt |
| Test screens | `screens` | Layout, Bilder und Grafikarbeit, auf dem PC |
| Test on phone | `phone` | die Tests auf dem simulierten Handy; das dauert einige Minuten |
| Compare speed | `frames` | ist diese Version langsamer als eine ältere? |
| Accept | `accept pictures work defects` | was der letzte Lauf gefunden hat, wird zur Referenz; eines oder mehrere der drei Wörter |

- **Only** oder `--only menu,shop_*` wählt die Bildschirme, Animationen oder Handytests aus.
- **Against** oder `--against v1.2` wählt die ältere Version: etwas, das git kennt, oder einen Ordner.
- `--strict` wertet auch eine Abweichung von der Referenz als Fehler.
- `--skip-build` nimmt noch einmal die letzte Testkopie, und `--leave-on` schaltet das simulierte Handy nicht aus. Beide gelten für `phone`.

Im Panel öffnet ein Doppelklick auf den Namen eines Bildes dieses in voller Größe.

Die Zusammenfassung wird auch in `.phonelab/<command>/summary.txt` gespeichert:

```
THERE ARE PROBLEMS - Star Catch, screens, 25 checks in 0.2 minutes, 2026-12-26 20:05

NEW LAYOUT DEFECTS: 1
  text outside the screen: Prendi tutte le stelle che cadono  (screen menu; language it; 1080x2400)
```

Das Programm endet mit 0, wenn alles in Ordnung ist oder sich nur etwas geändert hat, mit 1 bei Fehlern oder neuen Mängeln, mit 2, wenn es nicht laufen konnte.

## Mit dem Beispiel ausprobieren

Dieses Repository ist selbst ein kleines Godot-Spiel, Star Catch, mit seinen Tests und mit eingeschaltetem Plugin. Lade es herunter, öffne es in Godot und drücke **Test screens**, oder benutze ein Terminal:

```
git clone https://github.com/davidegrazioso/godot-phone-lab
cd godot-phone-lab
python addons/phonelab/phonelab.py doctor
python addons/phonelab/phonelab.py screens
```

Wenn das Terminal Godot nicht findet, setze die Variable `GODOT` auf seinen Pfad.

## Dokumentation

- [Die Liste der Bildschirme](scenes.md)
- [Was geprüft wird und was nicht](checks.md)
- [Tests auf dem simulierten Handy](phone-tests.md)
- [Einstellungen](configuration.md)
- [Wenn etwas nicht funktioniert](troubleshooting.md)

## Findet es wirklich Mängel?

`python selftest.py` macht Kopien des Beispiels und einer kleinen 3D-Szene absichtlich kaputt, auf 23 verschiedene Arten, und prüft, dass jeder Mangel gemeldet wird und dass die gesunden Spiele keine Fehlalarme auslösen. Es drückt auch die Knöpfe des Panels, probiert die erste Liste der Bildschirme an einem Spiel mit mehreren Szenen aus und prüft, dass diese Dokumentation in allen Sprachen dasselbe sagt. Starte es, nachdem du Phone Lab geändert hast.

## Lizenz

[MIT](../../LICENSE). Der Android-Emulator gehört Google und ist nicht enthalten.
