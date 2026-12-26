"""Copies of the game to work on: your project is only read, never changed."""
import fnmatch, io, os, shutil, subprocess, tarfile
from pathlib import Path
from .config import Stop

ALWAYS_OUT = ['.git', '.phonelab', 'android/build/build', 'android/build/.gradle', '__pycache__']


def mirror(source, target, out=(), keep=()):
    """Makes target equal to source, copying only what changed. Paths in out are skipped, paths in keep are left alone in target."""
    source, target = Path(source), Path(target)
    if target.resolve() == source.resolve() or source.resolve().is_relative_to(target.resolve()):
        raise Stop('refusing to copy %s over itself' % source)
    skip = lambda rel: any(fnmatch.fnmatch(rel, p) or rel.split('/')[-1] == p for p in [*ALWAYS_OUT, *out])
    seen = set()
    for folder, folders, files in os.walk(source):
        base = Path(folder).relative_to(source).as_posix()
        rel = lambda name: name if base == '.' else base + '/' + name
        folders[:] = [d for d in folders if not skip(rel(d)) and (Path(folder) / d).resolve() != target.resolve()]
        for d in folders:
            seen.add(rel(d))
            (target / rel(d)).mkdir(parents=True, exist_ok=True)
        target.mkdir(parents=True, exist_ok=True)
        for name in files:
            if skip(rel(name)):
                continue
            seen.add(rel(name))
            a, b = Path(folder) / name, target / rel(name)
            if b.exists():
                x, y = a.stat(), b.stat()
                if x.st_size == y.st_size and abs(x.st_mtime - y.st_mtime) < 1:
                    continue
            shutil.copy2(a, b)
    for folder, folders, files in os.walk(target, topdown=True):
        base = Path(folder).relative_to(target).as_posix()
        rel = lambda name: name if base == '.' else base + '/' + name
        for d in list(folders):
            if any(fnmatch.fnmatch(rel(d), p) for p in [*keep, *ALWAYS_OUT]):
                folders.remove(d)
            elif rel(d) not in seen:
                shutil.rmtree(Path(folder) / d)
                folders.remove(d)
        for name in files:
            if rel(name) not in seen and not any(fnmatch.fnmatch(rel(name), p) for p in keep):
                (Path(folder) / name).unlink()


def git(config, *command):
    r = subprocess.run(['git', '-C', str(config.project), *command], capture_output=True)
    return r.stdout if r.returncode == 0 else None


def old_version(config, against, target):
    """An older version of the game, from a folder or from git, with today's Phone Lab and today's list of screens."""
    folder = (config.project / against).resolve()
    if (folder / 'project.godot').exists():
        mirror(folder, target, ['.godot'], keep=['.godot'])
    else:
        top = git(config, 'rev-parse', '--show-prefix')
        data = git(config, 'archive', '--format=tar', '%s:%s' % (against, top.decode().strip())) if top is not None else None
        if data is None:
            raise Stop('"%s" is neither a folder with a Godot project nor a version known to git' % against)
        fresh = target.with_name(target.name + '-git')
        shutil.rmtree(fresh, ignore_errors=True)
        with tarfile.open(fileobj=io.BytesIO(data)) as archive:
            archive.extractall(fresh, filter='data')
        mirror(fresh, target, keep=['.godot'])
        shutil.rmtree(fresh, ignore_errors=True)
        if not (target / 'project.godot').exists():
            raise Stop('there is no project.godot in version "%s"' % against)
    shutil.rmtree(target / 'addons/phonelab', ignore_errors=True)
    shutil.copytree(config.project / 'addons/phonelab', target / 'addons/phonelab', ignore=shutil.ignore_patterns('__pycache__'))
    tests = config.scenes_file.parent
    if tests == config.project:      # the list of screens is not in a folder of its own
        shutil.copy2(config.scenes_file, target / config.scenes_file.name)
    else:
        shutil.copytree(tests, target / tests.relative_to(config.project), ignore=shutil.ignore_patterns('__pycache__', 'reference'), dirs_exist_ok=True)
