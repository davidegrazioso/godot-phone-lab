# Godot Phone Lab

[English](../../README.md) · [Italiano](../it/README.md) · [Deutsch](../de/README.md) · [Français](../fr/README.md) · **Español** · [Português](../pt/README.md) · [हिन्दी](../hi/README.md) · [简体中文](../zh/README.md) · [日本語](../ja/README.md)

Pruebas automáticas de lo que ven los jugadores en un juego de Godot, en 2D o en 3D. Phone Lab abre por ti cada pantalla de tu juego, en los formatos de teléfono más comunes y en cada idioma, en el PC y en un teléfono Android simulado, y te dice qué se ha roto. Pulsas un botón en el editor, o lanzas un comando, y lees un breve resumen.

## Para qué sirve

Con 10 pantallas, 9 idiomas y 4 formatos de teléfono hay 360 pantallas que mirar después de cada cambio. Phone Lab las mira por ti. Algunos ejemplos de lo que encuentra:

- El título cabe en inglés, pero en italiano es más largo y se sale de la pantalla.
- Un botón acaba encima de otro, solo en los teléfonos pequeños.
- Has cambiado el menú y, sin darte cuenta, también ha cambiado la tienda: ves antes y ahora, con un marco rojo.
- Un texto nunca se tradujo al alemán.
- La nueva versión es más lenta que la anterior.
- En el teléfono el juego no se abre, o se queda en negro cuando vuelves de la pantalla de inicio.

**Qué no hace**: no dice si el juego es divertido, no descubre un error en las reglas, como una puntuación mal contada, a menos que escribas una prueba para ello, y no sustituye a un teléfono real para la velocidad, la batería, los anuncios y las compras.

**Qué haces tú**: revisas una vez la lista de tus pantallas, luego pulsas un botón y lees el resultado. Si querías un cambio, lo aceptas con otro botón.

## Cómo funciona, paso a paso

La primera vez, para que funcione:

```mermaid
flowchart TD
    copy["Copia la carpeta addons/phonelab en tu proyecto"] --> plugin["Activa el plugin en Ajustes del proyecto > Plugins"]
    plugin --> check["Pulsa <b>Check this computer</b>"]
    check --> missing{"¿Falta algo?"}
    missing -- "sí" --> install["Instala lo que dice, por ejemplo Python o Pillow"]
    install --> check
    missing -- "no" --> create["Pulsa <b>Create the files</b>: encuentra tus pantallas"]
    create --> list["Revisa la lista y añade los casos difíciles"]
    list --> test["Pulsa <b>Test screens</b>"]
    test --> right{"¿Están bien las imágenes?"}
    right -- "no" --> fix["Corrige el juego o la lista"]
    fix --> test
    right -- "sí" --> accept["Pulsa <b>All pictures</b> y <b>Graphics work</b>: pasan a ser la referencia"]
```

Después, tras cada cambio en el juego:

```mermaid
flowchart TD
    change["Cambias el juego y guardas"] --> test["Pulsa <b>Test screens</b>"]
    test --> opens["Abre cada pantalla, en cada formato de teléfono e idioma"]
    opens --> compares["Comprueba textos, botones y objetos 3D, y compara con la referencia"]
    compares --> says{"¿Qué dice el resumen?"}
    says -- "<b>THERE ARE PROBLEMS</b>" --> fix["Corrige el juego"]
    says -- "<b>SOMETHING CHANGED</b>" --> wanted{"¿Querías el cambio?"}
    says -- "<b>ALL OK</b>" --> publish{"¿Vas a publicar?"}
    wanted -- "no" --> fix
    wanted -- "sí" --> accept["Acéptalo: pasa a ser la nueva referencia"]
    accept --> publish
    fix --> test
    publish -- "no" --> change
    publish -- "sí" --> phone["Pulsa <b>Test on phone</b> y <b>Compare speed</b>"]
    phone --> fine{"¿Está todo bien?"}
    fine -- "no" --> fix
    fine -- "sí" --> real["Pruébalo en un teléfono real y publica"]
```

## Qué comprueba

- **Diseño**: textos y botones fuera de la pantalla, textos que se salen de su recuadro o están cortados, superposiciones, caracteres que faltan en la fuente, traducciones que faltan. Funciona desde la primera vez, sin nada con que comparar.
- **Imágenes**: cada pantalla se compara con su referencia, con un marco rojo alrededor de lo que ha cambiado.
- **Mundo 3D**: objetos que han desaparecido, son nuevos o están en otro sitio, textos escritos dentro del mundo, una cámara que falta. [Lo que conviene saber](checks.md#3d).
- **Trabajo gráfico**: pantallas que piden más que antes a la tarjeta gráfica, o que se vuelven a dibujar para nada.
- **Fluidez**: esta versión contra una más antigua, por turnos en el mismo ordenador, para el procesador y para la tarjeta gráfica.
- **Teléfono simulado**: instalación real, toques reales, botón de inicio, rotación, textos y botones debajo de la cámara, cerrar y volver a abrir, y tus propias pruebas en pocas líneas de Python.

Tu proyecto solo se lee: la copia de prueba para el teléfono se hace en otro sitio. Tus partidas guardadas no se tocan.

![El panel en el editor, con una imagen que ha cambiado](../images/panel.png)

## Qué necesitas

- Godot 4.8 es la versión con la que se ha probado. El panel necesita al menos Godot 4.6.
- Python 3.11 o más reciente, con Pillow: `python -m pip install Pillow`
- Solo para el teléfono: Android Studio con un teléfono simulado (se ha probado con Android 14), y un ajuste de exportación de Android que funcione en tu proyecto.

Se ha probado en Windows 11. El código para macOS y Linux está, pero nadie lo ha probado todavía.

## Usarlo en tu juego

1. Copia la carpeta `addons/phonelab` en tu proyecto.
2. Activa **Godot Phone Lab** en Proyecto > Configuración del proyecto > Plugins. Abajo en el editor aparece el panel **Phone Lab**.
3. Pulsa **Check this computer**: dice qué falta. Después pulsa **Create the files**: crea `phonelab.toml` y `tests/phonelab`, con una primera lista de tus pantallas hecha leyendo el proyecto.
4. Revisa la lista en `tests/phonelab/scenes.gd`, y añade los casos difíciles, que nadie puede adivinar: una partida perdida con una puntuación altísima, el nombre más largo, un inventario lleno.

```gdscript
extends "res://addons/phonelab/scenes.gd"


func screens() -> Array:
	return ["menu", "shop", "game_over"]


func prepare(screen: String) -> void:
	match screen:
		"menu":
			pass  # la escena principal, tal como se abre
		"shop":
			await open_scene("res://shop.tscn")  # encontrada leyendo el proyecto
		"game_over":
			game.score = 9999  # un caso difícil, añadido a mano
			game.show_page("game_over")
```

5. Guarda, y pulsa **Test screens**. Mira las imágenes y, si están bien, conviértelas en la referencia con **All pictures** y **Graphics work**.
6. Añade `addons/phonelab/*` y `tests/*` a los archivos que se excluyen en tus ajustes de exportación: los jugadores no los necesitan.

Si tu juego tiene anuncios, lee [esto](configuration.md#ads) antes de pulsar **Test on phone**.

## Botones y comandos

Todo lo que hace el panel también se puede hacer desde un terminal, en la carpeta del juego, por ejemplo en una compilación automática. Todos los comandos empiezan por `python addons/phonelab/phonelab.py`.

| Botón | Comando | Qué hace |
|---|---|---|
| Create the files | `init` | crea los archivos para un juego nuevo, con una primera lista de sus pantallas |
| Check this computer | `doctor` | dice qué falta en este ordenador |
| Test screens | `screens` | diseño, imágenes y trabajo gráfico, en el PC |
| Test on phone | `phone` | las pruebas en el teléfono simulado; tarda unos minutos |
| Compare speed | `frames` | ¿es esta versión más lenta que una más antigua? |
| Accept | `accept pictures work defects` | lo que encontró la última prueba pasa a ser la referencia; una o más de las tres palabras |

- **Only**, o `--only menu,shop_*`, elige las pantallas, las animaciones o las pruebas del teléfono.
- **Against**, o `--against v1.2`, elige la versión más antigua: algo que git conozca, o una carpeta.
- `--strict` cuenta también como fallo una diferencia con la referencia.
- `--skip-build` vuelve a usar la última copia de prueba, y `--leave-on` no apaga el teléfono simulado. Los dos son para `phone`.

En el panel, un doble clic en el nombre de una imagen la abre a tamaño completo.

El resumen también se guarda en `.phonelab/<command>/summary.txt`:

```
THERE ARE PROBLEMS - Star Catch, screens, 25 checks in 0.2 minutes, 2026-12-26 20:05

NEW LAYOUT DEFECTS: 1
  text outside the screen: Prendi tutte le stelle che cadono  (screen menu; language it; 1080x2400)
```

El programa termina con 0 si todo va bien o si algo solo ha cambiado, con 1 si hay errores o defectos nuevos, con 2 si no ha podido funcionar.

## Probarlo con el ejemplo

Este repositorio es en sí mismo un pequeño juego de Godot, Star Catch, con sus pruebas y con el plugin ya activado. Descárgalo, ábrelo en Godot y pulsa **Test screens**, o usa un terminal:

```
git clone https://github.com/davidegrazioso/godot-phone-lab
cd godot-phone-lab
python addons/phonelab/phonelab.py doctor
python addons/phonelab/phonelab.py screens
```

Si el terminal no encuentra Godot, pon su ruta en la variable `GODOT`.

## Documentación

- [La lista de pantallas](scenes.md)
- [Qué se comprueba, y qué no](checks.md)
- [Pruebas en el teléfono simulado](phone-tests.md)
- [Ajustes](configuration.md)
- [Cuando algo no funciona](troubleshooting.md)

## ¿De verdad encuentra defectos?

`python selftest.py` rompe a propósito copias del ejemplo y de una pequeña escena 3D, de 23 maneras distintas, y comprueba que se avise de cada defecto y que los juegos sanos no den falsas alarmas. También pulsa los botones del panel, prueba la primera lista de pantallas en un juego con varias escenas, y comprueba que esta documentación diga lo mismo en todos sus idiomas. Ejecútalo después de cambiar Phone Lab.

## Licencia

[MIT](../../LICENSE). El emulador de Android es de Google y no está incluido.
