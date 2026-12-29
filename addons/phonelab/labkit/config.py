"""Settings: phonelab.toml in the folder of the game, plus phonelab.local.toml for what depends on this computer."""
import os, platform, re, shutil, sys, tomllib
from pathlib import Path

WINDOWS = os.name == 'nt'
EXE = '.exe' if WINDOWS else ''

# the most common shapes of phone screen: width, height, density
FORMATS = [
    {'name': '1080x2400', 'width': 1080, 'height': 2400, 'density': 420},
    {'name': '1080x2340', 'width': 1080, 'height': 2340, 'density': 420},
    {'name': '1080x2220', 'width': 1080, 'height': 2220, 'density': 440},
    {'name': '720x1600', 'width': 720, 'height': 1600, 'density': 280},
]
DEFAULTS = {
    'scenes': 'tests/phonelab/scenes.gd',
    'reference': 'tests/phonelab/reference',
    'results': '.phonelab',
    'languages': ['en'],
    'orientation': 'auto',
    'format': FORMATS,
    'godot': '',
    'desktop': {'jobs': 0, 'timeout': 240, 'picture_scale': 0.5, 'color_tolerance': 14, 'changed_part': 0.0001, 'moved_object': 0.01, 'work_growth': 1.25},
    'frames': {'against': '', 'median_growth': 1.2, 'worst_growth': 1.4},
    'phone': {
        'tests': 'tests/phonelab/phone_tests.py', 'builtin': ['launch', 'screens', 'resume', 'idle', 'smoothness'],
        'cameras': ['left', 'middle', 'right'], 'preset': 'Android', 'exclude': [], 'replace': [], 'forbidden': [], 'env': {}, 'build_timeout': 900,
        'sdk': '', 'avd': '', 'port': 5580, 'temporary': '', 'gpu': 'host', 'window': False,
        'color_tolerance': 60, 'changed_part': 0.01, 'idle_seconds': 6, 'max_idle_fps': 0, 'against': '',
        'mean_growth': 1.3, 'slow_growth': 1.6,
    },
}


class Stop(Exception):
    """Something is missing and the tests cannot go on. The message is for the person."""


def merge(base, extra, where=''):
    out = dict(base)
    for key, value in extra.items():
        if key not in base:
            raise Stop('unknown setting "%s%s" in phonelab.toml. Known here: %s' % (where, key, ', '.join(base)))
        out[key] = merge(base[key], value, where + key + '.') if isinstance(base[key], dict) and key != 'env' else value
    return out


class Config:
    def __init__(self, project, godot=''):
        self.project = Path(project).resolve()
        if not (self.project / 'project.godot').exists():
            raise Stop('there is no project.godot in %s: run Phone Lab from the folder of the game, or use --project' % self.project)
        values = DEFAULTS
        for name in ('phonelab.toml', 'phonelab.local.toml'):
            if (self.project / name).exists():
                try:
                    values = merge(values, tomllib.loads((self.project / name).read_text(encoding='utf-8')))
                except tomllib.TOMLDecodeError as error:
                    raise Stop('%s is not valid: %s' % (name, error))
        self.values = values
        self.desktop, self.frames, self.phone = values['desktop'], values['frames'], values['phone']
        self.languages = values['languages']
        self.scenes = 'res://' + values['scenes'].removeprefix('res://')
        self.scenes_file = self.project / self.scenes.removeprefix('res://')
        self.reference = self.project / values['reference']
        self.results = self.project / values['results']
        self.godot_wanted = godot or values['godot'] or os.environ.get('GODOT', '')
        text = (self.project / 'project.godot').read_text(encoding='utf-8')
        found = re.search(r'(?m)^config/name="(.*)"', text)
        self.name = found.group(1) if found else self.project.name
        # phones have a setting of their own, and "mobile" is the default of Godot
        found = re.search(r'(?m)^renderer/rendering_method\.mobile="(\w+)"', text)
        self.renderer = found.group(1) if found else 'mobile'
        if values['orientation'] == 'auto':
            found = re.search(r'(?m)^window/handheld/orientation=(\d)', text)
            # 0, 2 and 4 are the landscape values of Godot, and 0 is the default
            self.landscape = (int(found.group(1)) if found else 0) in (0, 2, 4)
        else:
            self.landscape = values['orientation'] == 'landscape'
        self.formats = []
        for f in values['format']:
            short, long = sorted((f['width'], f['height']))
            size = (long, short) if self.landscape else (short, long)
            self.formats.append({'name': f.get('name', '%dx%d' % (short, long)), 'width': size[0], 'height': size[1], 'short': short, 'long': long,
                'density': f.get('density', 420)})
        if not self.formats:
            raise Stop('there are no phone formats in phonelab.toml')

    def need_scenes(self):
        if not self.scenes_file.exists():
            raise Stop('%s is missing: it is the file that lists the screens of the game. Create it with:  phonelab.py init' % self.scenes_file)

    # ------------------------------------------------------------ programs on this computer
    def godot(self):
        wanted = [self.godot_wanted] if self.godot_wanted else ['godot', 'godot4', 'Godot']
        for name in wanted:
            path = name if os.path.isfile(name) else shutil.which(name)
            if path:
                # on Windows the normal program does not write its messages: the "console" one next to it does
                console = Path(path).with_name(Path(path).stem + '_console.exe')
                return str(console if WINDOWS and console.exists() else path)
        raise Stop('Godot not found%s. Set the GODOT variable, or godot = "..." in phonelab.local.toml, or use --godot' % (
            ' at %s' % self.godot_wanted if self.godot_wanted else ''))

    def sdk(self):
        home = Path.home()
        places = [self.phone['sdk'], os.environ.get('ANDROID_HOME'), os.environ.get('ANDROID_SDK_ROOT'),
            os.environ.get('LOCALAPPDATA') and os.environ['LOCALAPPDATA'] + '/Android/Sdk', home / 'Library/Android/sdk', home / 'Android/Sdk']
        for place in places:
            if place and (Path(place) / 'platform-tools' / ('adb' + EXE)).exists():
                return Path(place)
        raise Stop('Android SDK not found. Install it with Android Studio, or set ANDROID_HOME, or sdk = "..." under [phone] in phonelab.local.toml')

    def adb(self):
        return str(self.sdk() / 'platform-tools' / ('adb' + EXE))

    def emulator(self):
        path = self.sdk() / 'emulator' / ('emulator' + EXE)
        if not path.exists():
            raise Stop('the Android emulator is not in %s: install "Android Emulator" from the SDK Manager of Android Studio' % self.sdk())
        return str(path)

    def abi(self):
        return 'arm64-v8a' if platform.machine().lower() in ('arm64', 'aarch64') else 'x86_64'
