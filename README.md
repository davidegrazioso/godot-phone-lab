# Godot Phone Lab

*[Leggi in italiano](README.it.md)*

Automatic tests for what players see in a Godot game: every screen, in the most common formats of phone and in every language,
on the PC and on a simulated Android phone. One command, and a short summary to read.

- **Layout**: texts and buttons outside the screen, texts that leave their box or are cut, overlaps, characters missing from
  the font, missing translations. It works from the first run, with nothing to compare with.
- **Pictures**: every screen compared with its reference, with a red frame around what changed.
- **Graphics work**: screens that ask more of the graphics card than before, or that draw themselves again for nothing.
- **Smoothness**: this version against an older one, in turns on the same computer.
- **Simulated phone**: real installation, real touches, Home button, rotation, closing and opening again, and your own tests in
  a few lines of Python.

Your project is only read: the test copy for the phone is made somewhere else. Your saved games are not touched.

![A changed picture: before on the left, now on the right](docs/images/changed.png)

## What you need

- Godot 4 and Python 3.11 or newer, with Pillow: `python -m pip install Pillow`
- For the phone only: Android Studio with a simulated phone (Android 14 is the one it was tried with), and an Android export
  preset that works in your project

Tried on Windows 11 with Godot 4.8. The code for macOS and Linux is there, but nobody has tried it yet.

## Try it with the example

This repository is itself a small Godot game, Star Catch, with its tests.

```
git clone https://github.com/davidegrazioso/godot-phone-lab
cd godot-phone-lab
python addons/phonelab/phonelab.py doctor
python addons/phonelab/phonelab.py screens
python addons/phonelab/phonelab.py phone
```

If Godot is not found, set the `GODOT` variable to its path.

## Use it in your game

1. Copy the `addons/phonelab` folder into your project. There is no plugin to turn on.
2. From the folder of the game, run `python addons/phonelab/phonelab.py init`. It creates `phonelab.toml` and `tests/phonelab`.
3. List your screens in `tests/phonelab/scenes.gd`: a name, and how to get there.

   ```gdscript
   extends "res://addons/phonelab/scenes.gd"

   func screens() -> Array:
   	return ["menu", "game_over"]

   func prepare(screen: String) -> void:
   	match screen:
   		"menu":
   			game.show_page("menu")
   		"game_over":
   			game.score = 9999
   			game.show_page("game_over")
   ```

4. Run `screens`. Look at the pictures in `.phonelab/screens/pictures` and, if they are right, make them the reference with
   `accept pictures work`.
5. Add `addons/phonelab/*` and `tests/*` to the files to exclude in your export presets: players do not need them.

If your game has ads, read [this](docs/configuration.md#ads-servers-and-other-things-that-must-not-be-real) before `phone`.

## Commands

All start with `python addons/phonelab/phonelab.py`.

| Command | What it does |
|---|---|
| `init` | creates the files for a new game |
| `doctor` | says what is missing on this computer |
| `screens` | layout, pictures and graphics work, on the PC. `--only menu,shop_*`, `--strict` |
| `frames --against v1.2` | is it slower than that version? The version is something git knows, or a folder |
| `phone` | the tests on the simulated phone. `--only launch,play`, `--against v1.2`, `--skip-build`, `--leave-on`, `--strict` |
| `accept pictures work defects` | what the last run found becomes the reference. One or more of the three, `--only` to choose |

The summary is printed and saved in `.phonelab/<command>/summary.txt`:

```
THERE ARE PROBLEMS - Star Catch, screens, 25 checks in 0.2 minutes, 2026-12-26 20:05

NEW LAYOUT DEFECTS: 1
  text outside the screen: Prendi tutte le stelle che cadono  (screen menu; language it; 1080x2400)
```

The program ends with 0 if all is well or only something changed, 1 if there are errors or new defects, 2 if it could not run.
With `--strict`, a change from the reference also gives 1.

## Documentation

- [The list of screens](docs/scenes.md)
- [What is checked, and what is not](docs/checks.md)
- [Tests on the simulated phone](docs/phone-tests.md)
- [Settings](docs/configuration.md)
- [When something does not work](docs/troubleshooting.md)

## Does it really find defects?

`python selftest.py` breaks copies of the example on purpose, in ten different ways, and checks that each defect is reported and
that the healthy game gives no false alarms. Run it after changing Phone Lab.

## Licence

[MIT](LICENSE). The Android emulator belongs to Google and is not included.
