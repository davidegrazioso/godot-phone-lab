# Pruebas en el teléfono simulado

[English](../phone-tests.md) · [Italiano](../it/phone-tests.md) · [Deutsch](../de/phone-tests.md) · [Français](../fr/phone-tests.md) · **Español** · [Português](../pt/phone-tests.md) · [हिन्दी](../hi/phone-tests.md) · [简体中文](../zh/phone-tests.md) · [日本語](../ja/phone-tests.md)

Escribe tus pruebas en `tests/phonelab/phone_tests.py`. Cada función cuyo nombre empieza por `test_` es una prueba y recibe el `phone`.

```python
def test_play(phone):
    phone.show('menu')                     # directamente a una pantalla de scenes.gd
    phone.tap('PlayButton')                # un toque real, en el centro del botón
    phone.wait_for('the round starts', lambda game: game['page'] == 'game')
    phone.picture('round')                 # se guarda en los resultados
    phone.check('the score starts at zero', phone.game()['score'] == 0)
```

`game` es lo que devuelve `state()` en la [lista de pantallas](scenes.md):

```gdscript
func state() -> Dictionary:
	return {"page": game.current_page(), "score": game.score}
```

Para ejecutar solo algunas pruebas escribe `play,language` en **Only**, o usa `phone --only play,language`. `--skip-build` vuelve a usar la última copia de prueba, lo que ahorra tiempo mientras escribes una prueba. Si has cambiado el juego, o `scenes.gd`, constrúyela de nuevo.

## Qué sabe hacer el teléfono

| Función | Qué hace |
|---|---|
| `show(screen, language=None)` | va directamente a una pantalla de `scenes.gd` |
| `tap(name)` | toca un botón, un texto o un objeto del mundo 3D, por nombre del nodo, ruta o texto escrito; `*` vale por cualquier cosa, como en `'Star*'` |
| `hold(name, seconds=1)` | mantiene un dedo sobre un botón, un texto o un objeto 3D: para andar, girar, cargar un golpe |
| `tap_at(x, y)`, `swipe(x1, y1, x2, y2, seconds)` | toca un punto, o arrastra un dedo; en píxeles de la pantalla |
| `find(name)` | el botón, texto u objeto 3D visible: `x`, `y` (su centro), `width`, `height`, `text`, `disabled`; o `None` |
| `game()` | lo que devuelve `state()` |
| `screen()` | todo: tamaño, botones y textos visibles, y `game` |
| `wait_for(what, ready, seconds=20)` | espera a que `ready(game)` sea verdadero y devuelve el estado; si no ocurre, la prueba termina |
| `check(what, ok, extra='')` | anota un error si `ok` es falso, y sigue |
| `need(what, ok, extra='')` | lo mismo, pero la prueba termina |
| `picture(name)` | toma una imagen, comprueba que no esté en negro y la devuelve como imagen de Pillow |
| `home()`, `back_to_game()`, `back_button()` | el botón de inicio, la vuelta al juego y el botón Atrás |
| `rotate(turns)` | 0 es de pie, 1 es un cuarto de vuelta |
| `close()`, `open()`, `reopen()` | cierra y abre el juego del todo: una buena forma de probar las partidas guardadas |
| `clear_data()` | borra lo que guardó el juego, y lo cierra; después llama a `open()` |
| `frame_times(seconds)` | intervalos entre fotogramas, y fotogramas por segundo |

## Cosas que conviene saber

- Un toque tarda más o menos una décima de segundo en llegar. Si algo se mueve, apunta a donde estará: mira `test_play` en el ejemplo.
- El teléfono simulado es lento e irregular. Espera un estado con `wait_for` en lugar de usar `time.sleep`.
- Las pruebas se ejecutan en el orden en que están escritas, y el juego no se reinicia entre una y otra. Empieza cada prueba con `show()`, o con `clear_data()` y `open()`.
- Mientras está encendido, el teléfono simulado escribe 1 o 2 GB de archivos temporales. Phone Lab los borra cuando apaga el teléfono y después de **Stop**; si una ejecución se interrumpió de otra forma, antes de la siguiente. No toca los archivos de otros emuladores.

## Cómo saben los toques adónde ir

La copia de prueba de tu juego tiene un autoload más, `addons/phonelab/agent.gd`. Cuando se lo piden, escribe la posición de botones, textos y objetos 3D en un archivo privado del juego, y Phone Lab lo lee con `adb`. Los toques no se simulan dentro del juego: vienen de Android, así que siguen el mismo camino que un dedo.

El ayudante se añade a una copia del proyecto, en `.phonelab/copies`. Tu proyecto no cambia, y el ayudante se quita solo si alguna vez acaba en una versión para publicar.
