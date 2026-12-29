# Settings

**English** · [Italiano](it/configuration.md) · [Deutsch](de/configuration.md) · [Français](fr/configuration.md) · [Español](es/configuration.md) · [Português](pt/configuration.md) · [हिन्दी](hi/configuration.md) · [简体中文](zh/configuration.md) · [日本語](ja/configuration.md)

The file `phonelab.toml` is in the folder of the game and goes in git. `phonelab.local.toml`, next to it, is for what depends on your computer: it has the same settings, wins over the first, and should stay out of git. Everything is optional.

```toml
languages = ["en"]                          # the first is the one used on the phone
scenes = "tests/phonelab/scenes.gd"         # the list of screens
reference = "tests/phonelab/reference"      # what to compare with: put it in git
results = ".phonelab"                       # what the tests write: keep it out of git
orientation = "auto"                        # or "portrait", "landscape"; auto reads the project
godot = ""                                  # the Godot program; also the GODOT variable, or --godot

# The phone formats. Without any [[format]] there are 4: 1080x2400, 1080x2340, 1080x2220 and 720x1600.
[[format]]
name = "1080x2400"
width = 1080
height = 2400
density = 420

[desktop]
jobs = 0                    # how many copies of the game at a time; 0 decides by itself
timeout = 240               # seconds
picture_scale = 0.5         # the pictures are kept at half size
color_tolerance = 14        # differences in colour up to this (0-255) do not count
changed_part = 0.0001       # how much of the picture has to change
moved_object = 0.01         # 3D objects: how far one has to move, as a part of the screen
work_growth = 1.25          # graphics work: 1.25 reports an increase of a quarter

[frames]
against = ""                # the older version, when --against is not given
median_growth = 1.2         # the usual frame: 1.2 reports 20% more
worst_growth = 1.4          # the worst frame: 1.4 reports 40% more

[phone]
tests = "tests/phonelab/phone_tests.py"
builtin = ["launch", "screens", "resume", "idle", "smoothness"]
cameras = ["left", "middle", "right"]       # cameras in the screen to try; [] tries none
preset = "Android"          # the name of the preset in Project > Export
avd = ""                    # the simulated phone; empty takes the first
sdk = ""                    # the Android SDK; also the ANDROID_HOME variable
port = 5580                 # an even number: the simulated phone of the tests is emulator-5580
temporary = ""              # where it writes 1 or 2 GB while it is on; empty is the temporary folder of the computer
gpu = "host"                # "swiftshader_indirect" for a computer without a graphics card
window = false              # true shows the simulated phone
exclude = []                # folders not needed in the test copy, such as ["videos", "store/*"]
build_timeout = 900         # seconds
color_tolerance = 60        # as in [desktop]
changed_part = 0.01         # as in [desktop]
idle_seconds = 6            # how long the idle test measures
max_idle_fps = 0            # 0 only writes the number in the summary
against = ""                # the older version, when --against is not given
mean_growth = 1.3           # the average interval between frames: 1.3 reports 30% more
slow_growth = 1.6           # the slowest intervals: 1.6 reports 60% more
```

<a id="ads"></a>

## Ads, servers, and other things that must not be real

The test copy opens your game many times. If the game has ads, it must use test ones: clicking your own real ads can get your account suspended. `[[phone.replace]]` changes a file of the **copy** before it is built, and `forbidden` stops everything if a text is still inside the finished test copy.

```toml
[phone]
forbidden = ["ca-app-pub-1234567890123456"]      # your real AdMob account

[[phone.replace]]
file = "scripts/ads.gd"
find = 'const USE_REAL_ADS := true'              # a regular expression
with = 'const USE_REAL_ADS := false'
```

If `find` is not in the file, Phone Lab stops, so a change of name does not silently bring the real ads back.

## Environment for the build

```toml
[phone.env]
JAVA_TOOL_OPTIONS = "-Xmx4g"
```

The variables under `[phone.env]` are added when the test copy is exported.
