"""The test copy of the game for the simulated phone: a debug build, made from a copy of the project."""
import fnmatch, hashlib, os, re, shutil, subprocess, zipfile
from . import copies
from .config import WINDOWS, Stop


def preset_block(text, name):
    """Where the wanted preset starts and ends in export_presets.cfg, options included."""
    for m in re.finditer(r'(?m)^\[preset\.(\d+)\]$', text):
        after = re.search(r'(?m)^\[preset\.(?!%s\b)\d+\]$' % m.group(1), text[m.end():])
        end = m.end() + after.start() if after else len(text)
        if re.search(r'(?m)^name="%s"$' % re.escape(name), text[m.start():end]):
            return m.start(), end
    raise Stop('export_presets.cfg has no preset called "%s": create it in Godot (Project > Export > Android), or set preset under [phone]' % name)


def package(config):
    file = config.project / 'export_presets.cfg'
    if not file.exists():
        raise Stop('export_presets.cfg is missing: create an Android preset in Godot (Project > Export)')
    text = file.read_text(encoding='utf-8')
    start, end = preset_block(text, config.phone['preset'])
    found = re.search(r'(?m)^package/unique_name="([^"]*)"', text[start:end])
    if not found or '$' in found.group(1):
        raise Stop('write the full package name (package/unique_name) in the preset "%s"' % config.phone['preset'])
    return found.group(1)


def set_option(block, key, value):
    line = '%s=%s' % (key, value)
    if re.search(r'(?m)^%s=' % re.escape(key), block):
        return re.sub(r'(?m)^%s=.*$' % re.escape(key), lambda m: line, block)
    return block.rstrip('\n') + '\n' + line + '\n\n'


def prepare(config, folder):
    """Changes the COPY: adds the helper, builds for the processor of the simulated phone, applies [[phone.replace]]."""
    file = folder / 'project.godot'
    text = file.read_text(encoding='utf-8')
    agent = 'PhoneLabAgent="*res://addons/phonelab/agent.gd"'
    if '[autoload]' in text:
        text = text.replace('[autoload]', '[autoload]\n\n' + agent, 1)
    else:
        text += '\n[autoload]\n\n' + agent + '\n'
    text += '\n[phonelab]\n\nscenes="%s"\n' % config.scenes
    file.write_text(text, encoding='utf-8', newline='\n')

    file = folder / 'export_presets.cfg'
    text = file.read_text(encoding='utf-8')
    start, end = preset_block(text, config.phone['preset'])
    block = text[start:end]
    for abi in ('armeabi-v7a', 'arm64-v8a', 'x86', 'x86_64'):
        block = set_option(block, 'architectures/' + abi, 'true' if abi == config.abi() else 'false')
    block = set_option(block, 'gradle_build/export_format', '0')      # an .apk, not an .aab
    if config.phone['forbidden']:      # compressed scripts would hide the forbidden texts from check_forbidden
        block = re.sub(r'(?m)^script_export_mode=.*$', 'script_export_mode=0', block)
    # the tests are usually kept out of the game: here they are needed
    needed = ['addons/phonelab/agent.gd', 'addons/phonelab/layout.gd', 'addons/phonelab/scenes.gd', config.scenes.removeprefix('res://')]
    found = re.search(r'(?m)^exclude_filter="(.*)"', block)
    if found:
        left = [p for p in (x.strip() for x in found.group(1).split(',')) if p and not any(fnmatch.fnmatch(n, p) for n in needed)]
        block = block.replace(found.group(0), 'exclude_filter="%s"' % ', '.join(left), 1)
    text = text[:start] + block + text[end:]
    file.write_text(text, encoding='utf-8', newline='\n')

    for change in config.phone['replace']:
        file = folder / change['file']
        text = file.read_text(encoding='utf-8') if file.exists() else ''
        text, times = re.subn(change['find'], change['with'], text, flags=re.M)
        if not times:
            raise Stop('[[phone.replace]]: "%s" was not found in %s' % (change['find'], change['file']))
        file.write_text(text, encoding='utf-8', newline='\n')


def fingerprint(folder):
    """Changes when a file of the game changes: an old version is built only once."""
    total = hashlib.sha256()
    for base, folders, files in os.walk(folder):
        folders[:] = sorted(d for d in folders if d not in ('.godot', 'build', '.gradle'))
        for name in sorted(files):
            path = os.path.join(base, name)
            total.update(os.path.relpath(path, folder).encode())
            with open(path, 'rb') as f:
                total.update(hashlib.file_digest(f, 'sha256').digest())
    return total.hexdigest()[:16]


def build(config, source, apk):
    """Copies the project, prepares the copy and exports it. Returns the .apk."""
    folder = config.results / 'copies' / 'phone'
    copies.mirror(source, folder, config.phone['exclude'], keep=['.godot'])
    prepare(config, folder)
    if apk is None:
        apk = config.results / 'apk' / (fingerprint(folder) + '.apk')
        if apk.exists():
            return apk
    apk.parent.mkdir(parents=True, exist_ok=True)
    apk.unlink(missing_ok=True)
    env = dict(os.environ, **{k: str(v) for k, v in config.phone['env'].items()})
    log = config.results / 'phone' / 'build.txt'
    log.parent.mkdir(parents=True, exist_ok=True)
    with open(log, 'wb') as out:
        for options in (['--import'], ['--export-debug', config.phone['preset'], str(apk)]):
            try:
                subprocess.run([config.godot(), '--headless', '--path', str(folder), *options], env=env, stdout=out, stderr=out, timeout=config.phone['build_timeout'])
            except subprocess.TimeoutExpired:
                raise Stop('the test copy was not built in %d seconds: see %s' % (config.phone['build_timeout'], log))
    if not apk.exists():
        raise Stop('the test copy was not built: see %s' % log)
    check_forbidden(config, apk)
    return apk


def check_forbidden(config, apk):
    """The texts in "forbidden" (real advertising ids, addresses of real servers...) must not be in the test copy."""
    words = config.phone['forbidden']
    if not words:
        return
    found = None
    with zipfile.ZipFile(apk) as z:
        for name in z.namelist():
            data = z.read(name)
            found = found or next(((w, name) for w in words if w.encode() in data or w.encode('utf-16le') in data), None)
    if found:
        apk.unlink()
        raise Stop('the test copy contains the forbidden text "%s" (in %s): I deleted it and stopped' % found)
