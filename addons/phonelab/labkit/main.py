"""The commands of phonelab.py."""
import argparse, json, shutil, subprocess, sys, traceback
from pathlib import Path
from .config import Config, Stop
from .emulator import tidy_up

SETTINGS = '''# Settings of Godot Phone Lab. All of them: docs/configuration.md in its repository.
languages = %s

[phone]
preset = "Android"
'''
PHONE_TESTS = '''"""Tests of this game on the simulated phone. Each function called test_... is a test. See docs/phone-tests.md."""


# def test_play(phone):
#     phone.show("menu")
#     phone.tap("PlayButton")
#     phone.wait_for("the game starts", lambda game: game["page"] == "game")
'''


def options():
    p = argparse.ArgumentParser(prog='phonelab.py', description='Tests the screens, layout and smoothness of a Godot game, on the PC and on simulated Android phones.')
    p.add_argument('--project', default='.', help='folder of the game (default: this one)')
    p.add_argument('--godot', default='', help='the Godot program to use')
    p.add_argument('--panel', default='', help=argparse.SUPPRESS)      # used by the panel in the editor
    c = p.add_subparsers(dest='command', required=True, metavar='command')
    add = lambda name, text: c.add_parser(name, help=text, description=text)
    names = lambda x: [n for n in x.split(',') if n]
    add('init', 'creates the settings and the files for the tests of a new game')
    add('doctor', 'checks that everything needed is on this computer')
    x = add('screens', 'on the PC: layout, pictures and graphics work of every screen')
    x.add_argument('--only', type=names, default=[], help='only these screens, such as menu,shop_*')
    x.add_argument('--strict', action='store_true', help='a change from the reference counts as a failure')
    x.add_argument('--skip-import', action='store_true', help='the editor is open and has already imported the files')
    x = add('frames', 'on the PC: is this version slower than an older one?')
    x.add_argument('--against', default='', help='the older version: a git tag, branch or commit, or a folder')
    x.add_argument('--only', type=names, default=[], help='only these animations')
    x.add_argument('--skip-import', action='store_true', help='the editor is open and has already imported the files')
    x = add('phone', 'on the simulated phone: opening, screens in every format, touches, smoothness, and your own tests')
    x.add_argument('--only', type=names, default=[], help='only these tests, such as launch,play')
    x.add_argument('--against', default='', help='the older version to compare smoothness with')
    x.add_argument('--skip-build', action='store_true', help='uses the last test copy')
    x.add_argument('--leave-on', action='store_true', help='does not turn the simulated phone off')
    x.add_argument('--strict', action='store_true', help='a change from the reference counts as a failure')
    x = add('accept', 'what the last run found becomes the new reference')
    x.add_argument('what', choices=['pictures', 'work', 'defects'], nargs='+')
    x.add_argument('--only', type=names, default=[], help='only the pictures or screens with these names')
    x.add_argument('--from', dest='source', choices=['screens', 'phone'], default='', help='only from the last run of this command')
    c.add_parser('tidy')      # not in the help: the panel uses it after Stop
    return p.parse_args()


def init(config):
    from .finder import Finder, scenes_file
    find = Finder(config.project)
    screens, languages = find.screens(), find.languages()
    new = not config.scenes_file.exists()
    files = {config.project / 'phonelab.toml': SETTINGS % json.dumps(languages), config.scenes_file: scenes_file(screens, find.places), config.project / config.phone['tests']: PHONE_TESTS,
        config.reference / '.gdignore': '', config.results / '.gdignore': '', config.results / '.gitignore': '*\n'}
    for file, text in files.items():
        if file.exists():
            print('already there:', file)
            continue
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(text, encoding='utf-8', newline='\n')
        print('created:', file)
    if new:
        print('\nScreens found: %d (%s)' % (len(screens), ', '.join(name for name, _ in screens)))
        if find.places:
            print('Places in 3D that you can add to the list: %s' % ', '.join(find.places))
        print('Languages found: %s' % ', '.join(languages))
        print('\nCheck the list in %s and add the difficult cases: a lost game, the longest name, a full inventory.' % config.scenes_file.name)
        print('Then test the screens: the button in the panel, or  phonelab.py screens')
    return 0


def doctor(config):
    from .build import package
    from .emulator import Emulator
    failed = {'pc': 0, 'phone': 0}

    def look(where, what, get):
        try:
            print('  ok       %s: %s' % (what, get()))
        except Exception as error:
            failed[where] += 1
            print('  MISSING  %s: %s' % (what, error))

    def pillow():
        import PIL
        return PIL.__version__

    def templates():
        version = subprocess.run([config.godot(), '--version'], capture_output=True, timeout=60).stdout.decode().strip().splitlines()[-1]
        return version

    def phones():
        found = Emulator(config, config.results).phones()
        if not found:
            raise Stop('create one with the Device Manager of Android Studio')
        return ', '.join(found)
    print('For the tests on the PC:')
    look('pc', 'Pillow', pillow)
    look('pc', 'Godot', lambda: '%s (%s)' % (templates(), config.godot()))
    look('pc', 'list of screens', lambda: config.need_scenes() or config.scenes_file)
    print('For the tests on the simulated phone:')
    look('phone', 'Android SDK', config.sdk)
    look('phone', 'emulator', config.emulator)
    look('phone', 'simulated phones', phones)
    look('phone', 'export preset', lambda: '%s, package %s' % (config.phone['preset'], package(config)))
    print('\nPC tests: %s. Phone tests: %s.' % tuple('ready' if not n else 'not ready' for n in (failed['pc'], failed['phone'])))
    return 1 if failed['pc'] else 0


def accept(config, what, only, source=''):
    """The reference changes only here, and only when asked."""
    import fnmatch
    chosen = lambda name: not only or any(fnmatch.fnmatch(name, p) or fnmatch.fnmatch(name, '*_' + p) or fnmatch.fnmatch(name, '*|' + p) for p in only)
    done = 0
    for file in [config.results / title / 'accept.json' for title in ([source] if source else ['screens', 'phone'])]:
        if not file.exists():
            continue
        found = json.loads(file.read_text(encoding='utf-8'))
        if 'pictures' in what:
            left = []
            for new, reference in found['pictures']:
                if chosen(Path(new).stem) and Path(new).exists():
                    Path(reference).parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(new, reference)
                    done += 1
                else:
                    left.append([new, reference])
            found['pictures'] = left
        for kind, word in (('objects', 'pictures'), ('work', 'work')):      # the 3D objects go with the picture they are in
            keys = [k for k in found.get(kind, {}) if chosen(k.replace('|', '_')) or chosen(k)] if word in what else []
            if not keys:
                continue
            reference = config.reference / (kind + '.json')
            values = json.loads(reference.read_text(encoding='utf-8')) if reference.exists() else {}
            for key in keys:
                values[key] = found[kind].pop(key)
                done += 1
            reference.parent.mkdir(parents=True, exist_ok=True)
            reference.write_text('{\n' + ',\n'.join('%s: %s' % (json.dumps(k), json.dumps(values[k])) for k in sorted(values)) + '\n}\n', encoding='utf-8', newline='\n')
        if 'defects' in what and found['defects']:
            reference = config.reference / 'known_defects.txt'
            old = reference.read_text(encoding='utf-8') if reference.exists() else '# Defects that stay for now. Delete a line when it is fixed, so that it is reported if it comes back.\n'
            old += '\n'.join(found['defects']) + '\n'
            reference.parent.mkdir(parents=True, exist_ok=True)
            reference.write_text(old, encoding='utf-8', newline='\n')
            done += len(found['defects'])
            found['defects'] = []
        file.write_text(json.dumps(found, indent=1), encoding='utf-8')
    print('Accepted: %d.' % done if done else 'Nothing to accept from the last run.')
    return 0


class Panel:
    """What the panel in the editor shows. The output goes in a file that it reads while the tests run, and at the end
    there is another one with the outcome."""

    def __init__(self, file):
        self.file, self.screen = Path(file), sys.stdout
        self.file.unlink(missing_ok=True)
        self.output = open(self.file.with_suffix('.txt'), 'w', encoding='utf-8')
        sys.stdout = self

    def write(self, text):
        self.output.write(text)
        self.output.flush()
        if self.screen is not None:
            self.screen.write(text)

    def flush(self):
        if self.screen is not None:
            self.screen.flush()

    def isatty(self):
        return False

    def finish(self, folder, command, code):
        out = {'command': command, 'code': code, 'folder': '', 'summary': '', 'pictures': [], 'objects': 0, 'work': 0, 'defects': 0}
        if folder and (folder / 'accept.json').exists():
            found = json.loads((folder / 'accept.json').read_text(encoding='utf-8'))
            out.update(folder=folder.as_posix(), summary=(folder / 'summary.txt').read_text(encoding='utf-8'), objects=len(found.get('objects', {})), work=len(found['work']), defects=len(found['defects']))
            for new, reference in found['pictures']:
                changed = folder / ('CHANGED_' + Path(new).name)
                out['pictures'].append({'name': Path(new).stem, 'show': (changed if changed.exists() else Path(new)).as_posix(), 'new': not changed.exists()})
        sys.stdout = self.screen
        self.output.close()
        partial = self.file.with_suffix('.tmp')
        partial.write_text(json.dumps(out), encoding='utf-8')
        partial.replace(self.file)


def main():
    o = options()
    if not o.panel:
        return run(o)
    panel = Panel(o.panel)
    try:
        code = run(o)
    except Exception:
        print(traceback.format_exc())
        code = 2
    shown = getattr(o, 'source', '') or o.command
    # if it could not run, what is in the folder comes from another time
    folder = Config(o.project, o.godot).results / shown if code != 2 else None
    panel.finish(folder, shown, code)
    return code


def run(o):
    try:
        config = Config(o.project, o.godot)
        if o.command == 'init':
            return init(config)
        if o.command == 'doctor':
            return doctor(config)
        if o.command == 'tidy':
            tidy_up(config)
            return 0
        if o.command == 'accept':
            return accept(config, o.what, o.only, o.source)
        try:
            import PIL
        except ImportError:
            raise Stop('Pillow is missing. Install it with:  python -m pip install Pillow')
        from . import desktop, phone
        from .report import Report
        config.godot()
        folder = config.results / o.command
        shutil.rmtree(folder, ignore_errors=True)
        folder.mkdir(parents=True, exist_ok=True)
        (config.results / '.gdignore').touch()
        (config.results / '.gitignore').write_text('*\n')
        report = Report(config, o.command)
        if o.command == 'screens':
            desktop.screens(config, report, folder, o.only, o.skip_import)
        elif o.command == 'frames':
            desktop.frames(config, report, folder, o.only, o.against, o.skip_import)
        else:
            phone.run(config, report, folder, o.only, o.against, o.skip_build, o.leave_on)
        return report.finish(getattr(o, 'strict', False))
    except Stop as stop:
        print('\nSTOPPED:', stop)
        return 2
    except KeyboardInterrupt:
        print('\nInterrupted.')
        return 2
