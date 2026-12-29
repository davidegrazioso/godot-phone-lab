# What to write on the Godot Asset Store

The page to fill in is behind **Upload Asset** on https://store.godotengine.org. The names below are those of its fields.

| Field | What to write |
|---|---|
| Asset Name | Godot Phone Lab |
| Asset URL | godot-phone-lab |
| Asset type | Addon |
| License | MIT |
| Link to source code | https://github.com/davidegrazioso/godot-phone-lab |
| Tags | testing, android, editor, tools: take the ones that already exist |
| Version | 1.2.0, minimum Godot version 4.8 (the only one it was tried with) |
| File | `build/godot-phone-lab-1.2.0.zip`, made by `python store/make_zip.py` |
| Thumbnail | `store/upload/0_thumbnail.webp`; the featured image can stay empty |
| Media | the other three in `store/upload`, made by `python store/make_images.py`: .webp, 1920x1080, under 600 KB |

## Asset Summary

Opens every screen of your game for you, in the most common phone formats and in every language, and tells you what broke. On the PC and on a simulated Android phone.

## Detailed description

Godot Phone Lab adds a panel to the editor that tests what players see in your game, in 2D or in 3D. With 10 screens, 9 languages and 4 phone formats there are 360 screens to look at after every change: it looks at them for you, and writes a short summary.

A first list of your screens is made by reading the project. You check it, add the difficult cases, such as a lost game with a very high score, and press a button.

It checks:

- Layout: texts and buttons outside the screen, texts that leave their box or are cut, overlaps, characters missing from the font, missing translations. Nothing to compare with is needed.
- Pictures: every screen is compared with its reference, with a red frame around what changed. You accept the changes you wanted with a button.
- 3D world: objects that are gone, new or in another place, texts written inside the world, a missing camera.
- Graphics work: screens that ask more of the graphics card than before.
- Smoothness: this version against an older one, on the same computer, for the processor and for the graphics card.
- Simulated Android phone: real installation, real touches, Home button, rotation, texts and buttons under the camera, closing and opening again, and your own tests in a few lines of Python.

Your project is only read: the test copy for the phone is made somewhere else. It does not say whether a game is fun, and it does not replace a real phone.

What it needs: Python 3.11 or newer with Pillow. For the phone tests only, Android Studio with a simulated phone and a working Android export preset. It was tried on Windows 11 with Godot 4.8. In 3D it was tried on a complete game too, Truck Town, one of the official examples. The code for macOS and Linux is there, but nobody has tried it yet.

The documentation is in 9 languages: English, Italian, German, French, Spanish, Portuguese, Hindi, Chinese and Japanese.

## AI usage disclosure

This field is mandatory when AI was used, and it was:

The code, the documentation and its translations were written with Claude, an AI assistant by Anthropic, on the author's request and under the author's direction. The thumbnail was drawn by a script and contains real pictures made by the tool. No generated images are included.

## Changelog of version 1.2.0

A game in landscape that can turn is tried with the phone turned both ways: the camera in the screen goes from the side of one thumb to the side of the other.

## Changelog of version 1.1.0

Texts and buttons under a camera in the screen: the simulated phone pretends to have one on the left, a notch in the middle, and one on the right, and says what they cover.

## Changelog of version 1.0.0

First version.
