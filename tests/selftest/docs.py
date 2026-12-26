"""Does the documentation say the same things in all its languages? English is the original: README.md and docs/*.md.
The others are in docs/<language>/. A paragraph is one line, so each line is compared with its English one: same kind of
line, same code, numbers, links and pictures. In the blocks of code only the comments may differ,
and in the diagrams only the labels. It cannot judge the words.
Run:  python tests/selftest/docs.py          (with --write it also writes the row with the languages in each page)"""
import os, re, sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LANGUAGES = {'en': 'English', 'it': 'Italiano', 'de': 'Deutsch', 'fr': 'Français', 'es': 'Español', 'pt': 'Português', 'hi': 'हिन्दी', 'zh': '简体中文', 'ja': '日本語'}
PAGES = ['README', 'scenes', 'checks', 'phone-tests', 'configuration', 'troubleshooting']
# characters that a page in that language must contain, and a page in English must not
LETTERS = {'hi': '[\u0900-\u097f]', 'zh': '[\u4e00-\u9fff]', 'ja': '[\u3040-\u30ff]'}


def path(page, language):
    if language == 'en':
        return ROOT / ('README.md' if page == 'README' else 'docs/%s.md' % page)
    return ROOT / 'docs' / language / (page + '.md')


def row(page, language):
    here = path(page, language).parent
    names = []
    for code, name in LANGUAGES.items():
        there = os.path.relpath(path(page, code), here).replace('\\', '/')
        names.append('**%s**' % name if code == language else '[%s](%s)' % (name, there))
    return ' · '.join(names)


def target(link, page, language):
    """Where a link goes, said in the same way for every language. None if there is nothing there."""
    if re.match(r'https?:', link):
        return link
    file, _, anchor = link.partition('#')
    there = (path(page, language).parent / file).resolve()
    if not there.exists() or (anchor and '<a id="%s"></a>' % anchor not in there.read_text(encoding='utf-8')):
        return None
    for other in PAGES:
        if there == path(other, language).resolve():
            return '%s#%s' % (other, anchor)
        if there in [path(other, code).resolve() for code in LANGUAGES]:
            return 'a page in another language: ' + link
    return there.relative_to(ROOT).as_posix()


def lines(page, language):
    """The page as a list of (kind of line, what must be the same)."""
    out, code = [], None
    text = path(page, language).read_text(encoding='utf-8')
    for line in text.splitlines():
        if line.startswith('```'):
            code = line[3:] if code is None else None
            out.append(('fence', line))
        elif code is not None:
            if code in ('toml', 'gdscript', 'python'):
                before, mark, _ = re.match(r'''((?:[^#"']|"[^"]*"|'[^']*')*)(#?)(.*)''', line).groups()
                out.append(('code', before.rstrip() + mark))
            elif code == 'mermaid':      # a diagram: only the names of the buttons and the words of the summary, in bold, stay the same
                out.append(('diagram', re.sub(r'"[^"]*"', lambda m: '"%s"' % ' '.join(sorted(re.findall('<b>.*?</b>', m[0]))), line)))
            else:
                out.append(('code', line))
        elif line == row(page, language):
            out.append(('languages', ''))
        elif line.strip():
            kind = re.match(r'(#+ |- |\d+\. |\||!\[|<a |\*\*|)', line).group(1)
            inline = re.findall(r'`[^`]+`', line)
            links = [target(link, page, language) for link in re.findall(r'\]\(([^)]+)\)', line)]
            plain = re.sub(r'`[^`]+`|\]\([^)]+\)|\b[23]D', ' ', line)
            numbers = [n.replace(',', '.') for n in re.findall(r'\d+(?:[.,]\d+)?', plain)]
            bold = plain.count('**')
            out.append((kind, (Counter(inline), Counter(links), Counter(numbers), bold, plain.count('|'))))
    return out


def words(page, language):
    """The sentences, rows and comments of the page, to find those that nobody translated."""
    out, code = set(), False
    for line in path(page, language).read_text(encoding='utf-8').splitlines():
        if line.startswith('```'):
            code = not code
        elif not code:
            if len(re.sub(r'`[^`]+`', '', line).split()) > 4:
                out.add(line)
        elif '-->' in line:
            out |= {label for label in re.findall(r'"([^"]*)"', line) if len(re.sub('<b>.*?</b>', '', label).split()) > 2}
        elif re.search(r'(^|\s)# ', line) and len(line.split('# ', 1)[1].split()) > 2:
            out.add(line.split('# ', 1)[1])
    return out


def problems():
    found = []
    for language in LANGUAGES:
        extra = {p.stem for p in path('README', language).parent.glob('*.md')} - set(PAGES)
        if language != 'en' and extra:
            found.append('%s: pages that English does not have: %s' % (language, ', '.join(extra)))
        for page in PAGES:
            where = '%s, %s' % (language, page)
            if not path(page, language).exists():
                found.append(where + ': missing')
                continue
            text = path(page, language).read_text(encoding='utf-8')
            english, mine = lines(page, 'en'), lines(page, language)
            if ('languages', '') not in mine:
                found.append(where + ': no row with the languages (run this with --write)')
            if None in [link for kind, same in mine if isinstance(same, tuple) for link in same[1]]:
                found.append(where + ': a link goes nowhere')
            if len(english) != len(mine):
                found.append('%s: %d lines instead of %d' % (where, len(mine), len(english)))
            for number, (a, b) in enumerate(zip(english, mine), 1):
                if a != b:
                    found.append('%s, line %d without counting the empty ones: %s\n      in English: %s' % (where, number, b, a))
                    break
            if language in LETTERS and not re.search(LETTERS[language], text.replace(row(page, language), '')):
                found.append(where + ': it is not in that language')
            left = words(page, 'en') & words(page, language) if language != 'en' else None
            if left:
                found.append('%s: left in English: %s' % (where, left.pop()[:70]))
    return found


def write():
    for language in LANGUAGES:
        for page in PAGES:
            file = path(page, language)
            if file.exists():
                all_lines = file.read_text(encoding='utf-8').splitlines()
                at = next(i for i, l in enumerate(all_lines) if l == '@LANGUAGES@' or '[日本語]' in l or '**日本語**' in l)
                all_lines[at] = row(page, language)
                file.write_text('\n'.join(all_lines) + '\n', encoding='utf-8', newline='\n')


if __name__ == '__main__':
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    if '--write' in sys.argv:
        write()
    found = problems()
    print('\n'.join(found) if found else 'The %d pages are the same in %d languages.' % (len(PAGES), len(LANGUAGES)))
    sys.exit(1 if found else 0)
