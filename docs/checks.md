# What is checked

**English** · [Italiano](it/checks.md) · [Deutsch](de/checks.md) · [Français](fr/checks.md) · [Español](es/checks.md) · [Português](pt/checks.md) · [हिन्दी](hi/checks.md) · [简体中文](zh/checks.md) · [日本語](ja/checks.md)

## On the PC: `screens`

Every screen, in every format and language, is opened twice: without a window for the layout, and with a small window for the pictures. The game runs inside a viewport as large as the phone, with the stretch settings of your project, so the size of your monitor does not matter.

### Layout

It comes from the position of the nodes, not from the picture, so it needs no reference and works from the first run. The summary is in English:

| In the summary | Meaning |
|---|---|
| `text outside the screen`, `button outside the screen` | even partly; what is inside a `ScrollContainer`, or a node that clips its contents, does not count. The buttons for fingers, `TouchScreenButton`, are included |
| `text leaves its box` | the text sticks out of the `Panel`, `PanelContainer`, `ColorRect` or `NinePatchRect` it is on |
| `text is cut` | a `Label`, `RichTextLabel` or button that shortens its text to make it fit |
| `texts overlap`, `buttons overlap`, `text and button overlap` | what an opaque box covers does not count |
| `characters missing from the font` | the font would show an empty box, or borrow the character from the system, which changes from phone to phone |
| `missing translation` | a key that other languages have and this one does not |
| `text partly hidden by an object` | only for texts written inside a 3D world, with `Label3D` |
| `3D world without a camera` | there are 3D objects, but no camera that shows them |
| `text under the camera`, `button under the camera` | only on the simulated phone: a camera in the screen covers part of a text, or more than a tenth of a button |

A defect that has to stay for now goes in the known ones with **Known defects**, or `accept defects`: from then on only new ones are reported. A defect that is there on purpose goes in `ignore()`, in the [list of screens](scenes.md).

### Pictures

Each picture is compared with the one in `tests/phonelab/reference/desktop`. If it changed, the results contain a file whose name starts with `CHANGED_`: before on the left, now on the right, with a red frame around the difference.

![A changed picture: before on the left, now on the right](images/changed.png)

A change is not a failure: it is fine if you wanted it. **All pictures**, or `accept pictures`, makes it the new reference. With `--strict` it counts as a failure, which is useful in an automatic build.

### Objects of the 3D world

The place of every 3D object on the screen is compared with the one it had, in the first format and language. The summary says `3D object gone`, `new 3D object`, or `3D object moved` when it moved by more than 1% of the screen, with the name of the object. If nearly everything moved, it says so in one line: the camera is probably in another place.

These are changes too, and not failures: **All pictures** accepts them together with the pictures. Particles are left out, because they are never twice in the same place.

### Graphics work

This is the number of draw calls and shapes sent to the graphics card, shadows included, and of nodes that draw themselves again at every frame, for a screen that is standing still. Unlike frames per second, these numbers do not depend on the PC. An increase of more than a quarter is reported. The third number is good at finding a label that is updated all the time without changing.

## On the PC: `frames`

Is this version slower than an older one? Both play the same animations in turns on the same PC. Phone Lab measures the time that each frame takes to the processor, without a window, and then to the graphics card, with a small window. For every frame the quickest turn counts, so that other programs do not disturb. There are 3 turns, and up to 6 if something looks slower. Two things are reported:

- `SLOWER FRAMES`: the usual frame takes at least 20% longer, and at least 0.3 ms more of processor or 0.1 ms more of graphics card.
- `A NEW STUTTER`: the worst frame takes at least 40% longer, and at least 2 ms more of processor or 1 ms more of graphics card.

The graphics card of a PC is much faster than the one of a phone, so a small difference here can be a large one there. The number for one version alone means nothing: only the comparison does.

The older version is a git tag, branch or commit, or a folder (its path starts from the folder of the game). It gets today's `addons/phonelab` and today's list of screens, so an animation that uses something the older version did not have cannot be compared.

## On the simulated phone: `phone`

| Test | What it does |
|---|---|
| `launch` | with no saved data, the game opens and shows something |
| `screens` | every screen in every format: the same layout checks, made by the game on the phone, and pictures compared with `reference/phone` |
| `resume` | Home button and back: the game is in front, answers, and is not black |
| `idle` | how many times a second the first screen is drawn while nobody touches it, with a limit if you set `max_idle_fps` |
| your own | see [Tests on the simulated phone](phone-tests.md) |
| `smoothness` | only with `--against`: the intervals between frames, as Android counts them, compared with the older version |

After each test the log of the phone is searched for script errors, crashes and freezes.

<a id="cameras"></a>

### Cameras in the screen

Many phones have a camera inside the screen, or a notch. At the end of `screens`, in the first format, Android pretends to have one at the top left, then a notch in the middle, then a camera at the top right, and every screen is opened again with each of them. The pictures have a name that starts with `camera_`, and are not compared with a reference. The black shape in them is the area that Android tells games to keep free, a little larger than the camera itself.

Left and right are those of a phone held upright. In landscape the same camera ends up near one thumb, and near the other when the phone is turned the other way. So a game in landscape that can turn, with `Sensor Landscape` as its orientation in the project settings, is tried both ways. The summary then says `turned the other way`, and the name of the picture contains `turned`.

To make room for it, a game asks where the camera is with `DisplayServer.get_display_cutouts()`, or which part of the screen is free with `DisplayServer.get_display_safe_area()`. What is inside a `ScrollContainer` does not count. With `cameras`, in the [settings](configuration.md), you choose which ones to try.

<a id="3d"></a>

## Games in 3D

What is checked in 2D is checked in 3D too: texts and buttons, pictures, graphics work, smoothness, and the simulated phone with real touches, on 3D objects as well. In addition, Phone Lab looks inside the world, at its objects, its texts and its camera. The pictures on the PC are made with the renderer your project uses on phones.

It was tried on a small scene and on a complete game, Truck Town, one of the official examples of Godot. In copies of that game broken in 16 different ways it noticed all 16, and in the healthy game it gave no false alarms. What to know:

- It does not know where an object should be: it tells you what changed from the reference. Look at the first pictures with care.
- A `GridMap` is not checked as an object, and a `MultiMeshInstance3D` counts as one object: what changes inside them is noticed only in the picture.
- Only a `MeshInstance3D` that is not transparent and has no skeleton can hide a text.
- In a game where the camera moves, a text of the world cut by the edge of the screen can be normal. Accept it once with **Known defects**, or put it in `ignore()`.
- A phone has much more trouble with 3D than a PC: compare with `phone --against` too, and try a real phone.

## What is not checked

Real speed, heat and battery of a phone, sound, real ads and purchases, services such as Play Games, cameras and notches of other shapes and sizes, and whether the game looks good and is fun. A simulated phone uses the processor and graphics card of the PC, so keep trying your game on a real phone too.
