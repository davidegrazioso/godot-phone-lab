# Ajustes

[English](../configuration.md) · [Italiano](../it/configuration.md) · [Deutsch](../de/configuration.md) · [Français](../fr/configuration.md) · **Español** · [Português](../pt/configuration.md) · [हिन्दी](../hi/configuration.md) · [简体中文](../zh/configuration.md) · [日本語](../ja/configuration.md)

El archivo `phonelab.toml` está en la carpeta del juego y va en git. `phonelab.local.toml`, a su lado, es para lo que depende de tu ordenador: tiene los mismos ajustes, gana al primero y debe quedarse fuera de git. Todo es opcional.

```toml
languages = ["en"]                          # el primero es el que se usa en el teléfono
scenes = "tests/phonelab/scenes.gd"         # la lista de pantallas
reference = "tests/phonelab/reference"      # con qué comparar: ponlo en git
results = ".phonelab"                       # lo que escriben las pruebas: déjalo fuera de git
orientation = "auto"                        # o "portrait", "landscape"; auto lee el proyecto
godot = ""                                  # el programa Godot; también la variable GODOT, o --godot

# Los formatos de teléfono. Sin ningún [[format]] hay 4: 1080x2400, 1080x2340, 1080x2220 y 720x1600.
[[format]]
name = "1080x2400"
width = 1080
height = 2400
density = 420

[desktop]
jobs = 0                    # cuántas copias del juego a la vez; con 0 decide por sí solo
timeout = 240               # segundos
picture_scale = 0.5         # las imágenes se guardan a la mitad de su tamaño
color_tolerance = 14        # las diferencias de color hasta este valor (0-255) no cuentan
changed_part = 0.0001       # cuánta parte de la imagen tiene que cambiar
moved_object = 0.01         # objetos 3D: cuánto tiene que moverse uno, como parte de la pantalla
work_growth = 1.25          # trabajo gráfico: 1.25 avisa de un aumento de un cuarto

[frames]
against = ""                # la versión más antigua, cuando no se da --against
median_growth = 1.2         # el fotograma normal: 1.2 avisa de un 20 % más
worst_growth = 1.4          # el peor fotograma: 1.4 avisa de un 40 % más

[phone]
tests = "tests/phonelab/phone_tests.py"
builtin = ["launch", "screens", "resume", "idle", "smoothness"]
cameras = ["left", "middle", "right"]       # cámaras en la pantalla que se prueban; [] no prueba ninguna
preset = "Android"          # el nombre del ajuste en Proyecto > Exportar
avd = ""                    # el teléfono simulado; vacío toma el primero
sdk = ""                    # el SDK de Android; también la variable ANDROID_HOME
port = 5580                 # un número par: el teléfono simulado de las pruebas es emulator-5580
temporary = ""              # dónde escribe 1 o 2 GB mientras está encendido; vacío es la carpeta temporal del ordenador
gpu = "host"                # "swiftshader_indirect" para un ordenador sin tarjeta gráfica
window = false              # true muestra el teléfono simulado
exclude = []                # carpetas que no hacen falta en la copia de prueba, como ["videos", "store/*"]
build_timeout = 900         # segundos
color_tolerance = 60        # como en [desktop]
changed_part = 0.01         # como en [desktop]
idle_seconds = 6            # cuánto tiempo mide la prueba idle
max_idle_fps = 0            # 0 solo escribe el número en el resumen
against = ""                # la versión más antigua, cuando no se da --against
mean_growth = 1.3           # el intervalo medio entre fotogramas: 1.3 avisa de un 30 % más
slow_growth = 1.6           # los intervalos más lentos: 1.6 avisa de un 60 % más
```

<a id="ads"></a>

## Anuncios, servidores y otras cosas que no deben ser reales

La copia de prueba abre tu juego muchas veces. Si el juego tiene anuncios, debe usar los de prueba: hacer clic en tus propios anuncios reales puede hacer que suspendan tu cuenta. `[[phone.replace]]` cambia un archivo de la **copia** antes de construirla, y `forbidden` lo detiene todo si un texto sigue dentro de la copia de prueba terminada.

```toml
[phone]
forbidden = ["ca-app-pub-1234567890123456"]      # tu cuenta real de AdMob

[[phone.replace]]
file = "scripts/ads.gd"
find = 'const USE_REAL_ADS := true'              # una expresión regular
with = 'const USE_REAL_ADS := false'
```

Si `find` no está en el archivo, Phone Lab se detiene, para que un cambio de nombre no traiga de vuelta en silencio los anuncios reales.

## Entorno para la compilación

```toml
[phone.env]
JAVA_TOOL_OPTIONS = "-Xmx4g"
```

Las variables bajo `[phone.env]` se añaden cuando se exporta la copia de prueba.
