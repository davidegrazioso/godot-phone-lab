"""The tests on the simulated phone: real installation, real touches, real rotation."""
import base64, fnmatch, importlib.util, io, json, re, shutil, time
from PIL import Image, ImageDraw
from . import build, copies, images
from .config import Stop
from .emulator import CAMERAS, Emulator


class Failed(Exception):
    """The test cannot go on. What went wrong is already in the report."""


class Phone:
    """What a phone test receives. See docs/phone-tests.md."""

    def __init__(self, config, report, emulator, package, folder):
        self.config, self.report, self.emulator, self.package, self.folder = config, report, emulator, package, folder
        self.test, self.orders, self.format = '', 0, config.formats[0]

    # ------------------------------------------------------------ checks
    def check(self, what, ok, extra=''):
        """Writes in the summary that something is wrong, and goes on. Returns ok."""
        return self.report.check('%s: %s' % (self.test, what), ok, extra)

    def need(self, what, ok, extra=''):
        """Like check, but if it is wrong this test ends here."""
        if not self.check(what, ok, extra):
            raise Failed

    # ------------------------------------------------------------ the game
    def in_front(self):
        return self.package in self.emulator.shell('dumpsys window | grep mCurrentFocus')

    def private(self, command):
        """A command with the rights of the game, to reach its private files."""
        return self.emulator.shell("run-as %s sh -c '%s'" % (self.package, command))

    def ask(self, timeout=20, **order):
        """Sends an order to the helper inside the test copy and waits for the answer."""
        self.orders += 1
        order['id'] = self.orders
        data = base64.b64encode(json.dumps(order).encode()).decode()
        self.private('cd files && rm -f phonelab_answer.json && echo %s | base64 -d > phonelab_order.tmp && mv phonelab_order.tmp phonelab_order.json' % data)
        end = time.time() + timeout
        while time.time() < end:
            text = self.private('cat files/phonelab_answer.json 2>/dev/null').strip()
            if text.startswith('{'):
                answer = json.loads(text)
                if answer.get('id') == order['id']:
                    return answer
            time.sleep(.1)
        return None

    def open(self):
        """Opens the game and waits until it answers."""
        # The emulator cannot read back the shaders the game saved: from the second start the screen would be black.
        # Real phones do not have this problem, so the saved shaders are simply thrown away.
        self.private('rm -rf files/shader_cache files/vulkan')
        for attempt in range(3):
            self.emulator.shell('logcat -b events -c; monkey -p %s -c android.intent.category.LAUNCHER 1 >/dev/null 2>&1' % self.package)
            start = time.time()
            while time.time() < start + 60:
                if self.ask(timeout=2, do='state'):
                    time.sleep(1)
                    return
                if time.time() > start + 10 and not self.emulator.shell('pidof ' + self.package).strip():
                    break
            # After a change of format Android may restart a program that is still opening, and Godot does not survive it.
            # Only in that case the game is opened again: if it closes by itself, that is a defect to report.
            if not re.search('wm_relaunch.*' + re.escape(self.package), self.emulator.shell('logcat -b events -d')):
                break
        self.need('the game opens', False)

    def close(self):
        self.emulator.shell('am force-stop ' + self.package)

    def reopen(self):
        """Closes the game completely and opens it again: what is on the screen afterwards comes from the saved files."""
        self.close()
        self.open()

    def clear_data(self):
        """Deletes everything the game saved on the simulated phone, as if it had just been installed."""
        self.emulator.shell('pm clear ' + self.package)

    def home(self):
        self.emulator.shell('input keyevent KEYCODE_HOME')
        time.sleep(2)

    def back_to_game(self):
        self.emulator.shell('am start -n $(cmd package resolve-activity --brief %s | tail -n 1) >/dev/null' % self.package)
        time.sleep(3)

    def back_button(self):
        self.emulator.shell('input keyevent KEYCODE_BACK')
        time.sleep(.5)

    def rotate(self, turns):
        """0 is upright, 1 is a quarter of a turn to the left, and so on."""
        self.emulator.turn(turns)

    # ------------------------------------------------------------ looking
    def screen(self):
        """What the game shows: {"width", "height", "controls": [...], "game": what state() returns}."""
        answer = self.ask(do='state')
        self.need('the game answers', answer is not None)
        return answer

    def game(self):
        """What state() returns in the scenes file."""
        return self.screen()['game']

    def find(self, name):
        """The visible button, text or 3D object with that node name, path or written text, or None. The name can contain *."""
        controls = self.screen()['controls']
        for kind in ('button', 'text'):
            for c in controls:
                if c['type'] == kind and any(fnmatch.fnmatchcase(c[k], name) for k in ('name', 'path', 'text')):
                    return c
        answer = self.ask(do='find', name=name)      # no button and no text: an object of the 3D world?
        self.need('the game answers', answer is not None)
        return answer['found']

    def wait_for(self, what, ready, seconds=20):
        """Waits until ready(game state) is true and returns the state."""
        end, state = time.time() + seconds, None
        while time.time() < end:
            state = self.game()
            if ready(state):
                return state
            time.sleep(.3)
        self.need('waiting for: ' + what, False, state)

    def lists(self):
        """The screens and animations of the scenes file."""
        answer = self.ask(do='list')
        self.need('the game answers', answer is not None)
        return answer

    def show(self, screen, language=None):
        """Goes straight to one of the screens listed in the scenes file."""
        answer = self.ask(timeout=40, do='show', name=screen, language=language or self.config.languages[0])
        self.need('screen "%s" can be shown' % screen, answer is not None)
        return answer

    def picture(self, name):
        """Takes a picture of the screen and keeps it in the results."""
        data = self.emulator.adb('exec-out', 'screencap', '-p', text=False)
        picture = Image.open(io.BytesIO(data)).convert('RGB')
        # when the format is not the one the phone was started with, the picture has black bands around it
        w, h = self.format['short'], self.format['long']
        if picture.width > picture.height:
            w, h = h, w
        k = min(picture.width / w, picture.height / h)
        x, y = round((picture.width - w * k) / 2), round((picture.height - h * k) / 2)
        if x > 0 or y > 0:
            picture = picture.crop((x, y, picture.width - x, picture.height - y))
        picture.save(self.folder / 'pictures' / (name + '.png'))
        self.check('picture %s is not black' % name, not images.is_black(picture))
        return picture

    # ------------------------------------------------------------ touching
    def tap(self, name, wait=.6):
        """A real touch in the middle of a button, a text or a 3D object."""
        found = self.find(name)
        self.need('there is "%s" to touch' % name, found is not None)
        self.tap_at(found['x'], found['y'], wait)

    def tap_at(self, x, y, wait=.6):
        """A real touch, in pixels of the screen."""
        self.need('the game is in front before a touch', self.in_front())
        self.emulator.shell('input tap %d %d' % (x, y))
        time.sleep(wait)

    def hold(self, name, seconds=1, wait=.6):
        """A finger that stays on a button, a text or a 3D object for some time: to walk, to steer, to charge."""
        found = self.find(name)
        self.need('there is "%s" to hold' % name, found is not None)
        self.swipe(found['x'], found['y'], found['x'], found['y'], seconds, wait)

    def swipe(self, x1, y1, x2, y2, seconds=.3, wait=.6):
        self.need('the game is in front before a swipe', self.in_front())
        self.emulator.shell('input swipe %d %d %d %d %d' % (x1, y1, x2, y2, seconds * 1000))
        time.sleep(wait)

    # ------------------------------------------------------------ measuring
    def frame_times(self, seconds):
        """How many times each interval (in ms) passed between two frames sent to the screen, as Android counts them."""
        shell = self.emulator.shell
        shell('dumpsys SurfaceFlinger --timestats -clear -enable')
        start = time.time()
        time.sleep(seconds)
        text = shell('dumpsys SurfaceFlinger --timestats -dump')
        spent = time.time() - start
        shell('dumpsys SurfaceFlinger --timestats -disable')
        times, frames = {}, 0
        for part in text.split('layerName = ')[1:]:
            if not part.startswith('SurfaceView[' + self.package):
                continue
            total = re.search(r'totalFrames = (\d+)', part)
            frames = max(frames, int(total.group(1)) if total else 0)
            found = re.search(r'present2present histogram[^\n]*\n([^\n]*)', part)
            for ms, n in re.findall(r'(\d+)ms=(\d+)', found.group(1) if found else ''):
                if int(n):
                    times[int(ms)] = times.get(int(ms), 0) + int(n)
        return times, frames / spent


# ---------------------------------------------------------------- the tests every game gets
def launch(phone):
    """Just installed, the game opens and shows something."""
    phone.clear_data()
    phone.open()
    phone.check('the game is in front', phone.in_front())
    phone.picture('launch')


def screens(phone):
    """Every screen in every format of phone: layout, and pictures compared with the reference."""
    config, names = phone.config, phone.lists()['screens']
    language = config.languages[0]
    try:
        for f in config.formats:
            phone.format = f
            phone.close()
            phone.emulator.set_format(f)
            phone.open()
            for name in names:
                answer = phone.show(name)
                for kind, what in answer['defects']:
                    phone.report.defect('phone ' + f['name'], language, kind, what, name)
                file = '%s_%s_%s' % (f['name'], language, name)
                reference, limits = config.reference / 'phone' / (file + '.png'), (config.phone['color_tolerance'], config.phone['changed_part'])
                # now and then the emulator gives a picture that is only half drawn: a real change is still there in the second one
                if images.differs(phone.picture(file), reference, *limits):
                    time.sleep(1)
                    if not images.differs(phone.picture(file), reference, *limits):
                        phone.report.notes.append('Picture %s came out wrong the first time, and right the second.' % file)
                images.compare(phone.report, file + '.png', phone.folder / 'pictures' / (file + '.png'), reference, phone.folder, *limits)
        cameras(phone, names, language)
    finally:
        phone.format = config.formats[0]
        phone.close()
        phone.emulator.turn(0)
        phone.emulator.set_camera(None)
        phone.emulator.set_format(phone.format)
    phone.open()


def cameras(phone, names, language):
    """Every screen again on a phone with a camera in the screen: which texts and buttons are under it?"""
    phone.format = f = phone.config.formats[0]
    for camera in phone.config.phone['cameras']:
        phone.close()
        phone.emulator.set_format(f)
        if not phone.emulator.set_camera(camera):
            phone.report.notes.append('Cameras in the screen not checked: this simulated phone cannot have them. Android 9 or later is needed.')
            return
        phone.open()
        seen = with_camera(phone, names, language, camera)
        if phone.config.landscape:      # turned the other way, the same camera goes from one thumb to the other
            before = phone.emulator.rotation()
            phone.emulator.turn(before + 2)
            if phone.emulator.rotation() != before:      # if not, the game allows only one way
                seen = with_camera(phone, names, language, camera, ' and turned the other way') or seen
                phone.emulator.turn(before)
            phone.emulator.turn(0)
        if not seen:
            phone.report.notes.append('With the camera %s, the game does not use the part of the screen near it.' % camera)


def with_camera(phone, names, language, camera, way=''):
    """Returns False if the game never had the camera inside its own part of the screen."""
    seen = False
    for name in names:
        answer = phone.show(name)
        for kind, what in answer['defects']:
            phone.report.defect('phone %s with the camera %s%s' % (phone.format['name'], camera, way), language, kind, what, name)
        seen = seen or bool(answer['cameras'])
        # Android does not draw the camera in its pictures: a black shape shows where it is
        file = 'camera_%s_%s%s_%s' % (camera, 'turned_' if way else '', language, name)
        picture = phone.picture(file)
        for box in answer['cameras']:
            ImageDraw.Draw(picture).rounded_rectangle(box, 40, 'black', 'white', 3)
        picture.save(phone.folder / 'pictures' / (file + '.png'))
    return seen


def resume(phone):
    """Home and back: the game is still there, not black and still alive."""
    phone.home()
    phone.check('the Home button leaves the game', not phone.in_front())
    phone.back_to_game()
    phone.check('coming back, the game is in front', phone.in_front())
    phone.screen()
    phone.picture('resume')


def idle(phone):
    """How often the first screen is drawn while nobody touches it: the less, the longer the battery lasts."""
    phone.show(phone.lists()['screens'][0])
    time.sleep(2)
    _, fps = phone.frame_times(phone.config.phone['idle_seconds'])
    phone.report.notes.append('Untouched, the first screen is drawn %.0f times a second.' % fps)
    limit = phone.config.phone['max_idle_fps']
    if limit:
        phone.check('untouched, the screen is drawn at most %d times a second' % limit, fps <= limit, '%.1f' % fps)


def measure(phone, animation):
    """Mean and nearly-worst milliseconds between two frames of an animation."""
    phone.close()
    phone.open()
    answer = phone.ask(timeout=40, do='play', name=animation, language=phone.config.languages[0])
    phone.need('animation "%s" can be played' % animation, answer is not None)
    times, _ = phone.frame_times(max(1, answer['frames'] / 60 * .8))
    total, so_far = sum(times.values()), 0
    phone.need('there are frames to measure in "%s"' % animation, total >= 5, total)
    for ms in sorted(times):
        so_far += times[ms]
        if so_far >= .95 * total:
            return sum(a * n for a, n in times.items()) / total, ms


def smoothness(phone, apks):
    """This version and an older one, in turns on the same simulated phone. Only the comparison counts."""
    config, names = phone.config, phone.lists()['animations']
    best, slow = {}, []
    if not names:
        phone.report.notes.append('Smoothness not measured: animations() is empty in the scenes file.')
        return
    try:
        for turn in range(4):
            for version in ('old', 'now'):
                install(phone, apks[version], fresh=True)
                for name in names:
                    now = measure(phone, name)
                    before = best.get((version, name), now)
                    best[version, name] = tuple(min(a, b) for a, b in zip(before, now))
            slow = []
            for name in names:
                (ma, xa), (mb, xb) = best['old', name], best['now', name]
                if mb > ma * config.phone['mean_growth'] or xb > xa * config.phone['slow_growth']:
                    slow.append('"%s": usual interval from %.0f to %.0f ms, nearly the worst from %d to %d ms' % (name, ma, mb, xa, xb))
            if turn >= 1 and not slow:      # if it looks slower, more turns to be sure
                break
    finally:
        install(phone, apks['now'], fresh=True)
    phone.check('as smooth as %s' % apks['name'], not slow, '; '.join(slow))
    for name in names:
        phone.report.notes.append('Smoothness of "%s", only as a comparison: %.0f ms between frames, it was %.0f ms.' % (name, best['now', name][0], best['old', name][0]))


def install(phone, apk, fresh=False):
    if fresh:
        phone.emulator.adb('uninstall', phone.package)
    answer = phone.emulator.adb('install', '-r', str(apk), timeout=240)
    phone.need('the test copy can be installed', 'Success' in answer, answer.strip()[-300:])


BUILTIN = {'launch': launch, 'screens': screens, 'resume': resume, 'idle': idle, 'smoothness': smoothness}


def own_tests(config):
    file = config.project / config.phone['tests']
    if not file.exists():
        return []
    spec = importlib.util.spec_from_file_location('phone_tests', file)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return [(name.removeprefix('test_'), f) for name, f in vars(module).items() if name.startswith('test_') and callable(f)]


def run(config, report, folder, only, against, reuse, leave_on):
    config.need_scenes()
    against = against or config.phone['against']
    for name in config.phone['builtin']:
        if name not in BUILTIN:
            raise Stop('unknown test "%s" in builtin. There are: %s' % (name, ', '.join(BUILTIN)))
    for name in config.phone['cameras']:
        if name not in CAMERAS:
            raise Stop('unknown camera "%s" in cameras. There are: %s' % (name, ', '.join(CAMERAS)))
    tests = [(name, BUILTIN[name]) for name in config.phone['builtin']]
    tests = [t for t in tests if t[0] != 'smoothness'] + own_tests(config) + [t for t in tests if t[0] == 'smoothness']
    if only:
        tests = [t for t in tests if any(fnmatch.fnmatch(t[0], p) for p in only)]
    if not against and any(t[0] == 'smoothness' for t in tests):
        tests = [t for t in tests if t[0] != 'smoothness']
        report.notes.append('Smoothness not compared: no older version given (--against).')
    if not tests:
        raise Stop('no test to run with these names')
    package = build.package(config)
    emulator = Emulator(config, folder)
    (folder / 'pictures').mkdir(parents=True, exist_ok=True)

    apks = {'now': config.results / 'apk' / 'now.apk', 'name': against}
    if not reuse or not apks['now'].exists():
        print('Building the test copy...', flush=True)
        build.build(config, config.project, apks['now'])
    if any(t[0] == 'smoothness' for t in tests):
        print('Building the older version (%s), only the first time...' % against, flush=True)
        old = config.results / 'copies' / 'old'
        copies.old_version(config, against, old)
        apks['old'] = build.build(config, old, None)

    phone = Phone(config, report, emulator, package, folder)
    try:
        emulator.start()
        emulator.shell('settings put secure immersive_mode_confirmations confirmed; svc power stayon true')
        emulator.turn(0)
        emulator.set_camera(None)      # a run that was interrupted may have left one
        emulator.set_format(config.formats[0])
        phone.test = 'install'
        try:
            install(phone, apks['now'], fresh=True)
            phone.open()
        except Failed:
            return
        for name, test in tests:
            phone.test, start, before = name, time.time(), len(report.errors)
            print(name, flush=True)
            emulator.shell('logcat -c')
            try:
                if name == 'smoothness':
                    test(phone, apks)
                else:
                    test(phone)
            except Failed:
                pass
            except Exception as error:      # a mistake in one test must not stop the others
                phone.check('the test stopped', False, repr(error))
            log = emulator.shell('logcat -d -v brief')
            (folder / ('log_%s.txt' % name)).write_text(log, encoding='utf-8')
            if len(report.errors) > before:
                try:
                    phone.picture('error_' + name)
                except Exception:
                    pass
            wrong = errors_in(log, package)
            phone.check('no errors in the log of the phone', not wrong, wrong[:3])
            print('  %s in %d seconds' % ('ok' if len(report.errors) == before else 'ERRORS', time.time() - start), flush=True)
    finally:
        if leave_on:
            print('The simulated phone stays on.')
        else:
            emulator.stop()


def errors_in(log, package):
    p = re.escape(package)
    bad = re.compile(r'SCRIPT ERROR|USER ERROR|Process: %s\b|ANR in %s\b|Fatal signal.*godot|>>> %s ' % (p, p, p))
    # When the Home button is pressed, Android takes the screen away while a frame is on its way. The game goes on, and
    # if it did not, the tests would see it: it stays black or does not answer.
    harmless = re.compile(r'WARNING|at: push_warning|VK_ERROR_SURFACE_LOST_KHR|at: command_queue_execute_and_present')
    return [line for line in log.splitlines() if bad.search(line) or (re.match(r'E/godot', line) and not harmless.search(line))]
