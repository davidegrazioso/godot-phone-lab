# The list of screens

**English** · [Italiano](it/scenes.md) · [Deutsch](de/scenes.md) · [Français](fr/scenes.md) · [Español](es/scenes.md) · [Português](pt/scenes.md) · [हिन्दी](hi/scenes.md) · [简体中文](zh/scenes.md) · [日本語](ja/scenes.md)

The file `tests/phonelab/scenes.gd` tells Phone Lab which screens and animations your game has, and how to get to each of them. The same file is used on the PC and on the simulated phone.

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

`game` is the running main scene. It is started again before every screen, so nothing is left from the one before. `tree` is the `SceneTree`: autoloads are at `tree.root.get_node("Name")`.

## The first list

**Create the files**, or `init`, writes the first list by reading the project, without running it. It contains:

- the main scene;
- the scenes that fill the screen, and those your game opens with `change_scene_to_file()`;
- the pages hidden inside them, such as a shop that appears when you press a button.

It is a guess: take away what is not a screen. A page opened in this way can show texts that are not filled in yet, because the game has not prepared it. The difficult cases cannot be guessed: add them by hand. The languages come from the translations of the project.

For a game in 3D it also names the places that are not in the list, because the game often has to prepare something before it opens them. How to get there is explained below.

Four functions help in `prepare()`:

| Function | What it does |
|---|---|
| `open_scene(path)` | opens another scene in place of the main one; write `await` before it. Games that use `change_scene_to_file()` need it |
| `open_page(page, in_its_way)` | shows a hidden page, and hides the pages in its way; they are paths of nodes, from the root of the scene |
| `wait_for_node(name)` | waits until the game adds a node with that name, such as a level, and returns it; write `await` before it |
| `play_then_stop(seconds)` | lets the game go on for some seconds, counted from when it opened or from the node of `wait_for_node()`, and then stops it there; write `await` before it |

### A game in 3D

If a level opens when the player presses a button, press it too, and wait for the level:

```gdscript
func prepare(screen: String) -> void:
	match screen:
		"town_at_night":
			game.get_node("%Night").button_pressed = true
			game.get_node("%Van").pressed.emit()  # as the player does
			await wait_for_node("Town")
			await play_then_stop(1.5)  # the van falls on the road, then everything stops
```

In a game where things move by themselves, end with `play_then_stop(seconds)`. The game goes on for that time and then stops, always at the same step of its physics. Without it, two pictures taken on the phone are never the same.

## What you can define

| Function | What it is for | If you leave it out |
|---|---|---|
| `screens()` | names of the screens (letters, digits, `_` and `-`) | no screens |
| `prepare(screen)` | puts the game on that screen; it can use `await` | nothing |
| `settle_frames(screen)` | frames to wait after `prepare()`; 60 are one second | 10 |
| `animations()` | names of the animations whose smoothness is measured | no animations |
| `play(animation)` | starts one | nothing |
| `animation_frames(animation)` | how long to measure it, in frames | 120 |
| `main_scene()` | the scene to start | the main scene of the project |
| `set_language(language)` | changes language | `TranslationServer.set_locale()` |
| `extra_texts()` | texts your game draws by itself, see below | none |
| `ignore(screen, kind, what)` | returns `true` for a defect that is there on purpose | `false` |
| `state()` | what the [phone tests](phone-tests.md) can read about the game | empty |

## Advice

- **Show the difficult cases**: the longest name, the highest number, the full inventory. An empty screen hides defects.
- **Nothing random.** Two runs must give the same picture. Use fixed seeds, and stop what moves with `game.set_process(false)` when it does not matter. Time always advances by a sixtieth of a second for each frame, so tweens and `AnimationPlayer` are already repeatable. `Time.get_ticks_msec()` and the date are not.
- **Containers need a frame.** If you place things by hand using the size of a container that was hidden until now, wait for it first with `await tree.process_frame`. The example game does this in its `game` screen.
- **Saved games** are always empty when a test starts on the PC. Set what you need in `prepare()`.

## Texts drawn by hand

The layout checks read the position of `Label`, `RichTextLabel` and buttons. A text drawn in `_draw()` with `draw_string()` is invisible to them, unless you list it:

```gdscript
func extra_texts() -> Array:
	return [{"text": "Combo x3", "rect": Rect2(40, 200, 180, 40)}]
```

The rectangle is in viewport coordinates.
