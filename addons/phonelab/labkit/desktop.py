"""The tests that run on the PC: layout, pictures, graphics work and time for each frame."""
import json, os, re, shutil, statistics, subprocess, sys, time
from pathlib import Path
from . import copies, images
from .config import WINDOWS, Stop

# a small window: the game is drawn in a viewport of its own, as large as the phone
WINDOW = ['--fixed-fps', '60', '--disable-vsync', '--audio-driver', 'Dummy', '--resolution', '240x135', '--position', '40,60']
NOISE = re.compile(r'resources still in use|ObjectDB|RID allocations|leaked at exit|were leaked|PagedAllocator')


def errors_in(log):
    """The errors Godot wrote, each with the line of the game it comes from."""
    lines, found = log.splitlines(), []
    for i, line in enumerate(lines):
        if re.match(r'(SCRIPT ERROR|ERROR|USER ERROR|USER SCRIPT ERROR|Parse Error|PHONELAB)', line) and not NOISE.search(line):
            place = next((m.group(1) for m in (re.search(r'\((res://[^)]+)\)', x) for x in lines[i + 1:i + 6]) if m), '')
            found.append(line + (' in ' + place if place else ''))
    return list(dict.fromkeys(found))


def private_env(folder):
    """The game started here gets an empty save folder of its own: the real saved games are never touched."""
    data = folder / 'phonelab-userdata'
    data.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ)
    env.update(XDG_DATA_HOME=str(data), XDG_CONFIG_HOME=str(data), XDG_CACHE_HOME=str(data))
    if WINDOWS:
        env['APPDATA'] = str(data)
    else:
        env['HOME'] = str(data)
    return env


def import_project(config, folder):
    """Godot has to import the files of the game once, and again when they change."""
    r = subprocess.run([config.godot(), '--headless', '--path', str(folder), '--import'], capture_output=True, timeout=1800)
    if not (Path(folder) / '.godot').exists():
        raise Stop('Godot could not import the project:\n' + (r.stdout + r.stderr).decode(errors='replace')[-2000:])


class Job:
    def __init__(self, config, folder, name, options, project, **work):
        self.name, self.folder, self.project = name, folder / 'jobs' / name, project
        shutil.rmtree(self.folder, ignore_errors=True)
        self.folder.mkdir(parents=True)
        self.result_file, self.log = self.folder / 'result.json', folder / 'log' / (name + '.txt')
        self.log.parent.mkdir(parents=True, exist_ok=True)
        work.update(scenes=config.scenes, result=self.result_file.as_posix())
        (self.folder / 'job.json').write_text(json.dumps(work), encoding='utf-8')
        self.command = [config.godot(), *options, '--path', str(project), '-s', 'res://addons/phonelab/runner.gd']

    def start(self):
        env = private_env(self.folder)
        env['PHONELAB_JOB'] = (self.folder / 'job.json').as_posix()
        self.output = open(self.log, 'wb')
        self.process = subprocess.Popen(self.command, env=env, stdout=self.output, stderr=subprocess.STDOUT)
        self.since = time.time()

    def finish(self, report, late=0):
        """Returns what the job found, or None if it did not get to the end."""
        self.output.close()
        log = re.sub(r'\x1b\[[0-9;]*m', '', self.log.read_text(encoding='utf-8', errors='replace'))
        problems = errors_in(log)
        for problem in problems[:6]:
            report.check('[%s] %s' % (self.name, problem), False)
        if self.result_file.exists():
            return json.loads(self.result_file.read_text(encoding='utf-8'))
        if late:
            opened = re.findall(r'(?m)^Opening: (.*?)\r?$', log)
            report.check('[%s] did not finish in %d seconds%s' % (self.name, late, ': it was at "%s"' % opened[-1] if opened else ''), False)
        elif not problems:
            report.check('[%s] the game stopped before the end (code %s), see log/%s.txt' % (self.name, self.process.returncode, self.name), False)
        return None


def run_all(jobs, together, timeout, report):
    waiting, running, done = list(jobs), [], {}
    while waiting or running:
        while waiting and len(running) < together:
            job = waiting.pop(0)
            job.start()
            running.append(job)
        time.sleep(.1)
        for job in list(running):
            late = time.time() - job.since > timeout
            if job.process.poll() is None and not late:
                continue
            if job.process.poll() is None:
                job.process.kill()
                job.process.wait()
            running.remove(job)
            done[job.name] = job.finish(report, timeout if late else 0)
            print('  %d of %d' % (len(done), len(jobs)), end='\r' if sys.stdout.isatty() else '\n', flush=True)
    return done


def screens(config, report, folder, only, skip_import=False):
    """Every screen, in every format and language: positions first (no window), then pictures and graphics work."""
    config.need_scenes()
    pictures = folder / 'pictures'
    pictures.mkdir(parents=True, exist_ok=True)
    if not skip_import:
        print('Importing the project...', flush=True)
        import_project(config, config.project)
    d, jobs = config.desktop, []
    common = {'only': only, 'out': pictures.as_posix(), 'picture_scale': d['picture_scale'], 'what': 'screens'}
    for f in config.formats:
        size = {'format': f['name'], 'width': f['width'], 'height': f['height']}
        for language in config.languages:
            jobs.append(Job(config, folder, 'layout_%s_%s' % (f['name'], language), ['--headless', '--fixed-fps', '60'], config.project,
                languages=[language], pictures=False, objects=not jobs, **size, **common))      # one format and one language are enough for the 3D objects
            jobs.append(Job(config, folder, 'pictures_%s_%s' % (f['name'], language),
                ['--rendering-method', config.renderer, *WINDOW], config.project,
                languages=[language], pictures=True, objects=False, **size, **common))
    together = d['jobs'] or max(2, min(8, (os.cpu_count() or 4) - 2))
    print('Checking the screens: %d runs of the game, %d at a time...' % (len(jobs), together), flush=True)
    done = run_all(jobs, together, d['timeout'], report)
    work, objects, looked, drawn = {}, {}, 0, []
    for job in jobs:
        result = done[job.name]
        if result is None:
            continue
        for x in result['defects']:
            report.defect(job.name.split('_')[1], x['language'], x['kind'], x['what'], x['screen'])
        work.update(result['work'])
        objects.update(result['objects'])
        if job.name.startswith('layout'):
            looked += len(result['pictures'])
            report.checks += len(result['pictures'])
            continue
        drawn += result['pictures']
    if not looked and not report.errors:
        report.check('there is at least one screen to check (screens() in %s, or --only)' % config.scenes_file.name, False)
    report.notes.append('Screens checked: %d. Pictures compared: %d.' % (looked, len(work)))
    compare_objects(config, report, objects)
    compare_work(config, report, work)
    for name in drawn:
        images.compare(report, name, pictures / name, config.reference / 'desktop' / name, folder, d['color_tolerance'], d['changed_part'])


def compare_objects(config, report, objects):
    """Which objects of the 3D world are gone, are new or have moved on the screen. An object that is in many screens takes one line."""
    file = config.reference / 'objects.json'
    old = json.loads(file.read_text(encoding='utf-8')) if file.exists() else {}
    far = config.desktop['moved_object'] * 100
    missing, found = 0, {}

    def add(what, screen, path='', by=0):
        # models made elsewhere bring long paths with them: the beginning is enough to find the object
        parts = path.split('/')
        name = path if len(parts) < 7 else '/'.join(parts[:4] + ['...'])
        line = found.setdefault((what, name), {'screens': [], 'parts': set(), 'by': 0})
        line['screens'] += [screen] if screen not in line['screens'] else []
        line['parts'].add(path)
        line['by'] = max(line['by'], by)

    for key, now in objects.items():
        screen = key.split('|')[2]
        report.checks += len(now)
        if key not in old:
            if now:
                missing += 1
                report.accept['objects'][key] = now
            continue
        before = old[key]
        gone, new = [x for x in before if x not in now], [x for x in now if x not in before]
        moved = {name: max(abs(a - b) for a, b in zip(before[name], now[name])) for name in now if name in before}
        moved = {name: by for name, by in moved.items() if by > far}
        if gone or new or moved:
            report.accept['objects'][key] = now
        if before and not now:
            add('every 3D object is gone', screen)
        elif len(moved) > 3 and len(moved) > .7 * (len(now) - len(new)):      # then the others only came in or went out of the screen
            add('nearly every 3D object moved: is the camera where it was?', screen)
        else:
            for what, names in (('3D object gone: ', gone), ('new 3D object: ', new), ('3D object moved: ', moved)):
                for name in names:
                    add(what, screen, name, moved.get(name, 0))
    lines = [what + name + (' (%d parts)' % len(x['parts']) if len(x['parts']) > 1 else '') + (', by %.0f%% of the screen' % x['by'] if x['by'] else '')
        + '  (screen %s)' % ', '.join(x['screens']) for (what, name), x in sorted(found.items(), key=lambda x: (x[0][0].startswith(('new', '3D')), -x[1]['by']))]
    report.changes += lines[:10] + (['... and %d more 3D objects' % (len(lines) - 10)] if len(lines) > 10 else [])
    if missing:
        report.changes.append('3D objects without a reference: %d screens' % missing)


def compare_work(config, report, work):
    """How much each screen asks of the graphics card. It does not depend on the PC, unlike frames per second."""
    file = config.reference / 'work.json'
    old = json.loads(file.read_text(encoding='utf-8')) if file.exists() else {}
    names, margins = ('draw calls', 'shapes', 'nodes redrawn each frame'), (15, 300, 8)     # small increases do not count
    grown, missing = [], 0
    for key, now in work.items():
        report.checks += 1
        if key not in old:
            missing += 1
            report.accept['work'][key] = now
            continue
        more = ['%s from %d to %d' % (n, a, b) for n, a, b, m in zip(names, old[key], now, margins) if b > a * config.desktop['work_growth'] and b - a > m]
        if more:
            report.accept['work'][key] = now
            grown.append((max(b / max(1, a) for a, b in zip(old[key], now)), 'MORE GRAPHICS WORK in %s: %s' % (key.replace('|', ' '), ', '.join(more))))
    report.changes += [text for _, text in sorted(grown, reverse=True)[:8]]
    if missing:
        report.changes.append('graphics work without a reference: %d screens' % missing)


# ---------------------------------------------------------------- time for each frame
def frames(config, report, folder, only, against, skip_import=False):
    """This version and an older one, in turns on this same PC: the milliseconds alone say nothing, the comparison does."""
    config.need_scenes()
    against = against or config.frames['against']
    if not against:
        raise Stop('say which older version to compare with: --against v1.2 (a git tag, branch or commit) or --against ../old-copy (a folder)')
    old_folder = config.results / 'copies' / 'old'
    print('Preparing the older version (%s)...' % against, flush=True)
    copies.old_version(config, against, old_folder)
    for project in [old_folder] if skip_import else [config.project, old_folder]:
        import_project(config, project)
    # the processor alone, without a window; then the graphics card, which has to draw for real
    ways = {'processor': ['--headless', '--fixed-fps', '60'], 'graphics card': WINDOW + ['--rendering-method', config.renderer]}
    best = {way: {'now': {}, 'old': {}} for way in ways}
    f = config.formats[0]
    slow = []
    for turn in range(1, 7):
        print('  turn %d' % turn, flush=True)
        for version, project in (('now', config.project), ('old', old_folder)):
            for way, options in ways.items():
                job = Job(config, folder, 'frames_%s_%s_%d' % (way.split()[0], version, turn), options, project, what='frames', format=f['name'],
                    width=f['width'], height=f['height'], languages=config.languages[:1], only=only, pictures=False, graphics=way != 'processor')
                result = run_all([job], 1, config.desktop['timeout'], report)[job.name]
                if result is None or report.errors:
                    return
                for name, times in result['frames'].items():
                    # of every frame, the quickest turn: what other programs slowed down goes away
                    before = best[way][version].get(name)
                    best[way][version][name] = [min(a, b) for a, b in zip(before, times)] if before else times
        slow = [line for way in ways for line in slower(config, best[way], way)]
        if turn >= 3 and not slow:      # if it looks slower, more turns to be sure
            break
    names = list(best['processor']['now'])
    if not names:
        report.check('there is at least one animation to measure (animations() in %s, or --only)' % config.scenes_file.name, False)
        return
    report.checks += 2 * len(names)
    report.errors += slow
    for name in names:
        if name not in best['processor']['old']:
            report.notes.append('Animation "%s" is not in %s: not compared.' % (name, against))
            continue
        for way in ways:
            a, b = (statistics.median(best[way][v][name]) / 1000 for v in ('old', 'now'))
            if b:
                report.notes.append('%s: usual frame %.2f ms of %s, it was %.2f ms in %s.' % (name, b, way, a, against))
            else:
                report.notes.append('%s: this computer does not say how long the %s takes.' % (name, way))


def slower(config, best, way):
    """The graphics card is quicker than the one of a phone, so for it a smaller difference in milliseconds counts too."""
    usual, worst = (.3, 2) if way == 'processor' else (.1, 1)
    out = []
    for name in best['now']:
        if name not in best['old']:
            continue
        old, now = best['old'][name], best['now'][name]
        (ma, xa), (mb, xb) = ((statistics.median(t) / 1000, max(t) / 1000) for t in (old, now))
        if mb > ma * config.frames['median_growth'] and mb - ma > usual:
            out.append('SLOWER FRAMES in "%s": the usual frame goes from %.2f to %.2f ms of %s' % (name, ma, mb, way))
        if xb > xa * config.frames['worst_growth'] and xb - xa > worst:
            out.append('A NEW STUTTER in "%s": the worst frame goes from %.1f to %.1f ms of %s' % (name, xa, xb, way))
    return out
