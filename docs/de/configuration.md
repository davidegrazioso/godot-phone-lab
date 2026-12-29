# Einstellungen

[English](../configuration.md) · [Italiano](../it/configuration.md) · **Deutsch** · [Français](../fr/configuration.md) · [Español](../es/configuration.md) · [Português](../pt/configuration.md) · [हिन्दी](../hi/configuration.md) · [简体中文](../zh/configuration.md) · [日本語](../ja/configuration.md)

Die Datei `phonelab.toml` liegt im Ordner des Spiels und gehört in git. `phonelab.local.toml` daneben ist für das, was von deinem Computer abhängt: Sie hat dieselben Einstellungen, hat Vorrang vor der ersten und sollte nicht in git. Alles ist freiwillig.

```toml
languages = ["en"]                          # die erste wird auf dem Handy benutzt
scenes = "tests/phonelab/scenes.gd"         # die Liste der Bildschirme
reference = "tests/phonelab/reference"      # womit verglichen wird: gehört in git
results = ".phonelab"                       # was die Tests schreiben: nicht in git
orientation = "auto"                        # oder "portrait", "landscape"; auto liest das Projekt
godot = ""                                  # das Godot-Programm; auch die Variable GODOT oder --godot

# Die Handyformate. Ohne jedes [[format]] sind es 4: 1080x2400, 1080x2340, 1080x2220 und 720x1600.
[[format]]
name = "1080x2400"
width = 1080
height = 2400
density = 420

[desktop]
jobs = 0                    # wie viele Kopien des Spiels gleichzeitig; 0 entscheidet selbst
timeout = 240               # Sekunden
picture_scale = 0.5         # die Bilder werden in halber Größe aufbewahrt
color_tolerance = 14        # Farbunterschiede bis zu diesem Wert (0-255) zählen nicht
changed_part = 0.0001       # wie viel vom Bild sich ändern muss
moved_object = 0.01         # 3D-Objekte: wie weit sich eines bewegen muss, als Teil des Bildschirms
work_growth = 1.25          # Grafikarbeit: 1.25 meldet einen Anstieg um ein Viertel

[frames]
against = ""                # die ältere Version, wenn --against fehlt
median_growth = 1.2         # der übliche Frame: 1.2 meldet 20 % mehr
worst_growth = 1.4          # der schlechteste Frame: 1.4 meldet 40 % mehr

[phone]
tests = "tests/phonelab/phone_tests.py"
builtin = ["launch", "screens", "resume", "idle", "smoothness"]
cameras = ["left", "middle", "right"]       # Kameras im Bildschirm, die ausprobiert werden; [] probiert keine
preset = "Android"          # der Name der Vorlage unter Projekt > Exportieren
avd = ""                    # das simulierte Handy; leer nimmt das erste
sdk = ""                    # das Android-SDK; auch die Variable ANDROID_HOME
port = 5580                 # eine gerade Zahl: das simulierte Handy der Tests ist emulator-5580
temporary = ""              # wohin es 1 bis 2 GB schreibt, solange es läuft; leer ist der temporäre Ordner des Computers
gpu = "host"                # "swiftshader_indirect" für einen Computer ohne Grafikkarte
window = false              # true zeigt das simulierte Handy
exclude = []                # Ordner, die die Testkopie nicht braucht, etwa ["videos", "store/*"]
build_timeout = 900         # Sekunden
color_tolerance = 60        # wie in [desktop]
changed_part = 0.01         # wie in [desktop]
idle_seconds = 6            # wie lange der Test idle misst
max_idle_fps = 0            # 0 schreibt nur die Zahl in die Zusammenfassung
against = ""                # die ältere Version, wenn --against fehlt
mean_growth = 1.3           # der mittlere Abstand zwischen Frames: 1.3 meldet 30 % mehr
slow_growth = 1.6           # die langsamsten Abstände: 1.6 meldet 60 % mehr
```

<a id="ads"></a>

## Werbung, Server und anderes, das nicht echt sein darf

Die Testkopie öffnet dein Spiel viele Male. Enthält das Spiel Werbung, muss es Testwerbung sein: Klicks auf die eigene echte Werbung können zur Sperrung deines Kontos führen. `[[phone.replace]]` ändert eine Datei der **Kopie**, bevor sie gebaut wird, und `forbidden` hält alles an, wenn ein Text noch in der fertigen Testkopie steckt.

```toml
[phone]
forbidden = ["ca-app-pub-1234567890123456"]      # dein echtes AdMob-Konto

[[phone.replace]]
file = "scripts/ads.gd"
find = 'const USE_REAL_ADS := true'              # ein regulärer Ausdruck
with = 'const USE_REAL_ADS := false'
```

Wenn `find` nicht in der Datei steht, hält Phone Lab an, damit ein geänderter Name nicht unbemerkt die echte Werbung zurückbringt.

## Umgebung für den Build

```toml
[phone.env]
JAVA_TOOL_OPTIONS = "-Xmx4g"
```

Die Variablen unter `[phone.env]` kommen hinzu, wenn die Testkopie exportiert wird.
