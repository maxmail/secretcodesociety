"""Code Keeper Starter Kit printables.

Writes three PDFs to private/kit/ (git-ignored, because the cards and stickers
carry the private Keeper numbers):
  Starter Kit inserts.pdf    Handler's welcome letter, TOP SECRET envelope labels, assembly checklist
  Keeper number cards.pdf    one card per kit, 10 per page (3.5 x 2 in business-card layout)
  Decoder back stickers.pdf  one 1.5 in round sticker per kit, 30 per page, same order as the cards

Usage, from the repo root (after tools/make_vault.py new N):
  python tools/make_kit_printables.py            # every kit
  python tools/make_kit_printables.py 41 60      # only kits 041 to 060
Needs reportlab, plus static Montserrat fonts in SCS_PDF_FONTS (see tools/guides/build_guides.py).
"""
import csv, os, sys
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "site")
OUT = os.path.join(ROOT, "private", "kit")
F = os.environ.get("SCS_PDF_FONTS", "/home/claude/pdffonts/")
pdfmetrics.registerFont(TTFont("Mont", F + "Montserrat-Regular.ttf"))
pdfmetrics.registerFont(TTFont("MontSB", F + "Montserrat-SemiBold.ttf"))
pdfmetrics.registerFont(TTFont("MontXB", F + "Montserrat-ExtraBold.ttf"))
pdfmetrics.registerFont(TTFont("Anton", os.path.join(SITE, "fonts", "Anton-Regular.ttf")))
pdfmetrics.registerFont(TTFont("Type", os.path.join(SITE, "fonts", "AnonymousPro-Bold.ttf")))

INK = colors.HexColor("#141210")
BRASS = colors.HexColor("#c9992c")
PAPER = colors.HexColor("#f6eed9")
SIGNAL = colors.HexColor("#b3261e")
MUTED = colors.HexColor("#5a4f3c")
W, H = letter
VAULT = "secretcodesociety.com/vault"


def kits(lo=None, hi=None):
    with open(os.path.join(ROOT, "private", "keeper_numbers.csv"), newline="") as f:
        rows = list(csv.DictReader(f))
    if lo:
        rows = [r for r in rows if lo <= int(r["kit"]) <= hi]
    return rows


def stamp(c, x, y, text, size):
    c.saveState()
    c.translate(x, y)
    c.rotate(-6)
    c.setStrokeColor(SIGNAL)
    c.setFillColor(SIGNAL)
    c.setLineWidth(3)
    tw = pdfmetrics.stringWidth(text, "Anton", size)
    c.roundRect(-tw / 2 - 14, -size * 0.35, tw + 28, size * 1.15, 6, stroke=1, fill=0)
    c.setFont("Anton", size)
    c.drawCentredString(0, 0, text)
    c.restoreState()


def para(c, text, x, y, w, size=12, leading=None, font="Mont", color=INK):
    st = ParagraphStyle("p", fontName=font, fontSize=size, leading=leading or size * 1.45, textColor=color)
    p = Paragraph(text, st)
    _, h = p.wrap(w, 1000)
    p.drawOn(c, x, y - h)
    return y - h


def letter_page(c):
    c.setFillColor(PAPER)
    c.rect(0, 0, W, H, stroke=0, fill=1)
    c.setFillColor(INK)
    c.rect(0, H - 1.35 * inch, W, 1.35 * inch, stroke=0, fill=1)
    c.drawImage(os.path.join(SITE, "img", "handler.jpg"), W - 1.65 * inch, H - 1.22 * inch, 1.1 * inch, 1.1 * inch, mask="auto")
    c.setFillColor(BRASS)
    c.setFont("Type", 10)
    c.drawString(0.75 * inch, H - 0.55 * inch, "SECRET CODE SOCIETY  •  FOR CODE KEEPERS ONLY")
    c.setFillColor(PAPER)
    c.setFont("Anton", 30)
    c.drawString(0.75 * inch, H - 1.05 * inch, "A message from Handler")
    stamp(c, W - 2.6 * inch, H - 1.95 * inch, "TOP SECRET", 26)

    x, w = 0.85 * inch, W - 1.7 * inch
    y = H - 2.15 * inch
    y = para(c, "Code Keeper,", x, y, w, 13, font="MontSB") - 8
    y = para(c, "If you're reading this, you've opened a sealed Secret Code Society dossier. Good. I've been expecting you.", x, y, w, 12.5) - 8
    y = para(c, "The decoder in this kit is real. It turns just like the cipher wheels people have used for more than 550 years. Keep it safe. You'll need it for every mission.", x, y, w, 12.5) - 14
    y = para(c, "YOUR FIRST ORDERS", x, y, w, 12, font="MontXB", color=SIGNAL) - 6
    orders = [
        ("Take the Code Keeper's Oath.", "Go to <b>secretcodesociety.com/keepers</b>. Watch the three Keeper Files and decode one word from each."),
        ("Fill in your Code Keeper ID card.", "Write your name and the date, then sign it. Now it's official."),
        ("Open the Keeper Vault.", f"Find your Keeper number on the back of your decoder and on your Keeper card. Go to <b>{VAULT}</b> and type it in."),
        ("Crack Keeper-Only File 01.", "Only Code Keepers with a real decoder can watch it. Decode the word at the end."),
        ("Choose your first mission.", "When you solve the final passphrase, write your name on your Mission Complete certificate."),
    ]
    for i, (head, body) in enumerate(orders, 1):
        c.setFillColor(BRASS)
        c.circle(x + 10, y - 9, 10, stroke=0, fill=1)
        c.setFillColor(INK)
        c.setFont("MontXB", 11)
        c.drawCentredString(x + 10, y - 13, str(i))
        y = para(c, f"<b>{head}</b> {body}", x + 30, y, w - 30, 12) - 9
    y -= 6
    y = para(c, "Remember the oath: look closely, think carefully, and never let the world forget.", x, y, w, 12.5, font="MontSB") - 16
    c.setFillColor(INK)
    c.setFont("Anton", 24)
    c.drawString(x, y - 22, "— Handler")
    c.setFont("Type", 10)
    c.setFillColor(MUTED)
    c.drawString(x, y - 38, "Chief of the Secret Code Society")
    para(c, "<b>P.S.</b> Keep your Keeper number to yourself. It's your key to the vault.", x, 1.25 * inch, w, 11, color=MUTED)
    c.setFillColor(INK)
    c.rect(0, 0, W, 0.6 * inch, stroke=0, fill=1)
    c.setFillColor(BRASS)
    c.setFont("MontSB", 9)
    c.drawCentredString(W / 2, 0.25 * inch, "secretcodesociety.com  •  info@secretcodesociety.com")
    c.showPage()


def envelope_labels(c):
    """Two labels per page for the front of a 6 x 9 in envelope. Cut on the dashed lines."""
    lw, lh = 7.5 * inch, 4.5 * inch
    for i in range(2):
        x0, y0 = (W - lw) / 2, H - 0.5 * inch - (i + 1) * lh - i * 0.5 * inch + 0.25 * inch
        c.setDash(4, 4)
        c.setStrokeColor(colors.HexColor("#999999"))
        c.setLineWidth(0.6)
        c.rect(x0, y0, lw, lh, stroke=1, fill=0)
        c.setDash()
        c.setFillColor(INK)
        c.rect(x0 + 0.2 * inch, y0 + 0.2 * inch, lw - 0.4 * inch, lh - 0.4 * inch, stroke=0, fill=1)
        c.setFillColor(BRASS)
        c.setFont("Type", 11)
        c.drawCentredString(x0 + lw / 2, y0 + lh - 0.65 * inch, "SECRET CODE SOCIETY  •  DOSSIER")
        c.setFillColor(PAPER)
        c.setFont("Anton", 40)
        c.drawCentredString(x0 + lw / 2, y0 + lh - 1.35 * inch, "CODE KEEPER STARTER KIT")
        c.saveState()
        c.translate(x0 + lw / 2, y0 + lh / 2 - 0.35 * inch)
        c.rotate(-5)
        c.setFillColor(colors.HexColor("#e04a3c"))
        c.setStrokeColor(colors.HexColor("#e04a3c"))
        c.setLineWidth(3)
        c.roundRect(-1.75 * inch, -0.3 * inch, 3.5 * inch, 0.8 * inch, 6, stroke=1, fill=0)
        c.setFont("Anton", 34)
        c.drawCentredString(0, -0.1 * inch, "TOP SECRET")
        c.restoreState()
        c.setFillColor(PAPER)
        c.setFont("MontSB", 12)
        c.drawCentredString(x0 + lw / 2, y0 + 0.95 * inch, "Do not open until you're ready to become a Code Keeper.")
        c.setFont("Mont", 11)
        c.setFillColor(BRASS)
        c.drawCentredString(x0 + lw / 2, y0 + 0.55 * inch, "For: ______________________________")
    c.setFont("Mont", 8)
    c.setFillColor(MUTED)
    c.drawCentredString(W / 2, 0.3 * inch, "Cut on the dashed lines and glue to the front of a 6 x 9 in envelope.")
    c.showPage()


def checklist(c, rows):
    c.setFillColor(INK)
    c.setFont("Anton", 26)
    c.drawString(0.75 * inch, H - 1 * inch, "Starter Kit assembly checklist")
    c.setFont("Mont", 10)
    c.setFillColor(MUTED)
    c.drawString(0.75 * inch, H - 1.3 * inch, f"For you, not the kit. Kits {rows[0]['kit']} to {rows[-1]['kit']} in this print run.")
    y = H - 1.85 * inch
    items = [
        ("Decoder", "3D-printed decoder with its Keeper number sticker on the back (Decoder back stickers.pdf)."),
        ("Keeper number card", "The card with the SAME kit number as the sticker (Keeper number cards.pdf)."),
        ("Handler's letter", "Page 1 of this file. Fold in thirds."),
        ("Code Keeper ID card", "site/downloads/code-keeper-id-cards.pdf, printed on cardstock and cut."),
        ("Mission Complete certificate", "Mission 1 certificate from site/downloads, on cardstock."),
        ("Dossier envelope", "6 x 9 in envelope with a TOP SECRET label (page 2). Letter, Keeper card, ID card and certificate go inside; seal it."),
    ]
    for head, body in items:
        c.setStrokeColor(INK)
        c.setLineWidth(1.2)
        c.rect(0.75 * inch, y - 14, 14, 14, stroke=1, fill=0)
        y = para(c, f"<b>{head}.</b> {body}", 0.75 * inch + 26, y, W - 2.2 * inch, 11.5) - 12
    y -= 10
    y = para(c, "<b>Matching rule:</b> the sticker and the card in a kit must show the same kit number (#001, #002 ...) and the same Keeper number. Print both files in order and assemble in order.", 0.75 * inch, y, W - 1.5 * inch, 11.5) - 10
    y = para(c, "<b>Keep private:</b> keeper_numbers.csv and these PDFs list every Keeper number. Store them on your computer only; never post or email them in bulk.", 0.75 * inch, y, W - 1.5 * inch, 11.5) - 10
    para(c, "<b>Need more kits?</b> Run tools/make_vault.py new 100, then build, push the site, and print the new range with tools/make_kit_printables.py.", 0.75 * inch, y, W - 1.5 * inch, 11.5)
    c.showPage()


def cards(path, rows):
    """3.5 x 2 in cards, 2 across and 5 down: 0.5 in top margin, 0.75 in side margins (standard business-card sheets)."""
    c = canvas.Canvas(path, pagesize=letter)
    c.setTitle("Keeper number cards")
    cw, ch, left, top = 3.5 * inch, 2 * inch, 0.75 * inch, 0.5 * inch
    for n, r in enumerate(rows):
        if n and n % 10 == 0:
            c.showPage()
        col, row = n % 2, (n % 10) // 2
        x, y = left + col * cw, H - top - (row + 1) * ch
        c.setStrokeColor(colors.HexColor("#cccccc"))
        c.setLineWidth(0.4)
        c.rect(x, y, cw, ch, stroke=1, fill=0)
        pad = 0.12 * inch
        c.setFillColor(INK)
        c.roundRect(x + pad, y + pad, cw - 2 * pad, ch - 2 * pad, 8, stroke=0, fill=1)
        c.setFillColor(BRASS)
        c.setFont("Type", 8)
        c.drawString(x + 0.3 * inch, y + ch - 0.42 * inch, "SECRET CODE SOCIETY")
        c.drawRightString(x + cw - 0.3 * inch, y + ch - 0.42 * inch, f"KIT #{r['kit']}")
        c.setFillColor(PAPER)
        c.setFont("MontXB", 8.5)
        c.drawString(x + 0.3 * inch, y + ch - 0.68 * inch, "YOUR KEEPER NUMBER")
        c.setFont("Type", 30)
        c.setFillColor(BRASS)
        c.drawString(x + 0.3 * inch, y + 0.78 * inch, r["keeper_number"])
        c.setFillColor(PAPER)
        c.setFont("Mont", 7.5)
        c.drawString(x + 0.3 * inch, y + 0.47 * inch, f"Open the Keeper Vault:  {VAULT}")
        c.setFillColor(colors.HexColor("#b8ab8f"))
        c.setFont("Mont", 6.5)
        c.drawString(x + 0.3 * inch, y + 0.3 * inch, "Keep it secret. It's your key to Keeper-Only files.")
    c.save()


def stickers(path, rows):
    """1.5 in circles, 5 across and 6 down, in kit order. Print on full-sheet sticker paper; cut or use a 1.5 in punch."""
    c = canvas.Canvas(path, pagesize=letter)
    c.setTitle("Decoder back stickers")
    d, gap = 1.5 * inch, 0.1 * inch
    cols, rws = 5, 6
    left = (W - (cols * d + (cols - 1) * gap)) / 2
    top = (H - (rws * d + (rws - 1) * gap)) / 2
    per = cols * rws
    for n, r in enumerate(rows):
        if n and n % per == 0:
            c.showPage()
        col, row = n % cols, (n % per) // cols
        cx = left + col * (d + gap) + d / 2
        cy = H - top - row * (d + gap) - d / 2
        c.setFillColor(INK)
        c.setStrokeColor(colors.HexColor("#bbbbbb"))
        c.setLineWidth(0.4)
        c.circle(cx, cy, d / 2, stroke=1, fill=1)
        c.setStrokeColor(BRASS)
        c.setLineWidth(1.5)
        c.circle(cx, cy, d / 2 - 0.08 * inch, stroke=1, fill=0)
        c.setFillColor(BRASS)
        c.setFont("MontXB", 6.5)
        c.drawCentredString(cx, cy + 0.33 * inch, "KEEPER NUMBER")
        c.setFillColor(PAPER)
        word, num = r["keeper_number"].split("-")
        c.setFont("Type", 17)
        c.drawCentredString(cx, cy + 0.06 * inch, word)
        c.drawCentredString(cx, cy - 0.17 * inch, num)
        c.setFillColor(colors.HexColor("#b8ab8f"))
        c.setFont("Mont", 5.5)
        c.drawCentredString(cx, cy - 0.38 * inch, f"KIT #{r['kit']}")
    c.save()


if __name__ == "__main__":
    lo = hi = None
    if len(sys.argv) == 3:
        lo, hi = int(sys.argv[1]), int(sys.argv[2])
    rows = kits(lo, hi)
    os.makedirs(OUT, exist_ok=True)
    c = canvas.Canvas(os.path.join(OUT, "Starter Kit inserts.pdf"), pagesize=letter)
    c.setTitle("Code Keeper Starter Kit inserts")
    letter_page(c)
    envelope_labels(c)
    checklist(c, rows)
    c.save()
    cards(os.path.join(OUT, "Keeper number cards.pdf"), rows)
    stickers(os.path.join(OUT, "Decoder back stickers.pdf"), rows)
    print(f"kit printables for {len(rows)} kits written to {OUT}")
