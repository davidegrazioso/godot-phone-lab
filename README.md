# Godot Phone Lab

**English** · [Italiano](docs/it/README.md) · [Deutsch](docs/de/README.md) · [Français](docs/fr/README.md) · [Español](docs/es/README.md) · [Português](docs/pt/README.md) · [हिन्दी](docs/hi/README.md) · [简体中文](docs/zh/README.md) · [日本語](docs/ja/README.md)

Automatic tests for what players see in a Godot game, in 2D or in 3D. Phone Lab opens every screen of your game for you, in the most common phone formats and in every language, on the PC and on a simulated Android phone, and tells you what broke. You press a button in the editor, or run one command, and read a short summary.

## What it is for

With 10 screens, 9 languages and 4 phone formats there are 360 screens to look at after every change. Phone Lab looks at them for you. Some examples of what it finds:

- The title fits in English, but in Italian it is longer and goes outside the screen.
- A button ends up on top of another one, only on small phones.
- You changed the menu and, without noticing, the shop changed too: you see before and now, with a red frame.
- A text was never translated into German.
- The new version is slower than the one before.
- On the phone the game does not open, or stays black when you come back from the Home screen.

**What it does not do**: it does not say whether the game is fun, it does not discover a mistake in the rules, such as a score counted wrong, unless you write a test for it, and it does not replace a real phone for speed, battery, ads and purchases.

**What you do**: check the list of your screens once, then press a button and read the result. If you wanted a change, you accept it with another button.

## How it works, step by step

The first time, to make it work:

```mermaid
flowchart TD
    copy["Copy the addons/phonelab folder into your project"] --> plugin["Turn on the plugin in Project Settings > Plugins"]
    plugin --> check["Press <b>Check this computer</b>"]
    check --> missing{"Is anything missing?"}
    missing -- "yes" --> install["Install what it says, such as Python or Pillow"]
    install --> check
    missing -- "no" --> create["Press <b>Create the files</b>: it finds your screens"]
    create --> list["Check the list and add the difficult cases"]
    list --> test["Press <b>Test screens</b>"]
    test --> right{"Are the pictures right?"}
    right -- "no" --> fix["Fix the game or the list"]
    fix --> test
    right -- "yes" --> accept["Press <b>All pictures</b> and <b>Graphics work</b>: they become the reference"]
```

Then, after every change to the game:

```mermaid
flowchart TD
    change["You change the game and save"] --> test["Press <b>Test screens</b>"]
    test --> opens["It opens every screen, in every phone format and language"]
    opens --> compares["It checks texts, buttons and 3D objects, and compares with the reference"]
    compares --> says{"What does the summary say?"}
    says -- "<b>THERE ARE PROBLEMS</b>" --> fix["Fix the game"]
    says -- "<b>SOMETHING CHANGED</b>" --> wanted{"Did you want the change?"}
    says -- "<b>ALL OK</b>" --> publish{"Are you about to publish?"}
    wanted -- "no" --> fix
    wanted -- "yes" --> accept["Accept it: it becomes the new reference"]
    accept --> publish
    fix --> test
    publish -- "no" --> change
    publish -- "yes" --> phone["Press <b>Test on phone</b> and <b>Compare speed</b>"]
    phone --> fine{"Is everything fine?"}
    fine -- "no" --> fix
    fine -- "yes" --> real["Try it on a real phone, then publish"]
```

## What it checks

- **Layout**: texts and buttons outside the screen, texts that leave their box or are cut, overlaps, characters missing from the font, missing translations. It works from the first run, with nothing to compare with.
- **Pictures**: every screen is compared with its reference, with a red frame around what changed.
- **3D world**: objects that are gone, new or in another place, texts written inside the world, a missing camera. [What to know](docs/checks.md#3d).
- **Graphics work**: screens that ask more of the graphics card than before, or that draw themselves again for nothing.
- **Smoothness**: this version against an older one, in turns on the same computer, for the processor and for the graphics card.
- **Simulated phone**: real installation, real touches, Home button, rotation, texts and buttons under the camera, closing and opening again, and your own tests in a few lines of Python.

Your project is only read: the test copy for the phone is made somewhere else. Your saved games are not touched.

![The panel in the editor, with a changed picture](docs/images/panel.png)

## What you need

- Godot 4.8 is the version it was tried with. The panel needs at least Godot 4.6.
- Python 3.11 or newer, with Pillow: `python -m pip install Pillow`
- Only for the phone: Android Studio with a simulated phone (it was tried with Android 14), and an Android export preset that works in your project.

It was tried on Windows 11. The code for macOS and Linux is there, but nobody has tried it yet.

## Use it in your game

1. Copy the `addons/phonelab` folder into your project.
2. Turn on **Godot Phone Lab** in Project > Project Settings > Plugins. The **Phone Lab** panel appears at the bottom of the editor.
3. Press **Check this computer**: it says what is missing. Then press **Create the files**: it creates `phonelab.toml` and `tests/phonelab`, with a first list of your screens made by reading the project.
4. Check the list in `tests/phonelab/scenes.gd`, and add the difficult cases, which nobody can guess: a lost game with a very high score, the longest name, a full inventory.

```gdscript
extends "res://addons/phonelab/scenes.gd"


func screens() -> Array:
	return ["menu", "shop", "game_over"]


func prepare(screen: String) -> void:
	match screen:
		"menu":
			pass  # the main scene, as it opens
		"shop":
			await open_scene("res://shop.tscn")  # found by reading the project
		"game_over":
			game.score = 9999  # a difficult case, added by hand
			game.show_page("game_over")
```

5. Save, and press **Test screens**. Look at the pictures and, if they are right, make them the reference with **All pictures** and **Graphics work**.
6. Add `addons/phonelab/*` and `tests/*` to the files to exclude in your export presets: players do not need them.

If your game has ads, read [this](docs/configuration.md#ads) before you press **Test on phone**.

## Buttons and commands

Everything the panel does can also be done from a terminal, in the folder of the game, for example in an automatic build. All the commands start with `python addons/phonelab/phonelab.py`.

| Button | Command | What it does |
|---|---|---|
| Create the files | `init` | creates the files for a new game, with a first list of its screens |
| Check this computer | `doctor` | says what is missing on this computer |
| Test screens | `screens` | layout, pictures and graphics work, on the PC |
| Test on phone | `phone` | the tests on the simulated phone; it takes some minutes |
| Compare speed | `frames` | is this version slower than an older one? |
| Accept | `accept pictures work defects` | what the last run found becomes the reference; one or more of the three words |

- **Only**, or `--only menu,shop_*`, chooses the screens, animations or phone tests.
- **Against**, or `--against v1.2`, chooses the older version: something git knows, or a folder.
- `--strict` treats a change from the reference as a failure.
- `--skip-build` uses the last test copy again, and `--leave-on` does not turn off the simulated phone. Both are for `phone`.

In the panel, a double click on the name of a picture opens it at full size.

The summary is also saved in `.phonelab/<command>/summary.txt`:

```
THERE ARE PROBLEMS - Star Catch, screens, 25 checks in 0.2 minutes, 2026-12-26 20:05

NEW LAYOUT DEFECTS: 1
  text outside the screen: Prendi tutte le stelle che cadono  (screen menu; language it; 1080x2400)
```

The program ends with 0 if all is well or something only changed, 1 if there are errors or new defects, 2 if it could not run.

## Try it with the example

This repository is itself a small Godot game, Star Catch, with its tests and with the plugin turned on. Download it, open it in Godot and press **Test screens**, or use a terminal:

```
git clone https://github.com/davidegrazioso/godot-phone-lab
cd godot-phone-lab
python addons/phonelab/phonelab.py doctor
python addons/phonelab/phonelab.py screens
```

If the terminal does not find Godot, set the `GODOT` variable to its path.

## Documentation

- [The list of screens](docs/scenes.md)
- [What is checked, and what is not](docs/checks.md)
- [Tests on the simulated phone](docs/phone-tests.md)
- [Settings](docs/configuration.md)
- [When something does not work](docs/troubleshooting.md)

## Does it really find defects?

`python selftest.py` breaks copies of the example and of a small 3D scene on purpose, in 23 different ways, and checks that each defect is reported and that the healthy games give no false alarms. It also presses the buttons of the panel, tries the first list of screens on a game with several scenes, and checks that this documentation says the same things in all its languages. Run it after changing Phone Lab.

## Licence

[MIT](LICENSE). The Android emulator belongs to Google and is not included.
