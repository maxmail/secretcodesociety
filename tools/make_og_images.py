"""Builds the 1200x630 link-preview (Open Graph) images in site/img/og/.
Run from the repo root: python tools/make_og_images.py
Needs Pillow (pip install pillow)."""
import os
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "site")
OUT = os.path.join(SITE, "img", "og")
W, H = 1200, 630
INK, PAPER, BRASS = (20, 18, 16), (242, 230, 201), (212, 166, 58)

ANTON = os.path.join(SITE, "fonts", "Anton-Regular.ttf")
MONT = os.path.join(SITE, "fonts", "Montserrat-Variable.ttf")
TYPE = os.path.join(SITE, "fonts", "AnonymousPro-Bold.ttf")

CARDS = [
    # file, kicker, title, subtitle, portraits, background, accent
    ("home", "FREE MYSTERIES FOR YOUNG CODE KEEPERS", "Secret Code Society",
     "Watch a short episode. Crack the clue. Learn something true.",
     ["handler.jpg"], "caseboard.jpg", (179, 38, 30)),
    ("keepers", "START HERE · THE KEEPER FILES", "Meet the Keepers",
     "Three short files. Three coded words. One oath.",
     ["handler.jpg", "keeper_wren.jpg", "quill.jpg"], "caseboard.jpg", (179, 38, 30)),
    ("educators", "FREE FOR CLASSROOMS", "Educator guides",
     "Lesson plans, student logs, field-trip sheets and answer keys.",
     ["decoder.jpg"], "caseboard.jpg", (179, 38, 30)),
    ("mission-museum", "MISSION 1 · THE MUSEUM FILES", "The Missing Ledger",
     "Seven short episodes with Handler. Free decoder and guide.",
     ["handler.jpg"], "caseboard.jpg", (179, 38, 30)),
    ("mission-zoo", "MISSION 2 · THE ZOO FILES", "The Missing Field Guide",
     "Seven short episodes with Keeper Wren. Free decoder and guide.",
     ["keeper_wren.jpg"], "zoo-caseboard.jpg", (47, 107, 58)),
    ("mission-library", "MISSION 3 · THE LIBRARY FILES", "The Book of Lost Codes",
     "Seven short episodes with Librarian Quill. Free decoder and guide.",
     ["quill.jpg"], "library-caseboard.jpg", (31, 78, 140)),
]


def font(path, size, weight=None):
    f = ImageFont.truetype(path, size)
    if weight:
        try:
            f.set_variation_by_axes([weight])
        except Exception:
            pass
    return f


def circle(img, size, ring):
    img = img.convert("RGB").resize((size, size), Image.LANCZOS)
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, size - 1, size - 1), fill=255)
    out = Image.new("RGBA", (size + ring * 2, size + ring * 2), (0, 0, 0, 0))
    ImageDraw.Draw(out).ellipse((0, 0, size + ring * 2 - 1, size + ring * 2 - 1), fill=BRASS)
    out.paste(img, (ring, ring), mask)
    return out


def wrap(draw, text, f, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=f) <= width:
            cur = t
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    return lines


def make(name, kicker, title, sub, portraits, bg, accent):
    canvas = Image.new("RGB", (W, H), INK)
    back = Image.open(os.path.join(SITE, "img", bg)).convert("RGB")
    scale = max(W / back.width, H / back.height)
    back = back.resize((int(back.width * scale), int(back.height * scale)), Image.LANCZOS)
    back = back.crop((0, (back.height - H) // 2, W, (back.height - H) // 2 + H)).filter(ImageFilter.GaussianBlur(3))
    canvas = Image.blend(canvas, back, 0.22)
    d = ImageDraw.Draw(canvas)
    d.rectangle((0, H - 14, W, H), fill=BRASS)
    d.rectangle((0, 0, 14, H), fill=accent)

    # portraits on the right
    if len(portraits) == 1:
        p = circle(Image.open(os.path.join(SITE, "img", portraits[0])), 330, 10)
        canvas.paste(p, (W - p.width - 70, (H - p.height) // 2 - 10), p)
        text_w = W - p.width - 70 - 90 - 40
    else:
        size = 190
        xs = [W - 3 * size - 60, W - 2 * size - 30, W - size - 0]
        for i, (x, pic) in enumerate(zip(xs, portraits)):
            p = circle(Image.open(os.path.join(SITE, "img", pic)), size, 8)
            canvas.paste(p, (x - 20, 150 + (60 if i == 1 else 0)), p)
        text_w = 470

    x, y = 80, 110
    fk = font(TYPE, 26)
    d.text((x, y), kicker, font=fk, fill=BRASS)
    y += 56
    size = 104
    ft = font(ANTON, size)
    lines = wrap(d, title, ft, text_w)
    while len(lines) > 2 and size > 60:
        size -= 6
        ft = font(ANTON, size)
        lines = wrap(d, title, ft, text_w)
    for line in lines:
        d.text((x, y), line, font=ft, fill=PAPER)
        y += int(size * 1.08)
    y += 34
    fs = font(MONT, 32, 600)
    for line in wrap(d, sub, fs, text_w):
        d.text((x, y), line, font=fs, fill=(214, 202, 176))
        y += 44
    d.text((x, H - 70), "secretcodesociety.com", font=font(MONT, 26, 800), fill=BRASS)
    os.makedirs(OUT, exist_ok=True)
    canvas.save(os.path.join(OUT, name + ".jpg"), quality=86, optimize=True, progressive=True)


if __name__ == "__main__":
    for c in CARDS:
        make(*c)
    print("og images written to", OUT)
