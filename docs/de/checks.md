# Was geprüft wird

[English](../checks.md) · [Italiano](../it/checks.md) · **Deutsch** · [Français](../fr/checks.md) · [Español](../es/checks.md) · [Português](../pt/checks.md) · [हिन्दी](../hi/checks.md) · [简体中文](../zh/checks.md) · [日本語](../ja/checks.md)

## Auf dem PC: `screens`

Jeder Bildschirm wird in jedem Format und jeder Sprache zweimal geöffnet: ohne Fenster für das Layout und mit einem kleinen Fenster für die Bilder. Das Spiel läuft in einem Viewport, der so groß ist wie das Handy, mit den Streckungseinstellungen deines Projekts, die Größe deines Monitors spielt also keine Rolle.

### Layout

Es beruht auf der Position der Nodes, nicht auf dem Bild, braucht deshalb keine Referenz und funktioniert vom ersten Lauf an. Die Zusammenfassung ist auf Englisch:

| In der Zusammenfassung | Bedeutung |
|---|---|
| `text outside the screen`, `button outside the screen` | Text oder Knopf außerhalb des Bildschirms, auch nur teilweise; was in einem `ScrollContainer` liegt oder in einem Node, der seinen Inhalt beschneidet, zählt nicht. Die Knöpfe für Finger, `TouchScreenButton`, gehören dazu |
| `text leaves its box` | der Text ragt aus dem `Panel`, `PanelContainer`, `ColorRect` oder `NinePatchRect`, auf dem er liegt |
| `text is cut` | ein `Label`, `RichTextLabel` oder Knopf, der seinen Text kürzt, damit er passt |
| `texts overlap`, `buttons overlap`, `text and button overlap` | Texte und Knöpfe überlappen sich; was ein undurchsichtiger Kasten verdeckt, zählt nicht |
| `characters missing from the font` | die Schrift würde ein leeres Kästchen zeigen oder das Zeichen vom System leihen, das von Handy zu Handy anders ist |
| `missing translation` | ein Schlüssel, den andere Sprachen haben und diese nicht |
| `text partly hidden by an object` | nur für Texte, die mit `Label3D` in einer 3D-Welt stehen |
| `3D world without a camera` | es gibt 3D-Objekte, aber keine Kamera, die sie zeigt |
| `text under the camera`, `button under the camera` | nur auf dem simulierten Handy: Eine Kamera im Bildschirm verdeckt einen Teil eines Textes oder mehr als ein Zehntel eines Knopfes |

Ein Mangel, der vorerst bleiben muss, kommt mit **Known defects** oder `accept defects` zu den bekannten: Von da an werden nur neue gemeldet. Ein Mangel, der Absicht ist, gehört in `ignore()`, in der [Liste der Bildschirme](scenes.md).

### Bilder

Jedes Bild wird mit dem in `tests/phonelab/reference/desktop` verglichen. Hat es sich geändert, enthalten die Ergebnisse eine Datei, deren Name mit `CHANGED_` beginnt: links vorher, rechts jetzt, mit einem roten Rahmen um den Unterschied.

![Ein geändertes Bild: links vorher, rechts jetzt](../images/changed.png)

Eine Änderung ist kein Fehler: Sie ist in Ordnung, wenn du sie wolltest. **All pictures** oder `accept pictures` macht sie zur neuen Referenz. Mit `--strict` zählt sie als Fehler, was in einem automatischen Build nützlich ist.

### Objekte der 3D-Welt

Der Platz jedes 3D-Objekts auf dem Bildschirm wird mit dem früheren verglichen, im ersten Format und in der ersten Sprache. Die Zusammenfassung sagt `3D object gone` (verschwunden), `new 3D object` (neu) oder `3D object moved` (verschoben), wenn es sich um mehr als 1 % des Bildschirms bewegt hat, mit dem Namen des Objekts. Wenn sich fast alles bewegt hat, steht das in einer einzigen Zeile: Wahrscheinlich ist die Kamera an einem anderen Platz.

Auch das sind Änderungen und keine Fehler: **All pictures** nimmt sie zusammen mit den Bildern an. Partikel bleiben außen vor, weil sie nie zweimal am selben Platz sind.

### Grafikarbeit

Das ist die Zahl der Zeichenaufrufe und Formen, die an die Grafikkarte gehen, Schatten eingeschlossen, und der Nodes, die sich bei jedem Frame neu zeichnen, für einen Bildschirm, der stillsteht. Anders als Bilder pro Sekunde hängen diese Zahlen nicht vom PC ab. Ein Anstieg um mehr als ein Viertel wird gemeldet. Mit der dritten Zahl findet man gut ein Label, das ständig aktualisiert wird, ohne sich zu ändern.

## Auf dem PC: `frames`

Ist diese Version langsamer als eine ältere? Beide spielen dieselben Animationen abwechselnd auf demselben PC ab. Phone Lab misst die Zeit, die jeder Frame den Prozessor kostet, ohne Fenster, und dann die Grafikkarte, mit einem kleinen Fenster. Für jeden Frame zählt der schnellste Durchgang, damit andere Programme nicht stören. Es gibt 3 Durchgänge und bis zu 6, wenn etwas langsamer aussieht. Zwei Dinge werden gemeldet:

- `SLOWER FRAMES`: Der übliche Frame dauert mindestens 20 % länger und mindestens 0,3 ms länger beim Prozessor oder 0,1 ms länger bei der Grafikkarte.
- `A NEW STUTTER`: Der schlechteste Frame dauert mindestens 40 % länger und mindestens 2 ms länger beim Prozessor oder 1 ms länger bei der Grafikkarte.

Die Grafikkarte eines PCs ist viel schneller als die eines Handys, deshalb kann ein kleiner Unterschied hier dort ein großer sein. Die Zahl einer einzelnen Version sagt nichts aus: Nur der Vergleich zählt.

Die ältere Version ist ein git-Tag, -Branch oder -Commit oder ein Ordner (sein Pfad beginnt im Ordner des Spiels). Sie bekommt das heutige `addons/phonelab` und die heutige Liste der Bildschirme, deshalb lässt sich eine Animation nicht vergleichen, die etwas benutzt, das die ältere Version nicht hatte.

## Auf dem simulierten Handy: `phone`

| Test | Was er macht |
|---|---|
| `launch` | ohne gespeicherte Daten öffnet sich das Spiel und zeigt etwas an |
| `screens` | jeder Bildschirm in jedem Format: dieselben Layoutprüfungen, vom Spiel auf dem Handy ausgeführt, und Bilder im Vergleich mit `reference/phone` |
| `resume` | Home-Taste und zurück: Das Spiel ist im Vordergrund, antwortet und ist nicht schwarz |
| `idle` | wie oft pro Sekunde der erste Bildschirm gezeichnet wird, während ihn niemand berührt, mit einer Grenze, wenn du `max_idle_fps` setzt |
| deine eigenen | siehe [Tests auf dem simulierten Handy](phone-tests.md) |
| `smoothness` | nur mit `--against`: die Abstände zwischen den Frames, wie Android sie zählt, verglichen mit der älteren Version |

Nach jedem Test wird das Protokoll des Handys nach Skriptfehlern, Abstürzen und Hängern durchsucht.

<a id="cameras"></a>

### Kameras im Bildschirm

Viele Handys haben eine Kamera im Bildschirm oder eine Aussparung. Am Ende von `screens`, im ersten Format, tut Android so, als gäbe es eine Kamera oben links, dann eine Aussparung in der Mitte, dann eine Kamera oben rechts, und jeder Bildschirm wird mit jeder davon noch einmal geöffnet. Die Namen dieser Bilder beginnen mit `camera_`, und sie werden mit keiner Referenz verglichen. Die schwarze Form darin ist der Bereich, den Spiele laut Android frei lassen sollen, etwas größer als die Kamera selbst.

Links und rechts gelten für ein aufrecht gehaltenes Handy. Im Querformat liegt dieselbe Kamera in der Nähe des einen Daumens und, wenn das Handy andersherum gedreht wird, in der Nähe des anderen. Deshalb wird ein Spiel im Querformat, das sich drehen kann, mit `Sensor Landscape` als Ausrichtung in den Projekteinstellungen, in beiden Richtungen ausprobiert. In der Zusammenfassung steht dann `turned the other way`, und der Name des Bildes enthält `turned`.

Um Platz zu machen, fragt ein Spiel mit `DisplayServer.get_display_cutouts()`, wo die Kamera ist, oder mit `DisplayServer.get_display_safe_area()`, welcher Teil des Bildschirms frei ist. Was in einem `ScrollContainer` liegt, zählt nicht. Mit `cameras` in den [Einstellungen](configuration.md) wählst du, welche ausprobiert werden.

<a id="3d"></a>

## Spiele in 3D

Was in 2D geprüft wird, wird auch in 3D geprüft: Texte und Knöpfe, Bilder, Grafikarbeit, Flüssigkeit und das simulierte Handy mit echten Berührungen, auch auf 3D-Objekten. Zusätzlich schaut Phone Lab in die Welt hinein: auf ihre Objekte, ihre Texte und ihre Kamera. Die Bilder auf dem PC entstehen mit dem Renderer, den dein Projekt auf Handys benutzt.

Es wurde mit einer kleinen Szene und mit einem vollständigen Spiel ausprobiert, Truck Town, einem der offiziellen Beispiele von Godot. In Kopien dieses Spiels, die auf 16 verschiedene Arten kaputt gemacht wurden, hat es alle 16 bemerkt, und beim gesunden Spiel gab es keinen Fehlalarm. Was man wissen sollte:

- Es weiß nicht, wo ein Objekt sein sollte: Es sagt dir, was sich gegenüber der Referenz geändert hat. Sieh dir die ersten Bilder genau an.
- Eine `GridMap` wird nicht als Objekt geprüft, und eine `MultiMeshInstance3D` zählt als ein einziges Objekt: Was sich darin ändert, fällt nur im Bild auf.
- Nur eine `MeshInstance3D`, die nicht durchsichtig ist und kein Skelett hat, kann einen Text verdecken.
- In einem Spiel mit bewegter Kamera kann ein Text der Welt, den der Bildschirmrand abschneidet, normal sein. Nimm ihn einmal mit **Known defects** an oder trage ihn in `ignore()` ein.
- Ein Handy hat mit 3D viel mehr Mühe als ein PC: Vergleiche auch mit `phone --against` und probiere ein echtes Handy aus.

## Was nicht geprüft wird

Echte Geschwindigkeit, Wärme und Akku eines Handys, Ton, echte Werbung und Käufe, Dienste wie Play Games, Kameras und Aussparungen in anderen Formen und Größen, und ob das Spiel gut aussieht und Spaß macht. Ein simuliertes Handy benutzt Prozessor und Grafikkarte des PCs, probiere dein Spiel also weiterhin auch auf einem echten Handy aus.
