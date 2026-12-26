# The list of screens

`tests/phonelab/scenes.gd` tells Phone Lab which screens and animations your game has, and how to get to each of them.
The same file is used on the PC and on the simulated phone.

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

`game` is the running main scene. It is started again before every screen, so nothing is left from the one before.
`tree` is the `SceneTree`: autoloads are at `tree.root.get_node("Name")`.

## What you can define

| Function | What it is for | If you leave it out |
|---|---|---|
| `screens()` | names of the screens (letters, digits, `_` and `-`) | no screens |
| `prepare(screen)` | puts the game on that screen; it can use `await` | nothing |
| `settle_frames(screen)` | frames to wait after `prepare()`, 60 are one second | 10 |
| `animations()` | names of the animations whose smoothness is measured | no animations |
| `play(animation)` | starts one | nothing |
| `animation_frames(animation)` | how long to measure it, in frames | 120 |
| `main_scene()` | the scene to start | the main scene of the project |
| `set_language(language)` | changes language | `TranslationServer.set_locale()` |
| `extra_texts()` | texts your game draws by itself, see below | none |
| `ignore(screen, kind, what)` | return `true` for a defect that is there on purpose | `false` |
| `state()` | what the [phone tests](phone-tests.md) can read about the game | empty |

## Advice

- **Show the difficult cases**: the longest name, the highest number, the full inventory. An empty screen hides defects.
- **Nothing random.** Two runs must give the same picture. Use fixed seeds, and stop what moves with
  `game.set_process(false)` when it does not matter. Time always advances by a sixtieth of a second for each frame, so
  tweens and `AnimationPlayer` are already repeatable. `Time.get_ticks_msec()` and the date are not.
- **Containers need a frame.** If you place things by hand using the size of a container that was hidden until now, wait
  for it first: `await tree.process_frame`. The example game does this in its `game` screen.
- **Saved games** are always empty when a test starts on the PC. Set what you need in `prepare()`.

## Texts drawn by hand

The layout checks read the position of `Label`, `RichTextLabel` and buttons. A text drawn in `_draw()` with `draw_string()`
is invisible to them, unless you list it:

```gdscript
func extra_texts() -> Array:
	return [{"text": "Combo x3", "rect": Rect2(40, 200, 180, 40)}]
```

The rectangle is in viewport coordinates.
