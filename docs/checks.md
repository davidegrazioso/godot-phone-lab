# What is checked

**English** · [Italiano](it/checks.md) · [Deutsch](de/checks.md) · [Français](fr/checks.md) · [Español](es/checks.md) · [Português](pt/checks.md) · [हिन्दी](hi/checks.md) · [简体中文](zh/checks.md) · [日本語](ja/checks.md)

## On the PC: `screens`

Every screen, in every format and language, is opened twice: without a window for the layout, and with a small window for the pictures. The game runs inside a viewport as large as the phone, with the stretch settings of your project, so the size of your monitor does not matter.

### Layout

It comes from the position of the nodes, not from the picture, so it needs no reference and works from the first run. The summary is in English:

| In the summary | Meaning |
|---|---|
| `text outside the screen`, `button outside the screen` | even partly; what is inside a `ScrollContainer`, or a node that clips its contents, does not count |
| `text leaves its box` | the text sticks out of the `Panel`, `PanelContainer`, `ColorRect` or `NinePatchRect` it is on |
| `text is cut` | a `Label`, `RichTextLabel` or button that shortens its text to make it fit |
| `texts overlap`, `buttons overlap`, `text and button overlap` | what an opaque box covers does not count |
| `characters missing from the font` | the font would show an empty box, or borrow the character from the system, which changes from phone to phone |
| `missing translation` | a key that other languages have and this one does not |

A defect that has to stay for now goes in the known ones with **Known defects**, or `accept defects`: from then on only new ones are reported. A defect that is there on purpose goes in `ignore()`, in the [list of screens](scenes.md).

### Pictures

Each picture is compared with the one in `tests/phonelab/reference/desktop`. If it changed, the results contain a file whose name starts with `CHANGED_`: before on the left, now on the right, with a red frame around the difference.

![A changed picture: before on the left, now on the right](images/changed.png)

A change is not a failure: it is fine if you wanted it. **All pictures**, or `accept pictures`, makes it the new reference. With `--strict` it counts as a failure, which is useful in an automatic build.

### Graphics work

This is the number of draw calls and shapes sent to the graphics card, and of nodes that draw themselves again at every frame, for a screen that is standing still. Unlike frames per second, these numbers do not depend on the PC. An increase of more than a quarter is reported. The third number is good at finding a label that is updated all the time without changing.

## On the PC: `frames`

Is this version slower than an older one? Both play the same animations in turns on the same PC, without a window. The number is the time the processor needs for each frame, and for every frame the quickest turn counts, so that other programs do not disturb. There are 3 turns, and up to 6 if something looks slower. Two things are reported:

- `SLOWER FRAMES`: the usual frame takes at least 20% longer, and at least 0.3 ms more.
- `A NEW STUTTER`: the worst frame takes at least 40% longer, and at least 2 ms more.

It does not measure the graphics card. The number for one version alone means nothing: only the comparison does.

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

## Games in 3D

Pictures, graphics work, smoothness and the simulated phone work as in 2D. The layout checks look only at texts and buttons: an object of the 3D world in the wrong place is noticed only because the picture changed. `frames` does not measure the graphics card, which in 3D often has the most to do: compare smoothness with `phone --against` too, and try a real phone. The pictures on the PC are made with the renderer your project uses on phones.

## What is not checked

Real speed, heat and battery of a phone, sound, real ads and purchases, services such as Play Games, notches and cameras in the screen, and whether the game looks good and is fun. A simulated phone uses the processor and graphics card of the PC, so keep trying your game on a real phone too.
