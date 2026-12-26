"""Reads the files of a game to write the first list of its screens, without running it.
A guess: whole scenes and hidden pages can be seen from outside, the difficult cases (a lost game, a full inventory) cannot."""
import json, re

SKIP = {'addons', 'tests', 'test', 'build', 'android'}
BACKGROUNDS = {'ColorRect', 'TextureRect', 'Panel', 'NinePatchRect'}


class Scene:
    """What is needed of a .tscn file: its nodes, as (path, type, properties, scene it is an instance of)."""

    def __init__(self, project, path):
        text = (project / path).read_text(encoding='utf-8', errors='replace')
        self.uid = (re.search(r'^\[gd_scene[^\n]*\buid="([^"]+)"', text) or [None, ''])[1]
        files = {}
        for line in re.findall(r'(?m)^\[ext_resource ([^\n]*)\]', text):
            a = dict(re.findall(r'(\w+)="([^"]*)"', line))
            files[a.get('id')] = a.get('path', '').removeprefix('res://')
        self.nodes = []
        for head, body in re.findall(r'(?ms)^\[node ([^\n]*)\]\n(.*?)(?=^\[|\Z)', text):
            a = dict(re.findall(r'(\w+)="([^"]*)"', head))
            instance = re.search(r'instance=ExtResource\("([^"]+)"\)', head)
            parent = a.get('parent')
            place = '' if parent is None else a['name'] if parent == '.' else parent + '/' + a['name']
            self.nodes.append((place, a.get('type', ''), dict(re.findall(r'(?m)^([\w/]+) = (.*)$', body)), files.get(instance[1], '') if instance else ''))


class Finder:
    def __init__(self, project):
        self.project = project
        self.settings = (project / 'project.godot').read_text(encoding='utf-8')
        self.scenes, self.code = {}, ''
        self._read(project)
        self.by_uid = {s.uid: path for path, s in self.scenes.items() if s.uid}

    def _read(self, folder):
        for p in sorted(folder.iterdir()):
            if p.is_dir():
                if not p.name.startswith('.') and p.name not in SKIP and not (p / '.gdignore').exists():
                    self._read(p)
            elif p.suffix == '.tscn':
                path = p.relative_to(self.project).as_posix()
                self.scenes[path] = Scene(self.project, path)
            elif p.suffix in ('.gd', '.cs'):
                self.code += p.read_text(encoding='utf-8', errors='replace') + '\n'

    def _path(self, name):
        return self.by_uid.get(name, name.removeprefix('res://'))

    def _whole(self, node, depth=0):
        """The type and properties of a node, with those of the scene it is an instance of."""
        _, kind, properties, instance = node
        base = self.scenes.get(instance)
        if base and base.nodes and depth < 8:
            base_kind, base_properties = self._whole(base.nodes[0], depth + 1)
            return kind or base_kind, {**base_properties, **properties}
        return kind, properties

    def _fills_the_screen(self, node):
        _, p = self._whole(node)
        return p.get('anchors_preset') == '15' or (p.get('anchor_right') == '1.0' and p.get('anchor_bottom') == '1.0')

    def _hidden(self, node):
        return self._whole(node)[1].get('visible') == 'false'

    def pages(self, path):
        """The hidden pages of a scene: (page, the pages to hide to see it)."""
        nodes = self.scenes[path].nodes
        if not nodes:
            return []
        layers = {n[0] for n in nodes if n[0] and '/' not in n[0] and self._whole(n)[0] == 'CanvasLayer'}
        parent = lambda n: n[0].rpartition('/')[0]
        out = []
        for node in nodes[1:]:
            if not self._hidden(node) or parent(node) not in {'', *layers}:
                continue
            if node[0] in layers:
                out.append((node[0], []))
            elif self._fills_the_screen(node):
                others = [n[0] for n in nodes[1:] if parent(n) == parent(node) and self._fills_the_screen(n) and not self._hidden(n)
                    and (n[3] or any(m[0].startswith(n[0] + '/') for m in nodes)) and self._whole(n)[0] not in BACKGROUNDS]
                out.append((node[0], others))
        return out

    def screens(self):
        """A list of (name, how to get there in GDScript). The main scene is the first."""
        found = re.search(r'(?m)^run/main_scene="(.*)"', self.settings)
        main = self._path(found[1]) if found else ''
        opened = {self._path(x) for x in re.findall(r'change_scene_to_(?:file|packed)\(\s*(?:(?:pre)?load\(\s*)?"([^"]+)"', self.code)}
        inside = {n[3] for s in self.scenes.values() for n in s.nodes if n[3]}
        paths = [main] if main in self.scenes else []
        paths += [p for p, s in self.scenes.items() if p != main and s.nodes and (p in opened or (p not in inside and self._fills_the_screen(s.nodes[0])))]
        out, names = [], set()

        def add(name, longer, steps):
            name, longer = (re.sub(r'[^a-z0-9_-]+', '_', re.sub(r'(?<=[a-z0-9])(?=[A-Z])', '_', x).lower()).strip('_') or 'screen' for x in (name, longer))
            name = longer if name in names else name
            while name in names:
                name += '_2'
            names.add(name)
            out.append((name, steps))

        for path in paths:
            stem = path.rpartition('/')[2].removesuffix('.tscn')
            go = [] if path == main else ['await open_scene(%s)' % json.dumps('res://' + path, ensure_ascii=False)]
            add(stem, path.removesuffix('.tscn').replace('/', '_'), go)
            for page, others in self.pages(path):
                add(page.rpartition('/')[2], stem + '_' + page.replace('/', '_'),
                    go + ['open_page(%s%s)' % (json.dumps(page, ensure_ascii=False), ', ' + json.dumps(others, ensure_ascii=False) if others else '')])
        self.places = [p for p, s in self.scenes.items() if p not in paths and p not in inside and s.nodes and any(n[1] in ('WorldEnvironment', 'DirectionalLight3D') for n in s.nodes)]
        return out or [('start', [])]

    def languages(self):
        """The languages of the translations in the settings of the project."""
        found = re.search(r'(?m)^locale/translations=PackedStringArray\((.*)\)', self.settings)
        out = []
        for path in re.findall(r'"res://([^"]+)"', found[1] if found else ''):
            file, code = self.project / path, None
            if file.suffix == '.translation':      # imported from a .csv: texts.en.translation
                code = path.split('.')[-2]
            elif file.exists():
                code = (re.search(r'"Language: *([\w-]+)|^locale = "(\w+)"', file.read_text(encoding='utf-8', errors='replace'), re.M) or [None, None, None])
                code = code[1] or code[2]
            if code and code not in out:
                out.append(code)
        found = re.search(r'(?m)^locale/fallback="(\w+)"', self.settings)
        first = found[1] if found else 'en'
        return sorted(out, key=lambda x: x != first) or [first]


def scenes_file(screens, places=()):
    names = json.dumps([name for name, _ in screens], ensure_ascii=False)
    if len(names) > 85:
        names = '[\n%s\t]' % ''.join('\t\t%s,\n' % json.dumps(name) for name, _ in screens)
    cases = ''.join('\t\t"%s":\n%s' % (name, ''.join('\t\t\t%s\n' % step for step in steps) or '\t\t\tpass  # the main scene, as it opens\n') for name, steps in screens)
    hint = ''.join('##   res://%s\n' % p for p in places)
    hint = hint and '##\n## These look like places of the game in 3D, but maybe the game has to prepare something before it\n## opens them. Get there as the game does, for example by pressing its button in prepare():\n' + hint
    return '''extends "res://addons/phonelab/scenes.gd"
## The screens and animations of this game, for Godot Phone Lab. See docs/scenes.md in its repository.
## This first list was made by reading the project. Take away what is not a screen, and add the
## difficult cases, which nobody can guess: the longest name, the highest score, a full inventory.
%s

func screens() -> Array:
	return %s


func prepare(screen: String) -> void:
	match screen:
%s

## What the phone tests can read about the game.
func state() -> Dictionary:
	return {}
''' % (hint, names, cases)
