# Die Liste der Bildschirme

[English](../scenes.md) · [Italiano](../it/scenes.md) · **Deutsch** · [Français](../fr/scenes.md) · [Español](../es/scenes.md) · [Português](../pt/scenes.md) · [हिन्दी](../hi/scenes.md) · [简体中文](../zh/scenes.md) · [日本語](../ja/scenes.md)

Die Datei `tests/phonelab/scenes.gd` sagt Phone Lab, welche Bildschirme und Animationen dein Spiel hat und wie man zu jedem davon kommt. Dieselbe Datei wird auf dem PC und auf dem simulierten Handy verwendet.

```gdscript
extends "res://addons/phonelab/scenes.gd"


func screens() -> Array:
	return ["menu", "shop", "game_over"]


func prepare(screen: String) -> void:
	match screen:
		"menu":
			game.show_page("menu")
		"shop":
			game.coins = 250
			game.show_page("shop")
		"game_over":
			game.score = 9999
			game.show_page("game_over")
```

`game` ist die laufende Hauptszene. Sie wird vor jedem Bildschirm neu gestartet, damit nichts vom vorherigen übrig bleibt. `tree` ist der `SceneTree`: Autoloads findest du unter `tree.root.get_node("Name")`.

## Die erste Liste

**Create the files** oder `init` schreibt die erste Liste, indem es das Projekt liest, ohne es zu starten. Sie enthält:

- die Hauptszene;
- die Szenen, die den Bildschirm füllen, und die, die dein Spiel mit `change_scene_to_file()` öffnet;
- die darin versteckten Seiten, etwa einen Shop, der erscheint, wenn man einen Knopf drückt.

Es ist eine Vermutung: Nimm heraus, was kein Bildschirm ist. Eine so geöffnete Seite kann Texte zeigen, die noch nicht ausgefüllt sind, weil das Spiel sie nicht vorbereitet hat. Die schwierigen Fälle lassen sich nicht erraten: Füge sie von Hand hinzu. Die Sprachen kommen aus den Übersetzungen des Projekts.

Bei einem Spiel in 3D nennt es auch die Orte, die nicht in der Liste stehen, weil das Spiel oft etwas vorbereiten muss, bevor es sie öffnet. Wie man dorthin kommt, steht weiter unten.

Vier Funktionen helfen in `prepare()`:

| Funktion | Was sie macht |
|---|---|
| `open_scene(path)` | öffnet eine andere Szene anstelle der Hauptszene; schreibe `await` davor. Spiele, die `change_scene_to_file()` benutzen, brauchen sie |
| `open_page(page, in_its_way)` | zeigt eine versteckte Seite und versteckt die Seiten, die im Weg sind; es sind Node-Pfade ab der Wurzel der Szene |
| `wait_for_node(name)` | wartet, bis das Spiel einen Node mit diesem Namen hinzufügt, zum Beispiel ein Level, und gibt ihn zurück; schreibe `await` davor |
| `play_then_stop(seconds)` | lässt das Spiel einige Sekunden weiterlaufen, gezählt ab dem Öffnen oder ab dem Node von `wait_for_node()`, und hält es dann dort an; schreibe `await` davor |

### Ein Spiel in 3D

Wenn sich ein Level öffnet, sobald der Spieler einen Knopf drückt, drücke ihn ebenfalls und warte auf das Level:

```gdscript
func prepare(screen: String) -> void:
	match screen:
		"town_at_night":
			game.get_node("%Night").button_pressed = true
			game.get_node("%Van").pressed.emit()  # wie der Spieler
			await wait_for_node("Town")
			await play_then_stop(1.5)  # der Lieferwagen fällt auf die Straße, dann steht alles still
```

In einem Spiel, in dem sich Dinge von selbst bewegen, ende mit `play_then_stop(seconds)`. Das Spiel läuft diese Zeit weiter und hält dann an, immer beim selben Schritt seiner Physik. Ohne das sind zwei Bilder vom Handy nie gleich.

## Was du festlegen kannst

| Funktion | Wofür sie da ist | Wenn du sie weglässt |
|---|---|---|
| `screens()` | Namen der Bildschirme (Buchstaben, Ziffern, `_` und `-`) | keine Bildschirme |
| `prepare(screen)` | bringt das Spiel auf diesen Bildschirm; darf `await` benutzen | nichts |
| `settle_frames(screen)` | Frames, die nach `prepare()` gewartet wird; 60 sind eine Sekunde | 10 |
| `animations()` | Namen der Animationen, deren Flüssigkeit gemessen wird | keine Animationen |
| `play(animation)` | startet eine davon | nichts |
| `animation_frames(animation)` | wie lange sie gemessen wird, in Frames | 120 |
| `main_scene()` | die Szene, die gestartet wird | die Hauptszene des Projekts |
| `set_language(language)` | wechselt die Sprache | `TranslationServer.set_locale()` |
| `extra_texts()` | Texte, die dein Spiel selbst zeichnet, siehe unten | keine |
| `ignore(screen, kind, what)` | gibt `true` für einen Mangel zurück, der Absicht ist | `false` |
| `state()` | was die [Handytests](phone-tests.md) über das Spiel lesen können | leer |

## Ratschläge

- **Zeige die schwierigen Fälle**: den längsten Namen, die höchste Zahl, das volle Inventar. Ein leerer Bildschirm versteckt Mängel.
- **Nichts Zufälliges.** Zwei Läufe müssen dasselbe Bild ergeben. Benutze feste Startwerte und halte mit `game.set_process(false)` an, was sich bewegt, wenn es keine Rolle spielt. Die Zeit läuft pro Frame immer um eine sechzigstel Sekunde weiter, deshalb sind Tweens und `AnimationPlayer` schon wiederholbar. `Time.get_ticks_msec()` und das Datum sind es nicht.
- **Container brauchen einen Frame.** Wenn du etwas von Hand anordnest und dafür die Größe eines bisher versteckten Containers benutzt, warte zuerst mit `await tree.process_frame` darauf. Das Beispielspiel macht das in seinem Bildschirm `game`.
- **Spielstände** sind immer leer, wenn ein Test auf dem PC startet. Setze in `prepare()`, was du brauchst.

## Von Hand gezeichnete Texte

Die Layoutprüfungen lesen die Position von `Label`, `RichTextLabel` und Knöpfen. Ein Text, der in `_draw()` mit `draw_string()` gezeichnet wird, ist für sie unsichtbar, außer du listest ihn auf:

```gdscript
func extra_texts() -> Array:
	return [{"text": "Combo x3", "rect": Rect2(40, 200, 180, 40)}]
```

Das Rechteck ist in Viewport-Koordinaten angegeben.
