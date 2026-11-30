"""Printable Agent ID cards (8 per letter page) -> site/downloads/code-keeper-id-cards.pdf"""
import os
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
FD = os.environ.get("SCS_PDF_FONTS", os.path.expanduser("~/pdffonts"))
ANTON = os.path.join(ROOT, "site/fonts/Anton-Regular.ttf")
TYPE = os.path.join(ROOT, "site/fonts/AnonymousPro-Bold.ttf")
MB = os.path.join(FD, "Montserrat-ExtraBold.ttf")
MS = os.path.join(FD, "Montserrat-SemiBold.ttf")
DPI = 300
PW, PH = int(8.5 * DPI), int(11 * DPI)
CW, CH = int(3.6 * DPI), int(2.3 * DPI)
INK, PAPER, BRASS, RED = (20, 18, 16), (250, 244, 228), (212, 166, 58), (179, 38, 30)
f = lambda p, s: ImageFont.truetype(p, s)


def card():
    c = Image.new("RGB", (CW, CH), PAPER)
    d = ImageDraw.Draw(c)
    d.rectangle([0, 0, CW - 1, CH - 1], outline=INK, width=6)
    d.rectangle([0, 0, CW, 120], fill=INK)
    d.rectangle([0, 120, CW, 132], fill=BRASS)
    d.text((34, 60), "SECRET CODE SOCIETY", font=f(ANTON, 64), fill=BRASS, anchor="lm")
    d.text((CW - 34, 60), "CODE KEEPER ID", font=f(TYPE, 44), fill=PAPER, anchor="rm")
    # photo box
    px, py, pw, ph = 34, 168, 270, 330
    d.rectangle([px, py, px + pw, py + ph], outline=INK, width=4)
    d.text((px + pw / 2, py + ph / 2 - 18), "DRAW OR", font=f(TYPE, 30), fill=(150, 140, 120), anchor="mm")
    d.text((px + pw / 2, py + ph / 2 + 18), "PASTE YOU", font=f(TYPE, 30), fill=(150, 140, 120), anchor="mm")
    x0, x1 = px + pw + 40, CW - 40
    y = 215
    for lab in ("NAME", "KEEPER NUMBER", "OATH AFFIRMED (DATE)"):
        d.text((x0, y), lab, font=f(MB, 26), fill=RED, anchor="ls")
        d.line([x0, y + 62, x1, y + 62], fill=INK, width=3)
        y += 112
    # oath strip
    d.rectangle([0, CH - 160, CW, CH], fill=INK)
    d.text((CW / 2, CH - 122), "THE CODE KEEPER'S OATH", font=f(MB, 26), fill=BRASS, anchor="mm")
    d.text((CW / 2, CH - 74), "I will look closely, think carefully,", font=f(MS, 34), fill=PAPER, anchor="mm")
    d.text((CW / 2, CH - 34), "and never let the world forget.", font=f(MS, 34), fill=PAPER, anchor="mm")
    return c


def main():
    page = Image.new("RGB", (PW, PH), "white")
    d = ImageDraw.Draw(page)
    c = card()
    gx, gy = 2, 4
    mx = (PW - gx * CW) // (gx + 1)
    my = (PH - 220 - gy * CH) // (gy + 1)
    for r in range(gy):
        for k in range(gx):
            x, y = mx + k * (CW + mx), 150 + my + r * (CH + my)
            page.paste(c, (x, y))
    d.text((PW / 2, 90), "Code Keeper ID cards  ·  print on cardstock and cut along the black borders", font=f(MS, 40), fill=INK, anchor="mm")
    d.text((PW / 2, PH - 70), "secretcodesociety.com  ·  free for home and classroom use", font=f(MS, 32), fill=(110, 100, 85), anchor="mm")
    out = os.path.join(ROOT, "site/downloads/code-keeper-id-cards.pdf")
    page.save(out, "PDF", resolution=DPI)
    page.resize((PW // 4, PH // 4)).save(os.path.join(ROOT, "agents/_incoming/idcard_check.jpg"))
    print("wrote", out)


if __name__ == "__main__":
    main()
