"""The simulated phone: Google's Android emulator, started without a window and without changing it."""
import os, re, shutil, socket, subprocess, tempfile, time
from .config import Stop


def temporary(config, run):
    """While it is on, the emulator writes here 1 or 2 GB: what -read-only does not keep. Each run has a folder of its own."""
    return config.project / (config.phone['temporary'] or tempfile.gettempdir()) / ('phonelab-emulator-%d-%s' % (config.phone['port'], run))


def port_taken(port):
    with socket.socket() as s:
        s.settimeout(1)
        return s.connect_ex(('127.0.0.1', port)) == 0


def tidy_up(config, seconds=20):
    """Deletes the temporary files of the simulated phone on the port of the tests, also those of a run that was interrupted.
    Only when it is off, and only the folders made here: other emulators keep theirs. It takes some seconds to turn
    off and to let the files go, and what is still there at the end is deleted the next time."""
    every = temporary(config, '*')
    left = list(every.parent.glob(every.name))
    end = time.time() + seconds
    while left:
        if not port_taken(config.phone['port']):
            for folder in left:
                shutil.rmtree(folder, ignore_errors=True)
            left = [folder for folder in left if folder.exists()]
        if not left or time.time() >= end:
            return
        time.sleep(1)


# the cameras in the screen that Android can simulate; left and right are those of a phone held upright
CUTOUT = 'com.android.internal.display.cutout.emulation'
CAMERAS = {'left': CUTOUT + '.hole', 'middle': CUTOUT + '.tall', 'right': CUTOUT + '.corner'}


class Emulator:
    def __init__(self, config, folder):
        self.config, self.folder = config, folder
        # always an emulator, on a port of its own: a real phone on the cable, or another emulator, is never touched
        self.serial = 'emulator-%d' % config.phone['port']
        self.adb_path, self.process = config.adb(), None
        self.format = ''
        self.temporary = temporary(config, os.getpid())

    def adb(self, *command, timeout=60, text=True):
        r = subprocess.run([self.adb_path, '-s', self.serial, *command], capture_output=True, timeout=timeout)
        return (r.stdout + r.stderr).decode(errors='replace').replace('\r', '') if text else r.stdout

    def shell(self, command, timeout=60):
        return self.adb('shell', command, timeout=timeout)

    def ready(self):
        return self.shell('getprop sys.boot_completed').strip() == '1'

    def already_on(self):
        """Godot closes adb when it finishes an export, and adb takes a few seconds to find the phone again."""
        subprocess.run([self.adb_path, 'start-server'], capture_output=True, timeout=60)
        if not port_taken(self.config.phone['port']):
            return False
        for _ in range(60):
            if self.ready():
                return True
            time.sleep(1)
        raise Stop('port %d is taken, but the simulated phone there does not answer: close it, or change port under [phone]' % self.config.phone['port'])

    def phones(self):
        r = subprocess.run([self.config.emulator(), '-list-avds'], capture_output=True, timeout=60)
        return [x.strip() for x in r.stdout.decode(errors='replace').splitlines() if re.fullmatch(r'[\w.-]+', x.strip())]

    def start(self):
        if self.already_on():
            print('The simulated phone is already on.', flush=True)
            return self.no_warnings()
        phones, wanted = self.phones(), self.config.phone['avd']
        if not phones:
            raise Stop('there are no simulated phones: create one with the Device Manager of Android Studio')
        if wanted and wanted not in phones:
            raise Stop('there is no simulated phone called "%s". There are: %s' % (wanted, ', '.join(phones)))
        first = self.config.formats[0]
        # -read-only: whatever happens during the tests, the simulated phone stays as it was
        command = [self.config.emulator(), '-avd', wanted or phones[0], '-port', str(self.config.phone['port']), '-read-only', '-no-snapshot-save',
            '-no-snapshot-load', '-no-boot-anim', '-no-audio', '-gpu', self.config.phone['gpu'], '-skin', '%dx%d' % (first['short'], first['long'])]
        if not self.config.phone['window']:
            command.append('-no-window')
        tidy_up(self.config, 0)
        self.temporary.mkdir(parents=True, exist_ok=True)
        # Windows reads TMP and TEMP, macOS and Linux the other two
        places = dict.fromkeys(('TMP', 'TEMP', 'TMPDIR', 'ANDROID_TMP'), str(self.temporary))
        print('Starting the simulated phone (%s)...' % (wanted or phones[0]), flush=True)
        log = self.folder / 'emulator.txt'
        with open(log, 'wb') as out:
            self.process = subprocess.Popen(command, stdout=out, stderr=out, env={**os.environ, **places})
        for _ in range(120):
            time.sleep(2)
            if self.ready():
                self.no_warnings()
                self.calm_down()
                return self.no_warnings()
            if self.process.poll() is not None:
                break
        self.stop()
        said = re.findall(r'(?m)^(?:ERROR|FATAL)\s*\|\s*(.+?)\r?$', log.read_text(encoding='utf-8', errors='replace'))
        raise Stop('the simulated phone does not start%s. See %s' % (': ' + said[-1].rstrip('.') if said else '', log))

    def no_warnings(self):
        """Android's own programs, such as Bluetooth, sometimes fail in a simulated phone, and the warning would cover the game.
        If the game fails, the tests find it in the log all the same."""
        self.shell('settings put global hide_error_dialogs 1; am broadcast -a android.intent.action.CLOSE_SYSTEM_DIALOGS')

    def calm_down(self, seconds=150, times=3):
        """Just started, Android is busy for a couple of minutes and loses touches: wait until it is quiet."""
        read = lambda: [int(x) for x in self.shell('head -1 /proc/stat').split()[1:]]
        end, quiet = time.time() + seconds, 0
        while time.time() < end and quiet < times:
            a = read()
            time.sleep(2)
            spent = [y - x for x, y in zip(a, read())]
            quiet = quiet + 1 if spent and spent[3] > .7 * max(1, sum(spent)) else 0

    def set_format(self, f):
        wanted = 'wm size %dx%d; wm density %d' % (f['short'], f['long'], f['density'])
        if wanted == self.format:
            return
        self.format = wanted
        self.shell(wanted)
        # Android adapts for some seconds after this, and restarts the programs that are open
        time.sleep(2)
        self.calm_down(20, 2)

    def set_camera(self, name=None):
        """Puts a camera in the screen, or takes it away. Returns False if this version of Android cannot do it."""
        known = self.shell('cmd overlay list')
        if name and CAMERAS[name] not in known:
            return False
        on = re.findall(r'\[x\] (%s\.\w+)' % re.escape(CUTOUT), known)
        if on == ([CAMERAS[name]] if name else []):
            return True
        if name:
            self.shell('cmd overlay enable-exclusive --user 0 --category ' + CAMERAS[name])
        else:
            self.shell('; '.join('cmd overlay disable --user 0 ' + x for x in on))
        time.sleep(2)      # as after a change of format
        self.calm_down(20, 2)
        return True

    def rotation(self):
        """How the screen is turned now, in quarters of a turn."""
        found = re.search(r'mCurrentRotation=ROTATION_(\d+)', self.shell('dumpsys window displays'))
        return int(found.group(1)) // 90 if found else 0

    def turn(self, turns):
        """Turns the phone, as a hand does: its motion sensor says so, and Android decides what to do. A game that can
        only be landscape, but in both ways, listens to the sensor and not to the setting."""
        turns %= 4
        self.adb('emu', 'sensor', 'set', 'acceleration', ('0:9.81:0', '9.81:0:0', '0:-9.81:0', '-9.81:0:0')[turns])
        # few programs accept to be upside down when the sensor says so
        self.shell('settings put system user_rotation %d; settings put system accelerometer_rotation %d' % (turns, turns != 2))
        time.sleep(3)

    def stop(self):
        """Turns the phone off, only if these tests turned it on."""
        if self.process is None:
            return
        self.adb('emu', 'kill')
        try:
            self.process.wait(30)
        except subprocess.TimeoutExpired:
            self.process.kill()
        self.process = None
        tidy_up(self.config)
