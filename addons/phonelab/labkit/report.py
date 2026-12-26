"""What the tests found, and the short summary that is all one needs to read."""
import json, time


class Report:
    """errors: something is wrong. changes: different from the reference, fine if it was wanted. notes: just to know."""

    def __init__(self, config, title):
        self.config, self.title = config, title
        self.errors, self.defects, self.changes, self.notes = [], {}, [], []
        self.checks, self.start = 0, time.time()
        self.accept = {'pictures': [], 'objects': {}, 'work': {}, 'defects': []}      # what "accept" would turn into the reference

    def check(self, what, ok, extra=''):
        self.checks += 1
        if not ok:
            self.errors.append(('%s  %s' % (what, extra)).strip())
            print('  ERROR', self.errors[-1], flush=True)
        return bool(ok)

    def defect(self, place, language, kind, what, screen):
        self.checks += 1
        self.defects.setdefault('%s|%s' % (kind, what), []).append((place, language, screen))

    def known(self):
        file = self.config.reference / 'known_defects.txt'
        lines = file.read_text(encoding='utf-8').splitlines() if file.exists() else []
        return {line for line in lines if line and not line.startswith('#')}

    def finish(self, strict=False):
        known = self.known()
        new = {key: seen for key, seen in self.defects.items() if key not in known}
        self.accept['defects'] = sorted(new)
        bad = bool(self.errors or new)
        head = 'THERE ARE PROBLEMS' if bad else 'NO ERRORS, BUT SOMETHING CHANGED' if self.changes else 'ALL OK'
        out = ['%s - %s, %s, %d checks in %.1f minutes, %s' % (head, self.config.name, self.title, self.checks, (time.time() - self.start) / 60,
            time.strftime('%Y-%m-%d %H:%M'))]
        if self.errors:
            out += ['', 'ERRORS: %d' % len(self.errors)] + ['  ' + e[:400] for e in self.errors[:15]]
            if len(self.errors) > 15:
                out.append('  ... and %d more' % (len(self.errors) - 15))
        if new:
            out += ['', 'NEW LAYOUT DEFECTS: %d' % len(new)]
            for key, seen in list(new.items())[:20]:
                kind, what = key.split('|', 1)
                names = [', '.join(dict.fromkeys(s[i] for s in seen)) for i in range(3)]
                out.append('  %s: %s  (screen %s; language %s; %s)' % (kind, what, names[2], names[1], names[0]))
            if len(new) > 20:
                out.append('  ... and %d more' % (len(new) - 20))
        if self.changes:
            out += ['', 'CHANGED FROM THE REFERENCE (fine if you wanted it): %d' % len(self.changes)] + ['  ' + c for c in self.changes[:20]]
            if len(self.changes) > 20:
                out.append('  ... and %d more' % (len(self.changes) - 20))
        old = len(self.defects) - len(new)
        if old:
            self.notes.append('Known defects still there: %d (known_defects.txt).' % old)
        out += [''] + self.notes
        folder = self.config.results / self.title
        out.append('Details: %s' % folder)
        text = '\n'.join(out) + '\n'
        (folder / 'summary.txt').write_text(text, encoding='utf-8')
        (folder / 'accept.json').write_text(json.dumps(self.accept, indent=1), encoding='utf-8')
        print('\n' + text)
        return 1 if bad or (strict and self.changes) else 0
