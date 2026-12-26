# La lista de pantallas

[English](../scenes.md) · [Italiano](../it/scenes.md) · [Deutsch](../de/scenes.md) · [Français](../fr/scenes.md) · **Español** · [Português](../pt/scenes.md) · [हिन्दी](../hi/scenes.md) · [简体中文](../zh/scenes.md) · [日本語](../ja/scenes.md)

El archivo `tests/phonelab/scenes.gd` le dice a Phone Lab qué pantallas y animaciones tiene tu juego, y cómo llegar a cada una. El mismo archivo se usa en el PC y en el teléfono simulado.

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

`game` es la escena principal en marcha. Se inicia de nuevo antes de cada pantalla, así que no queda nada de la anterior. `tree` es el `SceneTree`: los autoloads están en `tree.root.get_node("Name")`.

## La primera lista

**Create the files**, o `init`, escribe la primera lista leyendo el proyecto, sin ejecutarlo. Contiene:

- la escena principal;
- las escenas que llenan la pantalla, y las que tu juego abre con `change_scene_to_file()`;
- las páginas ocultas dentro de ellas, como una tienda que aparece al pulsar un botón.

Es una suposición: quita lo que no sea una pantalla. Una página abierta así puede mostrar textos aún sin rellenar, porque el juego no la ha preparado. Los casos difíciles no se pueden adivinar: añádelos a mano. Los idiomas salen de las traducciones del proyecto.

En un juego en 3D nombra también los lugares que no están en la lista, porque a menudo el juego tiene que preparar algo antes de abrirlos. Más abajo se explica cómo llegar.

Cuatro funciones ayudan en `prepare()`:

| Función | Qué hace |
|---|---|
| `open_scene(path)` | abre otra escena en lugar de la principal; escribe `await` delante. La necesitan los juegos que usan `change_scene_to_file()` |
| `open_page(page, in_its_way)` | muestra una página oculta, y oculta las páginas que la tapan; son rutas de nodos, desde la raíz de la escena |
| `wait_for_node(name)` | espera a que el juego añada un nodo con ese nombre, por ejemplo un nivel, y lo devuelve; escribe `await` delante |
| `play_then_stop(seconds)` | deja que el juego siga unos segundos, contados desde que se abrió o desde el nodo de `wait_for_node()`, y luego lo detiene ahí; escribe `await` delante |

### Un juego en 3D

Si un nivel se abre cuando el jugador pulsa un botón, púlsalo tú también, y espera el nivel:

```gdscript
func prepare(screen: String) -> void:
	match screen:
		"town_at_night":
			game.get_node("%Night").button_pressed = true
			game.get_node("%Van").pressed.emit()  # como hace el jugador
			await wait_for_node("Town")
			await play_then_stop(1.5)  # la furgoneta cae en la carretera, y luego todo se detiene
```

En un juego donde las cosas se mueven solas, termina con `play_then_stop(seconds)`. El juego sigue durante ese tiempo y luego se detiene, siempre en el mismo paso de su física. Sin eso, dos imágenes hechas en el teléfono nunca son iguales.

## Qué puedes definir

| Función | Para qué sirve | Si no la escribes |
|---|---|---|
| `screens()` | nombres de las pantallas (letras, cifras, `_` y `-`) | ninguna pantalla |
| `prepare(screen)` | lleva el juego a esa pantalla; puede usar `await` | nada |
| `settle_frames(screen)` | fotogramas que esperar después de `prepare()`; 60 son un segundo | 10 |
| `animations()` | nombres de las animaciones cuya fluidez se mide | ninguna animación |
| `play(animation)` | inicia una | nada |
| `animation_frames(animation)` | cuánto tiempo medirla, en fotogramas | 120 |
| `main_scene()` | la escena que se inicia | la escena principal del proyecto |
| `set_language(language)` | cambia de idioma | `TranslationServer.set_locale()` |
| `extra_texts()` | textos que tu juego dibuja por su cuenta, ver más abajo | ninguno |
| `ignore(screen, kind, what)` | devuelve `true` para un defecto que está a propósito | `false` |
| `state()` | lo que las [pruebas del teléfono](phone-tests.md) pueden leer del juego | vacío |

## Consejos

- **Muestra los casos difíciles**: el nombre más largo, el número más alto, el inventario lleno. Una pantalla vacía esconde los defectos.
- **Nada aleatorio.** Dos pruebas deben dar la misma imagen. Usa semillas fijas, y detén lo que se mueve con `game.set_process(false)` cuando no importa. El tiempo avanza siempre un sesentavo de segundo por fotograma, así que los tweens y `AnimationPlayer` ya son repetibles. `Time.get_ticks_msec()` y la fecha no lo son.
- **Los contenedores necesitan un fotograma.** Si colocas cosas a mano usando el tamaño de un contenedor que hasta ahora estaba oculto, espéralo antes con `await tree.process_frame`. El juego de ejemplo lo hace en su pantalla `game`.
- **Las partidas guardadas** están siempre vacías cuando una prueba empieza en el PC. Pon lo que necesites en `prepare()`.

## Textos dibujados a mano

Las comprobaciones del diseño leen la posición de `Label`, `RichTextLabel` y botones. Un texto dibujado en `_draw()` con `draw_string()` es invisible para ellas, a menos que lo indiques:

```gdscript
func extra_texts() -> Array:
	return [{"text": "Combo x3", "rect": Rect2(40, 200, 180, 40)}]
```

El rectángulo está en coordenadas del viewport.
