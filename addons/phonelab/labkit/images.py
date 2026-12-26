"""Comparing two pictures of the same screen."""
from PIL import Image, ImageChops, ImageDraw, ImageStat


def difference(old, new, tolerance):
    """Part of the picture that changed (0-1) and the rectangle around it. Small colour differences do not count."""
    if old.size != new.size:
        return 1.0, (0, 0) + new.size
    bands = ImageChops.difference(old.convert('RGB'), new.convert('RGB')).split()
    worst = ImageChops.lighter(ImageChops.lighter(bands[0], bands[1]), bands[2])
    mask = worst.point(lambda v: 255 if v > tolerance else 0)
    return mask.histogram()[255] / (mask.width * mask.height), mask.getbbox()


def side_by_side(old, new, box):
    """Before on the left, now on the right, with a red frame around what changed."""
    out = Image.new('RGB', (old.width + new.width + 8, max(old.height, new.height)))
    out.paste(old, (0, 0))
    out.paste(new, (old.width + 8, 0))
    if box:
        draw = ImageDraw.Draw(out)
        for x in (0, old.width + 8):
            draw.rectangle((box[0] + x - 3, box[1] - 3, box[2] + x + 3, box[3] + 3), outline=(255, 0, 0), width=2)
    return out


def is_black(picture):
    return max(ImageStat.Stat(picture.convert('RGB')).mean) < 4


def differs(picture, reference, tolerance, part):
    """Is it different from its reference? Without a reference, no."""
    return reference.exists() and difference(Image.open(reference).convert('RGB'), picture, tolerance)[0] > part


def compare(report, name, file, reference, folder, tolerance, part):
    """Compares a new picture with its reference and writes the outcome in the report."""
    report.checks += 1
    new = Image.open(file).convert('RGB')
    if not reference.exists():
        report.accept['pictures'].append([str(file), str(reference)])
        report.changes.append('picture without a reference: %s' % name)
        return
    old = Image.open(reference).convert('RGB')
    changed, box = difference(old, new, tolerance)
    if changed <= part:
        return
    report.accept['pictures'].append([str(file), str(reference)])
    side_by_side(old, new, box).save(folder / ('CHANGED_' + name))
    report.changes.append('picture %s: %.2f%% changed, see CHANGED_%s' % (name, changed * 100, name))
