# When something does not work

**English** · [Italiano](it/troubleshooting.md) · [Deutsch](de/troubleshooting.md) · [Français](fr/troubleshooting.md) · [Español](es/troubleshooting.md) · [Português](pt/troubleshooting.md) · [हिन्दी](hi/troubleshooting.md) · [简体中文](zh/troubleshooting.md) · [日本語](ja/troubleshooting.md)

**Check this computer**, or `python addons/phonelab/phonelab.py doctor`, says what is missing. The logs are in `.phonelab`.

**The panel says that Phone Lab did not start.** Python or Pillow is missing, or Godot does not find Python. Write the full path of the Python program in Editor > Editor Settings > Phone Lab > Python.

**The panel tests the game as it was before the last change.** The tests read the files on the disk: save the scenes and scripts first.

**Godot not found.** This happens only from a terminal: the panel uses the Godot it is in. Set the `GODOT` variable, or write `godot = "C:/path/to/Godot.exe"` in `phonelab.local.toml`. On Windows the `_console.exe` next to it is used automatically, because the other one does not write its messages.

**The test copy was not built.** Read `.phonelab/phone/build.txt`. Usually the export templates are missing (Editor > Manage Export Templates), or the Java or Android SDK path is not in Editor > Editor Settings > Export > Android. First make sure that you can export the game from Godot.

**The simulated phone does not start.** Read `.phonelab/phone/emulator.txt`. Virtualisation must be on in the BIOS (often "SVM Mode" or "Intel VT-x"). If the same simulated phone is open in Android Studio, close it. It also needs a few GB free on the disk.

**The pictures on the phone are black.** The emulator cannot read back the shaders the game saved the first time. Phone Lab deletes them before opening the game. If it still happens, try `gpu = "swiftshader_indirect"`.

**The phone tests give errors that are not there.** The simulated phone needs a free computer. With other heavy programs running it drops to a few frames per second and loses touches. Do not run `screens` and `phone` at the same time.

**The pictures change on another computer.** Edges are drawn slightly differently by different graphics cards. Make the reference pictures on the computer that runs the tests, or raise `color_tolerance` and `changed_part`. References for the phone also depend on the version of Android.

**A picture changes at every run.** Something in that screen is random, or uses the clock. See the advice in [The list of screens](scenes.md).

**What an autoload draws is not in the pictures.** On the PC, the game runs in a viewport of its own, and autoloads stay outside it. The tests on the phone do see them.

**`missing translation` finds nothing.** It works with `.po` files and `Translation` resources that keep their list of keys. Translations imported from `.csv` are compressed by default and do not: turn compression off in the Import tab.
