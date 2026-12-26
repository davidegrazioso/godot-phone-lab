# Wenn etwas nicht funktioniert

[English](../troubleshooting.md) · [Italiano](../it/troubleshooting.md) · **Deutsch** · [Français](../fr/troubleshooting.md) · [Español](../es/troubleshooting.md) · [Português](../pt/troubleshooting.md) · [हिन्दी](../hi/troubleshooting.md) · [简体中文](../zh/troubleshooting.md) · [日本語](../ja/troubleshooting.md)

**Check this computer** oder `python addons/phonelab/phonelab.py doctor` sagt, was fehlt. Die Protokolle liegen in `.phonelab`.

**Das Panel meldet, dass Phone Lab nicht gestartet ist („Phone Lab did not start“).** Python oder Pillow fehlt, oder Godot findet Python nicht. Trage den vollständigen Pfad des Python-Programms unter Editor > Editoreinstellungen > Phone Lab > Python ein.

**Das Panel testet das Spiel, wie es vor der letzten Änderung war.** Die Tests lesen die Dateien auf der Festplatte: Speichere zuerst Szenen und Skripte.

**Godot wird nicht gefunden.** Das passiert nur im Terminal: Das Panel benutzt das Godot, in dem es sich befindet. Setze die Variable `GODOT` oder schreibe `godot = "C:/path/to/Godot.exe"` in `phonelab.local.toml`. Unter Windows wird automatisch die `_console.exe` daneben benutzt, weil die andere ihre Meldungen nicht ausgibt.

**Die Testkopie wurde nicht gebaut.** Lies `.phonelab/phone/build.txt`. Meist fehlen die Exportvorlagen (Editor > Exportvorlagen verwalten), oder der Pfad zu Java oder zum Android-SDK steht nicht unter Editor > Editoreinstellungen > Export > Android. Stelle zuerst sicher, dass du das Spiel aus Godot exportieren kannst.

**Das simulierte Handy startet nicht.** Lies `.phonelab/phone/emulator.txt`. Die Virtualisierung muss im BIOS eingeschaltet sein (oft „SVM Mode“ oder „Intel VT-x“). Wenn dasselbe simulierte Handy in Android Studio offen ist, schließe es. Es braucht auch einige GB freien Speicherplatz.

**Die Bilder auf dem Handy sind schwarz.** Der Emulator kann die Shader nicht wieder einlesen, die das Spiel beim ersten Mal gespeichert hat. Phone Lab löscht sie, bevor es das Spiel öffnet. Passiert es trotzdem noch, versuche `gpu = "swiftshader_indirect"`.

**Die Handytests melden Fehler, die es nicht gibt.** Das simulierte Handy braucht einen freien Computer. Laufen andere anspruchsvolle Programme, fällt es auf wenige Bilder pro Sekunde und verliert Berührungen. Starte `screens` und `phone` nicht gleichzeitig.

**Auf einem anderen Computer ändern sich die Bilder.** Verschiedene Grafikkarten zeichnen Kanten leicht unterschiedlich. Erstelle die Referenzbilder auf dem Computer, auf dem die Tests laufen, oder erhöhe `color_tolerance` und `changed_part`. Die Referenzen für das Handy hängen auch von der Android-Version ab.

**Ein Bild ändert sich bei jedem Lauf.** Etwas auf diesem Bildschirm ist zufällig oder benutzt die Uhr. Siehe die Ratschläge in [Die Liste der Bildschirme](scenes.md).

**Was ein Autoload zeichnet, fehlt in den Bildern.** Auf dem PC läuft das Spiel in einem eigenen Viewport, und Autoloads bleiben außerhalb. Die Tests auf dem Handy sehen sie.

**`missing translation` findet nichts.** Es funktioniert mit `.po`-Dateien und mit `Translation`-Ressourcen, die ihre Liste der Schlüssel behalten. Aus `.csv` importierte Übersetzungen sind standardmäßig komprimiert und behalten sie nicht: Schalte die Komprimierung im Tab Importieren aus.
