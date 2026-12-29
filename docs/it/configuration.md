# Impostazioni

[English](../configuration.md) · **Italiano** · [Deutsch](../de/configuration.md) · [Français](../fr/configuration.md) · [Español](../es/configuration.md) · [Português](../pt/configuration.md) · [हिन्दी](../hi/configuration.md) · [简体中文](../zh/configuration.md) · [日本語](../ja/configuration.md)

Il file `phonelab.toml` è nella cartella del gioco e va messo in git. `phonelab.local.toml`, accanto, è per ciò che dipende dal tuo computer: ha le stesse impostazioni, vince sul primo e deve restare fuori da git. È tutto facoltativo.

```toml
languages = ["en"]                          # la prima è quella usata sul telefono
scenes = "tests/phonelab/scenes.gd"         # l'elenco delle schermate
reference = "tests/phonelab/reference"      # con che cosa confrontare: mettilo in git
results = ".phonelab"                       # ciò che scrivono le prove: tienilo fuori da git
orientation = "auto"                        # oppure "portrait", "landscape"; auto legge il progetto
godot = ""                                  # il programma Godot; anche la variabile GODOT, o --godot

# I formati di telefono. Senza nessun [[format]] sono 4: 1080x2400, 1080x2340, 1080x2220 e 720x1600.
[[format]]
name = "1080x2400"
width = 1080
height = 2400
density = 420

[desktop]
jobs = 0                    # quante copie del gioco alla volta; con 0 decide da solo
timeout = 240               # secondi
picture_scale = 0.5         # le immagini sono conservate a metà grandezza
color_tolerance = 14        # le differenze di colore fino a questa (0-255) non contano
changed_part = 0.0001       # quanta parte dell'immagine deve cambiare
moved_object = 0.01         # oggetti 3D: di quanto deve spostarsi uno, come parte dello schermo
work_growth = 1.25          # lavoro grafico: 1.25 segnala un aumento di un quarto

[frames]
against = ""                # la versione più vecchia, quando non c'è --against
median_growth = 1.2         # il fotogramma normale: 1.2 segnala il 20% in più
worst_growth = 1.4          # il fotogramma peggiore: 1.4 segnala il 40% in più

[phone]
tests = "tests/phonelab/phone_tests.py"
builtin = ["launch", "screens", "resume", "idle", "smoothness"]
cameras = ["left", "middle", "right"]       # fotocamere nello schermo da provare; [] non ne prova nessuna
preset = "Android"          # il nome del preset in Progetto > Esporta
avd = ""                    # il telefono simulato; vuoto prende il primo
sdk = ""                    # l'SDK di Android; anche la variabile ANDROID_HOME
port = 5580                 # un numero pari: il telefono simulato delle prove è emulator-5580
temporary = ""              # dove scrive 1 o 2 GB mentre è acceso; vuoto è la cartella temporanea del computer
gpu = "host"                # "swiftshader_indirect" per un computer senza scheda grafica
window = false              # true mostra il telefono simulato
exclude = []                # cartelle che non servono nella copia di prova, come ["videos", "store/*"]
build_timeout = 900         # secondi
color_tolerance = 60        # come in [desktop]
changed_part = 0.01         # come in [desktop]
idle_seconds = 6            # per quanto misura la prova idle
max_idle_fps = 0            # 0 scrive solo il numero nel riepilogo
against = ""                # la versione più vecchia, quando non c'è --against
mean_growth = 1.3           # l'intervallo medio tra i fotogrammi: 1.3 segnala il 30% in più
slow_growth = 1.6           # gli intervalli più lenti: 1.6 segnala il 60% in più
```

<a id="ads"></a>

## Pubblicità, server e altre cose che non devono essere vere

La copia di prova apre il tuo gioco molte volte. Se il gioco ha la pubblicità, deve usare quella di prova: cliccare sui propri annunci veri può far sospendere il tuo account. `[[phone.replace]]` cambia un file della **copia** prima di costruirla, e `forbidden` ferma tutto se un testo si trova ancora nella copia di prova finita.

```toml
[phone]
forbidden = ["ca-app-pub-1234567890123456"]      # il tuo vero account AdMob

[[phone.replace]]
file = "scripts/ads.gd"
find = 'const USE_REAL_ADS := true'              # un'espressione regolare
with = 'const USE_REAL_ADS := false'
```

Se `find` non è nel file, Phone Lab si ferma, così un cambio di nome non riporta in silenzio la pubblicità vera.

## Ambiente per la compilazione

```toml
[phone.env]
JAVA_TOOL_OPTIONS = "-Xmx4g"
```

Le variabili sotto `[phone.env]` vengono aggiunte quando si esporta la copia di prova.
