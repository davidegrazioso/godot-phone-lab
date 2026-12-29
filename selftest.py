"""Does Phone Lab find what it says it finds? Breaks a copy of the example game on purpose, in several ways, and
checks that each defect is reported, that the healthy copy gives no false alarms, that the panel in the editor works, and
that the documentation says the same in all its languages.  Run:  python selftest.py [godot]
With --phone it only tries a small 3D world on the simulated phone, with real touches, and then the same in landscape."""
import os, re, shutil, socket, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE / 'addons/phonelab'), str(HERE / 'tests/selftest')]
import docs
from labkit.config import Config
from labkit.emulator import temporary

SKIP = shutil.ignore_patterns('.git', '.godot', '.phonelab', '__pycache__', 'reference')
MAIN, SCENE, IT = 'example/main.gd', 'example/main.tscn', 'example/text/it.po'
godot = next((a for a in sys.argv[1:] if a != '--phone'), '')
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
    ('a text outside a small screen inside the screen', [(MAIN, '\tshow_page("menu")\n\n', '\tshow_page("menu")\n\tvar map := SubViewport.new()\n\tmap.size = Vector2i(200, 200)\n\tvar text := Label.new()\n\ttext.text = "Small map"\n\ttext.position = Vector2(150, 50)\n\tmap.add_child(text)\n\tvar frame := SubViewportContainer.new()\n\tframe.position = Vector2(20, 1200)\n\tframe.add_child(map)\n\tadd_child(frame)\n\n')], 'text outside the screen: Small map'),
    ('a script error', [(MAIN, '\tshow_page("menu")\n\n', '\tshow_page("menu")\n\tvar nothing: Node = null\n\tnothing.show()\n\n')], 'SCRIPT ERROR'),
]


def panel(base, good):
    """Presses the buttons of the panel in a real editor, without its window and with its own settings."""
    game = base / 'panel'
    shutil.copytree(good, game, ignore=shutil.ignore_patterns('.phonelab'))
    driver = game / 'addons/driver'
    driver.mkdir()
    shutil.copy(HERE / 'tests/selftest/panel_driver.gd', driver)
    (driver / 'plugin.cfg').write_text('[plugin]\nname="driver"\ndescription=""\nauthor=""\nversion="1"\nscript="panel_driver.gd"\n', encoding='utf-8')
    change(game, 'project.godot', '"res://addons/phonelab/plugin.cfg"', '"res://addons/phonelab/plugin.cfg", "res://addons/driver/plugin.cfg"')
    config = game / 'phonelab.toml'
    config.write_text(config.read_text(encoding='utf-8').replace('["en", "it"]', '["en"]'), encoding='utf-8')
    for command in (['screens'], ['accept', 'pictures', 'work']):
        lab(game, *command)
    change(game, SCENE, 'Color(0.18, 0.22, 0.42, 1)', 'Color(0.42, 0.22, 0.18, 1)')
    home = base / 'home'
    home.mkdir()
    # on Windows the program with _console in its name is the one that writes its messages
    program = Config(game, godot).godot()
    r = subprocess.run([program, '--headless', '--editor', '--path', str(game)], capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=170,
        env=dict(os.environ, PYTHONIOENCODING='utf-8', APPDATA=str(home), XDG_CONFIG_HOME=str(home), XDG_DATA_HOME=str(home), HOME=str(home)))
    return r.stdout + r.stderr


WORLD = 'example/world.gd'
DEFECTS_3D = [
    ('a lamp without its shadows', [(WORLD, 'shadow_enabled = true', 'shadow_enabled = false')], 'picture 1080x2400_en_world.png'),
    ('many more objects', [(WORLD, 'BOXES := 5', 'BOXES := 200')], 'MORE GRAPHICS WORK'),
    ('a text outside the screen', [(WORLD, 'Vector2(40, 40)', 'Vector2(-60, 40)')], 'text outside the screen: Coins: 0'),
    ('a button for fingers outside the screen', [(WORLD, 'Vector2(60, 1300)', 'Vector2(-60, 1300)')], 'button outside the screen: Push'),
    ('an object that is gone', [(WORLD, '\t\tboxes.append(box)\n', '\t\tboxes.append(box)\n\t\tbox.visible = i != 3\n')], '3D object gone: Box3'),
    ('an object in the wrong place', [(WORLD, '- 2.0, 0.6,', '- 2.0, 1.4 if i == 1 else 0.6,')], '3D object moved: Box1'),
    ('a camera in the wrong place', [(WORLD, 'Vector3(0, 7, 9)', 'Vector3(3, 7, 9)')], 'nearly every 3D object moved'),
    ('no camera', [(WORLD, 'Vector3.ZERO)\n', 'Vector3.ZERO)\n\tcamera.queue_free()\n')], '3D world without a camera'),
    ('a text of the world cut by the edge', [(WORLD, 'Vector3(0, 1.0, -3)', 'Vector3(4.9, 1.0, -3)')], 'text outside the screen: EXIT'),
    ('a text of the world half behind an object', [(WORLD, 'Vector3(0, 1.0, -3)', 'Vector3(0.5, 0.7, -0.6)')], 'text partly hidden by an object: EXIT'),
    ('a text of the world without a character', [(WORLD, '"EXIT"', '"EXIT \U00013080"')], 'characters missing from the font'),
    ('a text of the world under one of the screen', [(WORLD, 'Vector2(40, 40)', 'Vector2(300, 560)')], 'texts overlap: EXIT <> Coins: 0'),
]
# a lot of work for the graphics card, and none for the processor
SLOW_MATERIAL = (WORLD, '\tvar material := StandardMaterial3D.new()\n\tmaterial.albedo_color = color\n', '''\tvar material := ShaderMaterial.new()
	material.shader = Shader.new()
	material.shader.code = """shader_type spatial;
void fragment() {
	float sum = 0.0;
	for (int i = 0; i < 400; i++) sum += sin(UV.x * float(i) + TIME);
	ALBEDO = vec3(fract(sum));
}"""
	material.set_meta("color", color)
''')


def in_3d(game):
    """Turns a copy of the example into a game in 3D."""
    shutil.copy(HERE / 'tests/selftest/world.gd', game / WORLD)
    (game / 'example/world.tscn').write_text('[gd_scene format=3]\n\n[ext_resource type="Script" path="res://example/world.gd" id="1"]\n\n'
        '[node name="World" type="Node3D"]\nscript = ExtResource("1")\n', encoding='utf-8')
    change(game, 'project.godot', 'res://example/main.tscn', 'res://example/world.tscn')
    (game / 'tests/phonelab/scenes.gd').write_text('extends "res://addons/phonelab/scenes.gd"\n\n\nfunc screens() -> Array:\n\treturn ["world"]\n\n\nfunc prepare(_screen: String) -> void:\n\tgame.turn(0.5)\n\tawait RenderingServer.frame_post_draw\n\tawait wait_for_node("Weather")\n\tawait play_then_stop(1.0)\n\n\n'
        'func animations() -> Array:\n\treturn ["look"]\n\n\nfunc state() -> Dictionary:\n\treturn {"coins": game.coins, "maps": game.maps, "pushed": game.pushed, "walked": game.walked}\n', encoding='utf-8')
    shutil.copy(HERE / 'tests/selftest/world_phone.py', game / 'tests/phonelab/phone_tests.py')
    config = game / 'phonelab.toml'
    config.write_text(config.read_text(encoding='utf-8').replace('["en", "it"]', '["en"]'), encoding='utf-8')


FULL = 'anchors_preset = 15\nanchor_right = 1.0\nanchor_bottom = 1.0\n'
SEVERAL_SCENES = {      # a game whose screens are scenes and hidden pages, to try the first list that init writes
    'project.godot': 'config_version=5\n\n[application]\n\nconfig/name="Several"\nrun/main_scene="res://main.tscn"\n\n'
        '[internationalization]\n\nlocale/translations=PackedStringArray("res://de.po", "res://en.po")\n',
    'en.po': 'msgid ""\nmsgstr ""\n"Language: en\\n"\n\nmsgid "SHOP"\nmsgstr "Shop"\n',
    'de.po': 'msgid ""\nmsgstr ""\n"Language: de\\n"\n\nmsgid "SHOP"\nmsgstr "Laden"\n',
    'main.gd': 'extends Control\n\n\nfunc _on_play() -> void:\n\tget_tree().change_scene_to_file("res://level.tscn")\n',
    'main.tscn': '[gd_scene format=3]\n\n[ext_resource type="Script" path="res://main.gd" id="1"]\n[ext_resource type="PackedScene" path="res://coin.tscn" id="2"]\n\n'
        '[node name="Main" type="Control"]\n' + FULL + 'script = ExtResource("1")\n\n'
        '[node name="Back" type="ColorRect" parent="."]\n' + FULL + '\n'
        '[node name="Menu" type="Control" parent="."]\n' + FULL + '\n[node name="Play" type="Button" parent="Menu"]\nposition = Vector2(20, 20)\ntext = "Play"\n\n'
        '[node name="GameOver" type="Control" parent="."]\nvisible = false\n' + FULL + '\n[node name="Text" type="Label" parent="GameOver"]\nposition = Vector2(20, 20)\ntext = "Game over"\n\n'
        '[node name="Hint" type="Label" parent="."]\nvisible = false\ntext = "not a page"\n\n'
        '[node name="Coin" parent="." instance=ExtResource("2")]\n',
    'shop.tscn': '[gd_scene format=3]\n\n[node name="Shop" type="Control"]\n' + FULL + '\n[node name="Title" type="Label" parent="."]\nposition = Vector2(20, 20)\ntext = "SHOP"\n',
    'arena.tscn': '[gd_scene format=3]\n\n[node name="Arena" type="Node3D"]\n\n[node name="Sun" type="DirectionalLight3D" parent="."]\n',
    'coin.tscn': '[gd_scene format=3]\n\n[node name="Coin" type="Node2D"]\n',
    'level.tscn': '[gd_scene format=3]\n\n[node name="Level" type="Node2D"]\n\n[node name="Lives" type="Label" parent="."]\nposition = Vector2(20, 20)\ntext = "3 lives"\n',
}


def first_list(base):
    game = base / 'several'
    game.mkdir()
    for name, text in SEVERAL_SCENES.items():
        (game / name).write_text(text, encoding='utf-8')
    shutil.copytree(HERE / 'addons', game / 'addons', ignore=SKIP)
    _, said = lab(game, 'init')
    code, out = lab(game, 'screens')
    return said, code, out, sorted(p.name for p in (game / '.phonelab/screens/pictures').glob('*.png'))


def landscape(base):
    """In landscape, and turned both ways: the button in the corner is under the camera only one way."""
    game = base / 'landscape'
    shutil.copytree(HERE, game, ignore=SKIP)
    in_3d(game)
    change(game, 'project.godot', 'orientation=1', 'orientation=4')
    change(game, 'project.godot', 'viewport_width=720', 'viewport_width=1280')
    change(game, 'project.godot', 'viewport_height=1280', 'viewport_height=720')
    change(game, WORLD, 'Vector2(60, 1300)', 'Vector2(60, 400)')
    config = game / 'phonelab.toml'
    config.write_text(config.read_text(encoding='utf-8').replace('[phone]', '[[format]]\nname = "1080x2400"\nwidth = 1080\nheight = 2400\n\n[phone]\ncameras = ["left"]'), encoding='utf-8')
    code, out = lab(game, 'phone', '--only', 'screens')
    found = re.findall(r'(?:text|button) under the camera: II  \(.*; phone 1080x2400 with the camera left and turned the other way\)', out)
    expect('a button under the camera only when the phone is turned the other way', code == 1 and len(found) == 2 and 'DEFECTS: 2' in out and 'ERRORS' not in out.split('THERE ARE PROBLEMS')[-1], out)
    shutil.copytree(game / '.phonelab/phone', HERE / '.phonelab/selftest-landscape', dirs_exist_ok=True)


def on_the_phone(base):
    try:
        world = base / 'world'
        shutil.copytree(HERE, world, ignore=SKIP)
        in_3d(world)
        # the button in the corner is under the camera on purpose: these two must be found, and nothing else
        under = ['button under the camera|II', 'text under the camera|II']
        reference = world / 'tests/phonelab/reference'
        reference.mkdir(parents=True, exist_ok=True)
        (reference / 'known_defects.txt').write_text('\n'.join(under) + '\n', encoding='utf-8')
        old = temporary(Config(world), 0)      # as if a run had been interrupted
        old.mkdir(parents=True, exist_ok=True)
        code, out = lab(world, 'phone')
        expect('a 3D world on the simulated phone', code == 0, out)
        expect('a button under the camera', 'Known defects still there: 2' in out, out)
        left = list(old.parent.glob(old.name[:-1] + '*'))
        expect('the simulated phone leaves no temporary files', not left, str(left))
        shutil.copytree(world / '.phonelab/phone', HERE / '.phonelab/selftest-phone', dirs_exist_ok=True)
        landscape(base)
        return 1 if failed else 0
    finally:
        remove(base)


def remove(folder, seconds=30):
    """The emulator keeps its log open for about 20 seconds after it is off."""
    end = time.time() + seconds
    while folder.exists() and time.time() < end:
        shutil.rmtree(folder, ignore_errors=True)
        time.sleep(1 if folder.exists() else 0)


def main():
    print('The documentation:')
    found = docs.problems()
    expect('the same in %d languages' % len(docs.LANGUAGES), not found, '\n'.join(found))
    expect('the licence is also in the add-on', (HERE / 'LICENSE').read_text(encoding='utf-8') == (HERE / 'addons/phonelab/LICENSE').read_text(encoding='utf-8'), '')
    base = Path(tempfile.mkdtemp(prefix='phonelab-selftest-'))
    if '--phone' in sys.argv:
        return on_the_phone(base)
    try:
        good = base / 'good'
        shutil.copytree(HERE, good, ignore=SKIP)
        # one format is enough here, and it makes the test quick
        (good / 'phonelab.toml').write_text('languages = ["en", "it"]\n[[format]]\nname = "1080x2400"\nwidth = 1080\nheight = 2400\n[desktop]\njobs = 2\n', encoding='utf-8')
        world = base / 'world'
        shutil.copytree(good, world)
        in_3d(world)

        def healthy(game):
            lab(game, 'screens')
            lab(game, 'accept', 'pictures', 'work')
            return lab(game, 'screens', '--strict')

        def broken(source, i, changes):
            bad = base / ('%s_bad%d' % (source.name, i))
            shutil.copytree(source, bad, ignore=shutil.ignore_patterns('.phonelab'))
            for c in changes:
                change(bad, *c)
            return lab(bad, 'screens', '--strict')

        with ThreadPoolExecutor(max(2, (os.cpu_count() or 4) // 3)) as pool:
            print('The healthy games:')
            for name, (code, out) in zip(('in 2D', 'in 3D'), pool.map(healthy, (good, world))):
                expect('no false alarms ' + name, code == 0 and 'ALL OK' in out, out)
            shutil.copytree(good, base / 'same')
            editor = pool.submit(panel, base, good)
            several = pool.submit(first_list, base)
            for title, source, defects in (('Broken on purpose:', good, DEFECTS), ('Broken on purpose, in 3D:', world, DEFECTS_3D)):
                print(title)
                runs = [pool.submit(broken, source, i, d[1]) for i, d in enumerate(defects)]
                for (name, _, wanted), run in zip(defects, runs):
                    code, out = run.result()
                    expect(name, code == 1 and wanted in out, out)
            print('The first list of screens:')
            said, code, out, pictures = several.result()
            expect('finds scenes and hidden pages, and nothing else', 'Screens found: 4 (main, game_over, level, shop)' in said, said)
            expect('names the places in 3D that nothing opens', 'Places in 3D that you can add to the list: arena.tscn' in said, said)
            expect('finds the languages', 'Languages found: en, de' in said, said)
            expect('works as it is', code == 0 and len(pictures) == 4 * 4 * 2, out)
            print('Temporary files of a simulated phone:')
            mine, other = (base / 'temporary' / name for name in ('phonelab-emulator-5598-0', 'phonelab-emulator-5600-0'))
            for folder in (mine, other):
                folder.mkdir(parents=True)
                (folder / 'big.qcow2').write_bytes(b'x')
            (base / 'several/phonelab.local.toml').write_text('[phone]\nport = 5598\ntemporary = "../temporary"\n', encoding='utf-8')
            with socket.socket() as phone:      # something answers on the port: the phone is on
                phone.bind(('127.0.0.1', 5598))
                phone.listen()
                lab(base / 'several', 'tidy')
                expect('stay while it is on', mine.exists(), '')
            lab(base / 'several', 'tidy')
            expect('are deleted when it is off, and only its own', not mine.exists() and other.exists(), '')
            print('The panel in the editor:')
            out = editor.result()
            for line in re.findall(r'^PANEL (?:ok|FAILED) .+', out, re.M):
                expect(line.split(' ', 2)[2].strip(), line.startswith('PANEL ok'), out)
            expect('all the buttons were tried', 'PANEL END' in out and 'SCRIPT ERROR' not in out, out)
        print('Smoothness:')      # alone, because it measures time
        code, out = lab(good, 'frames', '--against', '../same')
        expect('the same game is not slower than itself', code == 0, out)
        slow = base / 'slow'
        shutil.copytree(good, slow, ignore=shutil.ignore_patterns('.phonelab'))
        change(slow, MAIN, '\ttime_left -= delta\n', '\ttime_left -= delta\n\tOS.delay_msec(3)\n')
        code, out = lab(slow, 'frames', '--against', '../good')
        expect('3 ms more in each frame', code == 1 and 'SLOWER FRAMES' in out and 'ms of processor' in out, out)
        heavy = base / 'heavy'
        shutil.copytree(world, heavy, ignore=shutil.ignore_patterns('.phonelab'))
        change(heavy, *SLOW_MATERIAL)
        code, out = lab(heavy, 'frames', '--against', '../world')
        expect('a material in 3D that is slow for the graphics card', code == 1 and re.search('SLOWER FRAMES.*ms of graphics card', out), out)
    finally:
        shutil.rmtree(base, ignore_errors=True)
    print('\nALL OK' if not failed else '\nFAILED: %d' % failed)
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
