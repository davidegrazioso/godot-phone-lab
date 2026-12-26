"""The commands of phonelab.py."""
import argparse, json, shutil, subprocess
from pathlib import Path
from .config import Config, Stop

SCENES = '''extends "res://addons/phonelab/scenes.gd"
## The screens and animations of this game, for Godot Phone Lab. See docs/scenes.md in its repository.


func screens() -> Array:
	return ["start"]


func prepare(screen: String) -> void:
	match screen:
		"start":
			pass      # the main scene, as it opens


## What the phone tests can read about the game.
func state() -> Dictionary:
	return {}
'''
SETTINGS = '''# Settings of Godot Phone Lab. All of them: docs/configuration.md in its repository.
languages = ["en"]

[phone]
preset = "Android"
'''
PHONE_TESTS = '''"""Tests of this game on the simulated phone. Each function called test_... is a test. See docs/phone-tests.md."""


# def test_play(phone):
#     phone.show("start")
#     phone.tap("PlayButton")
#     phone.wait_for("the game starts", lambda game: game["page"] == "game")
'''


def options():
    p = argparse.ArgumentParser(prog='phonelab.py', description='Tests the screens, layout and smoothness of a Godot game, on the PC and on simulated Android phones.')
    p.add_argument('--project', default='.', help='folder of the game (default: this one)')
    p.add_argument('--godot', default='', help='the Godot program to use')
    c = p.add_subparsers(dest='command', required=True, metavar='command')
    add = lambda name, text: c.add_parser(name, help=text, description=text)
    names = lambda x: [n for n in x.split(',') if n]
    add('init', 'creates the settings and the files for the tests of a new game')
    add('doctor', 'checks that everything needed is on this computer')
    x = add('screens', 'on the PC: layout, pictures and graphics work of every screen')
    x.add_argument('--only', type=names, default=[], help='only these screens, such as menu,shop_*')
    x.add_argument('--strict', action='store_true', help='a change from the reference counts as a failure')
    x = add('frames', 'on the PC: is this version slower than an older one?')
    x.add_argument('--against', default='', help='the older version: a git tag, branch or commit, or a folder')
    x.add_argument('--only', type=names, default=[], help='only these animations')
    x = add('phone', 'on the simulated phone: opening, screens in every format, touches, smoothness, and your own tests')
    x.add_argument('--only', type=names, default=[], help='only these tests, such as launch,play')
    x.add_argument('--against', default='', help='the older version to compare smoothness with')
    x.add_argument('--skip-build', action='store_true', help='uses the last test copy')
    x.add_argument('--leave-on', action='store_true', help='does not turn the simulated phone off')
    x.add_argument('--strict', action='store_true', help='a change from the reference counts as a failure')
    x = add('accept', 'what the last run found becomes the new reference')
    x.add_argument('what', choices=['pictures', 'work', 'defects'], nargs='+')
    x.add_argument('--only', type=names, default=[], help='only the pictures or screens with these names')
    return p.parse_args()


def init(config):
    files = {config.project / 'phonelab.toml': SETTINGS, config.scenes_file: SCENES, config.project / config.phone['tests']: PHONE_TESTS,
        config.reference / '.gdignore': '', config.results / '.gdignore': '', config.results / '.gitignore': '*\n'}
    for file, text in files.items():
        if file.exists():
            print('already there:', file)
            continue
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(text, encoding='utf-8', newline='\n')
        print('created:', file)
    print('\nNow list your screens in %s, then run:  phonelab.py screens' % config.scenes_file.name)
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


def accept(config, what, only):
    """The reference changes only here, and only when asked."""
    import fnmatch
    chosen = lambda name: not only or any(fnmatch.fnmatch(name, p) or fnmatch.fnmatch(name, '*_' + p) or fnmatch.fnmatch(name, '*|' + p) for p in only)
    done = 0
    for file in [config.results / title / 'accept.json' for title in ('screens', 'phone')]:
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
        if 'work' in what and found['work']:
            reference = config.reference / 'work.json'
            work = json.loads(reference.read_text(encoding='utf-8')) if reference.exists() else {}
            for key in [k for k in found['work'] if chosen(k)]:
                work[key] = found['work'].pop(key)
                done += 1
            reference.parent.mkdir(parents=True, exist_ok=True)
            reference.write_text('{\n' + ',\n'.join('%s: %s' % (json.dumps(k), json.dumps(work[k])) for k in sorted(work)) + '\n}\n', encoding='utf-8', newline='\n')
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


def main():
    o = options()
    try:
        config = Config(o.project, o.godot)
        if o.command == 'init':
            return init(config)
        if o.command == 'doctor':
            return doctor(config)
        if o.command == 'accept':
            return accept(config, o.what, o.only)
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
            desktop.screens(config, report, folder, o.only)
        elif o.command == 'frames':
            desktop.frames(config, report, folder, o.only, o.against)
        else:
            phone.run(config, report, folder, o.only, o.against, o.skip_build, o.leave_on)
        return report.finish(getattr(o, 'strict', False))
    except Stop as stop:
        print('\nSTOPPED:', stop)
        return 2
    except KeyboardInterrupt:
        print('\nInterrupted.')
        return 2
