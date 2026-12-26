"""Makes the file to upload to the Godot Asset Store: only addons/phonelab, with the licence and the README inside it.
Run:  python store/make_zip.py"""
import re, subprocess, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGE = 'https://github.com/davidegrazioso/godot-phone-lab/blob/main/'
PICTURE = 'https://raw.githubusercontent.com/davidegrazioso/godot-phone-lab/main/'

version = re.search(r'version="(.+)"', (ROOT / 'addons/phonelab/plugin.cfg').read_text(encoding='utf-8')).group(1)
# git knows which files belong to the add-on: nothing that the tests or Python left there gets in
files = subprocess.run(['git', 'ls-files', 'addons/phonelab'], cwd=ROOT, capture_output=True, text=True, check=True).stdout.split()
readme = (ROOT / 'README.md').read_text(encoding='utf-8')
readme = re.sub(r'(!\[[^\]]*\]\()(?!https?:)', lambda m: m.group(1) + PICTURE, readme)      # links that work outside the repository
readme = re.sub(r'((?<!!)\[[^\]]*\]\()(?!https?:)', lambda m: m.group(1) + PAGE, readme)

out = ROOT / 'build' / ('godot-phone-lab-%s.zip' % version)
out.parent.mkdir(exist_ok=True)
(out.parent / '.gdignore').touch()
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
    for file in files:
        z.write(ROOT / file, file)
    z.writestr('addons/phonelab/README.md', readme)
print('%s: %d files, %d KB' % (out.relative_to(ROOT), len(files) + 1, out.stat().st_size // 1024))
