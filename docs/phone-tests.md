# Tests on the simulated phone

**English** · [Italiano](it/phone-tests.md) · [Deutsch](de/phone-tests.md) · [Français](fr/phone-tests.md) · [Español](es/phone-tests.md) · [Português](pt/phone-tests.md) · [हिन्दी](hi/phone-tests.md) · [简体中文](zh/phone-tests.md) · [日本語](ja/phone-tests.md)

Write your tests in `tests/phonelab/phone_tests.py`. Every function whose name starts with `test_` is a test and receives the `phone`.

```python
def test_play(phone):
    phone.show('menu')                     # straight to a screen of scenes.gd
    phone.tap('PlayButton')                # a real touch, in the middle of the button
    phone.wait_for('the round starts', lambda game: game['page'] == 'game')
    phone.picture('round')                 # kept in the results
    phone.check('the score starts at zero', phone.game()['score'] == 0)
```

`game` is what `state()` returns in the [list of screens](scenes.md):

```gdscript
func state() -> Dictionary:
	return {"page": game.current_page(), "score": game.score}
```

Run only some tests by writing `play,language` in **Only**, or with `phone --only play,language`. `--skip-build` uses the last test copy again, which saves time while you write a test. If you changed the game, or `scenes.gd`, build it again.

## What the phone can do

| Function | What it does |
|---|---|
| `show(screen, language=None)` | goes straight to a screen of `scenes.gd` |
| `tap(name)` | touches a button, a text or an object of the 3D world, by node name, path or written text; `*` stands for anything, as in `'Star*'` |
| `hold(name, seconds=1)` | keeps a finger on a button, a text or a 3D object: to walk, to steer, to charge |
| `tap_at(x, y)`, `swipe(x1, y1, x2, y2, seconds)` | touches a point, or drags a finger; in pixels of the screen |
| `find(name)` | the visible button, text or 3D object: `x`, `y` (its middle), `width`, `height`, `text`, `disabled`; or `None` |
| `game()` | what `state()` returns |
| `screen()` | everything: size, visible buttons and texts, and `game` |
| `wait_for(what, ready, seconds=20)` | waits until `ready(game)` is true and returns the state; if it does not happen, the test ends |
| `check(what, ok, extra='')` | notes an error if `ok` is false, and goes on |
| `need(what, ok, extra='')` | the same, but the test ends |
| `picture(name)` | takes a picture, checks that it is not black and returns it as a Pillow image |
| `home()`, `back_to_game()`, `back_button()` | the Home button, the return to the game, and the Back button |
| `rotate(turns)` | 0 is upright, 1 is a quarter of a turn |
| `close()`, `open()`, `reopen()` | closes and opens the game completely: a good way to test saved games |
| `clear_data()` | deletes what the game saved, and closes it; call `open()` afterwards |
| `frame_times(seconds)` | intervals between frames, and frames per second |

## Things to know

- A touch takes about a tenth of a second to arrive. For something that moves, aim where it will be: see `test_play` in the example.
- The simulated phone is slow and irregular. Wait for a state with `wait_for` instead of using `time.sleep`.
- Tests run in the order they are written, and the game is not started again between one and the next. Start each test with `show()`, or with `clear_data()` and `open()`.
- While it is on, the simulated phone writes 1 or 2 GB of temporary files. Phone Lab deletes them when it turns the phone off and after **Stop**; if a run was interrupted in another way, before the next one. It does not touch the files of other emulators.

## How touches know where to go

The test copy of your game has one more autoload, `addons/phonelab/agent.gd`. When asked, it writes the position of buttons, texts and 3D objects in a private file of the game, and Phone Lab reads it through `adb`. The touches are not simulated inside the game: they come from Android, so they go through the same path as a finger.

The helper is added to a copy of the project, in `.phonelab/copies`. Your project is not changed, and the helper removes itself if it ever ends up in a release build.
