"""Makes the images for the store in the size it asks for: .webp, 1920x1080, under 600 KB.  Run:  python store/make_images.py"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
OUT = HERE / 'upload'
BACK, WHITE, YELLOW = (22, 27, 46), (255, 255, 255), (255, 205, 60)


def font(size, bold=False):
    for name in (('segoeuib.ttf', 'DejaVuSans-Bold.ttf') if bold else ('segoeui.ttf', 'DejaVuSans.ttf')):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default(size)


def page(title, text, picture, top=300, room=(1800, 720)):
    image = Image.new('RGB', (1920, 1080), BACK)
    draw = ImageDraw.Draw(image)
    draw.text((960, 105), title, WHITE, font(68, True), anchor='mm')
    draw.text((960, 195), text, YELLOW, font(38), anchor='mm')
    scale = min(room[0] / picture.width, room[1] / picture.height)
    picture = picture.resize((round(picture.width * scale), round(picture.height * scale)), Image.LANCZOS)
    image.paste(picture, ((1920 - picture.width) // 2, top + (room[1] - picture.height) // 2))
    return image


def save(name, image):
    file = OUT / (name + '.webp')
    image.save(file, quality=92, method=6)
    print(file.name, Image.open(file).size, '%d KB' % (file.stat().st_size // 1024))


OUT.mkdir(exist_ok=True)
load = lambda path: Image.open(HERE / path).convert('RGB')
save('0_thumbnail', load('thumbnail.png').resize((1920, 1080), Image.LANCZOS))
editor = Image.new('RGB', (1920, 1080), (24, 24, 24))
picture = load('editor.png')
editor.paste(picture, (0, (1080 - picture.height) // 2))
save('1_editor', editor)
save('2_panel', page('One button, a short summary', 'What broke, what changed, and the pictures to accept', load('../docs/images/panel.png')))
save('3_changed', page('Before and after', 'A red frame around what changed on that screen', load('../docs/images/changed.png').crop((0, 200, 728, 600))))
