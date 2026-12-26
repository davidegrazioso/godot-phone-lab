"""Does Phone Lab find what it says it finds? Breaks a copy of the example game on purpose, in several ways, and
checks that each defect is reported, and that the healthy copy gives no false alarms.  Run:  python selftest.py [godot]"""
import os, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKIP = shutil.ignore_patterns('.git', '.godot', '.phonelab', '__pycache__', 'reference')
MAIN, SCENE, IT = 'example/main.gd', 'example/main.tscn', 'example/text/it.po'
godot = sys.argv[1] if len(sys.argv) > 1 else ''
failed = 0


def lab(folder, *command):
    r = subprocess.run([sys.executable, str(folder / 'addons/phonelab/phonelab.py'), '--project', str(folder), *(['--godot', godot] if godot else []), *command],
        capture_output=True, text=True, encoding='utf-8', errors='replace', env=dict(os.environ, PYTHONIOENCODING='utf-8'))
    return r.returncode, r.stdout + r.stderr


def expect(what, ok, output):
    global failed
    print('  %s  %s' % ('ok    ' if ok else 'FAILED', what), flush=True)
    if not ok:
        failed += 1
        print(output)


def change(folder, file, old, new):
    path = folder / file
    text = path.read_text(encoding='utf-8')
    assert old in text, (file, old)
    path.write_text(text.replace(old, new, 1), encoding='utf-8')


DEFECTS = [      # name, changes to the game, what the summary must say
    ('a button moved off the screen', [(MAIN, '\tshow_page("menu")\n\n', '\tshow_page("menu")\n\t%PlayButton.top_level = true\n\t%PlayButton.position = Vector2(500, 300)\n\n')], 'button outside the screen: Play'),
    ('a text wider than the screen', [(IT, 'Prendi la stella', 'Prendi tutte le stelle che cadono')], 'text outside the screen: Prendi tutte le stelle'),
    ('a text that leaves its box', [(MAIN, '\tshow_page("menu")\n\n', '\tshow_page("menu")\n\t%FinalScore.top_level = true\n\t%FinalScore.global_position = Vector2(60, 600)\n\n')], 'text leaves its box: Stars: 123'),
    ('a cut text', [(MAIN, '\tshow_page("menu")\n\n', '\tshow_page("menu")\n\t%LanguageButton.clip_text = true\n\t%LanguageButton.add_theme_font_size_override("font_size", 90)\n\n')], 'text is cut: Language: English'),
    ('two texts on top of each other', [(MAIN, '\tshow_page("menu")\n\n', '\tshow_page("menu")\n\t%Best.top_level = true\n\t%Best.position = Vector2(250, 560 if size.y < 1500 else 630)\n\n')], 'texts overlap: Star Catch <> Best'),
    ('a missing translation', [(IT, 'msgid "AGAIN"\nmsgstr "Gioca ancora"\n', '')], 'missing translation: AGAIN'),
    ('a character the font does not have', [(IT, '"Gioca"', '"Gioca \U00013080"')], 'characters missing from the font'),
    ('a changed colour', [(SCENE, 'Color(0.18, 0.22, 0.42, 1)', 'Color(0.42, 0.22, 0.18, 1)')], 'picture 1080x2400_en_results.png'),
    ('a screen that redraws everything all the time', [(MAIN, '\tshow_page("menu")\n\n', '\tshow_page("menu")\n\tvar t := Timer.new()\n\tadd_child(t)\n\tt.start(0.001)\n\tt.timeout.connect(func(): for n in find_children("*", "Control", true, false): n.queue_redraw())\n\n')], 'MORE GRAPHICS WORK'),
    ('a script error', [(MAIN, '\tshow_page("menu")\n\n', '\tshow_page("menu")\n\tvar nothing: Node = null\n\tnothing.show()\n\n')], 'SCRIPT ERROR'),
]


def main():
    base = Path(tempfile.mkdtemp(prefix='phonelab-selftest-'))
    try:
        good = base / 'good'
        shutil.copytree(HERE, good, ignore=SKIP)
        # one format is enough here, and it makes the test quick
        (good / 'phonelab.toml').write_text('languages = ["en", "it"]\n[[format]]\nname = "1080x2400"\nwidth = 1080\nheight = 2400\n[desktop]\njobs = 2\n', encoding='utf-8')
        print('The healthy game:')
        lab(good, 'screens')
        lab(good, 'accept', 'pictures', 'work')
        code, out = lab(good, 'screens', '--strict')
        expect('no false alarms', code == 0 and 'ALL OK' in out, out)
        shutil.copytree(good, base / 'same')
        print('Broken on purpose:')
        def broken(i):
            bad = base / ('bad%d' % i)
            shutil.copytree(good, bad, ignore=shutil.ignore_patterns('.phonelab'))
            for c in DEFECTS[i][1]:
                change(bad, *c)
            return lab(bad, 'screens', '--strict')
        with ThreadPoolExecutor(3) as pool:
            for (name, _, wanted), (code, out) in zip(DEFECTS, pool.map(broken, range(len(DEFECTS)))):
                expect(name, code == 1 and wanted in out, out)
        print('Smoothness:')
        code, out = lab(good, 'frames', '--against', '../same')
        expect('the same game is not slower than itself', code == 0, out)
        slow = base / 'slow'
        shutil.copytree(good, slow, ignore=shutil.ignore_patterns('.phonelab'))
        change(slow, MAIN, '\ttime_left -= delta\n', '\ttime_left -= delta\n\tOS.delay_msec(3)\n')
        code, out = lab(slow, 'frames', '--against', '../good')
        expect('3 ms more in each frame', code == 1 and 'SLOWER FRAMES' in out, out)
    finally:
        shutil.rmtree(base, ignore_errors=True)
    print('\nALL OK' if not failed else '\nFAILED: %d' % failed)
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
