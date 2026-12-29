# Réglages

[English](../configuration.md) · [Italiano](../it/configuration.md) · [Deutsch](../de/configuration.md) · **Français** · [Español](../es/configuration.md) · [Português](../pt/configuration.md) · [हिन्दी](../hi/configuration.md) · [简体中文](../zh/configuration.md) · [日本語](../ja/configuration.md)

Le fichier `phonelab.toml` est dans le dossier du jeu et va dans git. `phonelab.local.toml`, à côté, est pour ce qui dépend de ton ordinateur : il a les mêmes réglages, l'emporte sur le premier et doit rester hors de git. Tout est facultatif.

```toml
languages = ["en"]                          # la première est celle du téléphone
scenes = "tests/phonelab/scenes.gd"         # la liste des écrans
reference = "tests/phonelab/reference"      # à quoi comparer : mets-le dans git
results = ".phonelab"                       # ce que les tests écrivent : garde-le hors de git
orientation = "auto"                        # ou "portrait", "landscape" ; auto lit le projet
godot = ""                                  # le programme Godot ; aussi la variable GODOT, ou --godot

# Les formats de téléphone. Sans aucun [[format]], il y en a 4 : 1080x2400, 1080x2340, 1080x2220 et 720x1600.
[[format]]
name = "1080x2400"
width = 1080
height = 2400
density = 420

[desktop]
jobs = 0                    # combien de copies du jeu à la fois ; 0 décide tout seul
timeout = 240               # secondes
picture_scale = 0.5         # les images sont gardées à la moitié de leur taille
color_tolerance = 14        # les écarts de couleur jusqu'à cette valeur (0-255) ne comptent pas
changed_part = 0.0001       # quelle part de l'image doit changer
moved_object = 0.01         # objets 3D : de combien l'un doit bouger, en part de l'écran
work_growth = 1.25          # travail graphique : 1.25 signale une hausse d'un quart

[frames]
against = ""                # la version plus ancienne, quand --against n'est pas donné
median_growth = 1.2         # l'image habituelle : 1.2 signale 20 % de plus
worst_growth = 1.4          # la pire image : 1.4 signale 40 % de plus

[phone]
tests = "tests/phonelab/phone_tests.py"
builtin = ["launch", "screens", "resume", "idle", "smoothness"]
cameras = ["left", "middle", "right"]       # caméras dans l'écran à essayer ; [] n'en essaie aucune
preset = "Android"          # le nom du préréglage dans Projet > Exporter
avd = ""                    # le téléphone simulé ; vide prend le premier
sdk = ""                    # le SDK Android ; aussi la variable ANDROID_HOME
port = 5580                 # un nombre pair : le téléphone simulé des tests est emulator-5580
temporary = ""              # où il écrit 1 ou 2 Go tant qu'il est allumé ; vide : le dossier temporaire de l'ordinateur
gpu = "host"                # "swiftshader_indirect" pour un ordinateur sans carte graphique
window = false              # true montre le téléphone simulé
exclude = []                # dossiers inutiles dans la copie de test, comme ["videos", "store/*"]
build_timeout = 900         # secondes
color_tolerance = 60        # comme dans [desktop]
changed_part = 0.01         # comme dans [desktop]
idle_seconds = 6            # combien de temps mesure le test idle
max_idle_fps = 0            # 0 écrit seulement le nombre dans le résumé
against = ""                # la version plus ancienne, quand --against n'est pas donné
mean_growth = 1.3           # l'intervalle moyen entre les images : 1.3 signale 30 % de plus
slow_growth = 1.6           # les intervalles les plus lents : 1.6 signale 60 % de plus
```

<a id="ads"></a>

## Publicités, serveurs et autres choses qui ne doivent pas être vraies

La copie de test ouvre ton jeu de nombreuses fois. Si le jeu contient de la publicité, ce doit être de la publicité de test : cliquer sur ses propres annonces réelles peut faire suspendre ton compte. `[[phone.replace]]` change un fichier de la **copie** avant de la construire, et `forbidden` arrête tout si un texte se trouve encore dans la copie de test terminée.

```toml
[phone]
forbidden = ["ca-app-pub-1234567890123456"]      # ton vrai compte AdMob

[[phone.replace]]
file = "scripts/ads.gd"
find = 'const USE_REAL_ADS := true'              # une expression régulière
with = 'const USE_REAL_ADS := false'
```

Si `find` n'est pas dans le fichier, Phone Lab s'arrête, pour qu'un changement de nom ne ramène pas en silence les vraies publicités.

## Environnement pour la compilation

```toml
[phone.env]
JAVA_TOOL_OPTIONS = "-Xmx4g"
```

Les variables sous `[phone.env]` sont ajoutées quand la copie de test est exportée.
