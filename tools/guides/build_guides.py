"""Build Secret Code Society educator guides and certificates (PDF)."""
import os
import sys
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer,
                                PageBreak, Table, TableStyle, KeepTogether, Image, Flowable,
                                NextPageTemplate)
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from content import MUSEUM, ZOO, LIBRARY

F = os.environ.get("SCS_PDF_FONTS", "/home/claude/pdffonts/")
S = os.environ.get("SCS_SITE", "/home/claude/scs_site/")
pdfmetrics.registerFont(TTFont("Mont", F + "Montserrat-Regular.ttf"))
pdfmetrics.registerFont(TTFont("MontSB", F + "Montserrat-SemiBold.ttf"))
pdfmetrics.registerFont(TTFont("MontXB", F + "Montserrat-ExtraBold.ttf"))
pdfmetrics.registerFont(TTFont("Anton", S + "fonts/Anton-Regular.ttf"))
pdfmetrics.registerFont(TTFont("Type", S + "fonts/AnonymousPro-Bold.ttf"))
from reportlab.lib.fonts import addMapping
addMapping("Mont", 0, 0, "Mont"); addMapping("Mont", 1, 0, "MontXB")
addMapping("Mont", 0, 1, "Mont"); addMapping("Mont", 1, 1, "MontXB")

INK = colors.HexColor("#141210")
BRASS = colors.HexColor("#c9992c")
PAPER = colors.HexColor("#f6eed9")
MUTED = colors.HexColor("#5a4f3c")
W, H = letter
M = 0.7 * inch


def styles(accent):
    A = colors.HexColor(accent)
    return {
        "h1": ParagraphStyle("h1", fontName="Anton", fontSize=30, leading=33, textColor=INK, spaceAfter=6),
        "h2": ParagraphStyle("h2", fontName="Anton", fontSize=20, leading=23, textColor=INK,
                             spaceBefore=6, spaceAfter=6),
        "h3": ParagraphStyle("h3", fontName="MontXB", fontSize=11.5, leading=14.5, textColor=A,
                             spaceBefore=4, spaceAfter=2),
        "body": ParagraphStyle("body", fontName="Mont", fontSize=10.5, leading=15, textColor=INK,
                               spaceAfter=5),
        "notes": ParagraphStyle("notes", fontName="Mont", fontSize=9.6, leading=13.4, textColor=INK, spaceAfter=4),
        "small": ParagraphStyle("small", fontName="Mont", fontSize=9, leading=12.5, textColor=MUTED),
        "bullet": ParagraphStyle("bullet", fontName="Mont", fontSize=10.5, leading=15, textColor=INK,
                                 leftIndent=14, bulletIndent=2, spaceAfter=3),
        "type": ParagraphStyle("type", fontName="Type", fontSize=12, leading=16, textColor=INK),
        "cell": ParagraphStyle("cell", fontName="Mont", fontSize=9.5, leading=13, textColor=INK),
        "cellb": ParagraphStyle("cellb", fontName="MontXB", fontSize=9.5, leading=13, textColor=INK),
        "A": A,
    }


def bullets(items, st):
    return [Paragraph(t, st["bullet"], bulletText="•") for t in items]


class Rule(Flowable):
    def __init__(self, color, width=None, thick=2):
        super().__init__(); self.color = color; self.w = width; self.t = thick
    def wrap(self, aw, ah):
        self.aw = self.w or aw; return self.aw, self.t + 6
    def draw(self):
        self.canv.setStrokeColor(self.color); self.canv.setLineWidth(self.t)
        self.canv.line(0, 3, self.aw, 3)


class Boxes(Flowable):
    """A row of empty letter boxes with code numbers printed under them."""
    def __init__(self, nums, size=26, show_letters=None):
        super().__init__(); self.nums = nums; self.s = size; self.letters = show_letters
    def wrap(self, aw, ah):
        return len(self.nums) * (self.s + 5), self.s + 16
    def draw(self):
        c = self.canv
        for i, n in enumerate(self.nums):
            x = i * (self.s + 5)
            c.setStrokeColor(INK); c.setLineWidth(1.1); c.rect(x, 14, self.s, self.s)
            if self.letters:
                c.setFont("MontXB", 14); c.setFillColor(INK)
                c.drawCentredString(x + self.s / 2, 21, self.letters[i])
            c.setFont("Type", 10); c.setFillColor(MUTED)
            c.drawCentredString(x + self.s / 2, 3, str(n))


def visit_plan(m, edition, st):
    out = []
    if m.get("plan"):
        head, intro, plan = m["plan"]
        out.append(Paragraph(head, st["h2"]))
        out.append(Paragraph(intro, st["body"]))
    elif m["slug"] == "museum" and edition == "jmdavis":
        out.append(Paragraph("Planning your visit to the J.M. Davis Arms &amp; Historical Museum", st["h2"]))
        out.append(Paragraph(
            "The episodes were filmed in the museum's own galleries, so students can stand where "
            "Handler's clues were found. Plan for 60 to 90 minutes on site. Gallery layouts can "
            "change, so confirm the route with museum staff before your visit.", st["body"]))
        plan = [
            ("Before the visit (classroom, 20–30 min)", [
                "Print a decoder for each student (cardstock works best) and the Code Keeper Log.",
                "Practice with the code 15 · 9 · 9 · 20 · 9 · 22 and key A = 5. The answer is KEEPER.",
                "Watch Case Files 01 and 02 and decode both clues together.",
                "Review museum manners and the firearm safety rule on the Notes page.",
            ]),
            ("At the museum (60–90 min)", [
                "Split into small teams with an adult. Each team carries decoders, Code Keeper Logs and the Gallery Hunt.",
                "Follow the trail in episode order: the Mason Hotel and J.M. Davis panel, the stein "
                "collection and coffee shop mural, the World War I posters, the John Rogers statuary, "
                "the music boxes, the Cooweescoowee District (Cherokee) exhibit, and the outlaw and "
                "lawman gallery.",
                "At each stop, teams find the fact that gives the key number, then decode that episode's clue.",
                "When all seven words are decoded, teams write the passphrase and say it at the front desk to close the case.",
            ]),
            ("After the visit (classroom, 20–30 min)", [
                "Watch Case File 07 together and reveal the passphrase.",
                "Hand out Mission Complete certificates (free on secretcodesociety.com).",
                "Writing prompt: “Write a case report about one object you saw. What story does it tell?”",
            ]),
        ]
    elif m["slug"] == "museum":
        out.append(Paragraph("Ways to run the mission", st["h2"]))
        out.append(Paragraph(
            "The mission works in the classroom on its own, and it works even better paired with a "
            "visit to any history museum.", st["body"]))
        plan = [
            ("In the classroom", [
                "One episode a day as a 5-minute lesson starter, or all seven in one 45-minute class.",
                "Print a decoder for each student (cardstock works best) and the Code Keeper Log.",
                "Practice with the code 15 · 9 · 9 · 20 · 9 · 22 and key A = 5. The answer is KEEPER.",
            ]),
            ("With a museum visit", [
                "Watch Case Files 01 and 02 before the trip so students know how the decoder works.",
                "Use the Museum Hunt sheet at any history museum. Students look for the same kinds of "
                "objects they saw in the episodes.",
                "Challenge: turn a year on a museum label into a key number, the way Handler does.",
            ]),
            ("After the mission", [
                "Watch Case File 07 together and reveal the passphrase.",
                "Hand out Mission Complete certificates (free on secretcodesociety.com).",
                "Writing prompt: “Write a case report about one object you saw. What story does it tell?”",
            ]),
        ]
    else:
        out.append(Paragraph("Ways to run the mission", st["h2"]))
        out.append(Paragraph(
            "The mission works in the classroom on its own, and pairs well with a trip to any zoo, "
            "aquarium or nature center.", st["body"]))
        plan = [
            ("In the classroom", [
                "One episode a day as a 5-minute lesson starter, or all seven in one 45-minute class.",
                "Print a decoder for each student (cardstock works best) and the Code Keeper Log.",
                "Practice with the code 15 · 9 · 9 · 20 · 9 · 22 and key A = 5. The answer is KEEPER.",
            ]),
            ("With a zoo visit", [
                "Watch Zoo Files 01 and 02 before the trip so students know how the decoder works.",
                "Use the Zoo Observation sheet. Students look for the seven animals, or similar ones, "
                "and record an adaptation they can see.",
                "Challenge: turn a number on a zoo sign into a key number, the way Keeper Wren does.",
            ]),
            ("After the mission", [
                "Watch Zoo File 07 together and reveal the mission: SAVE ANIMALS.",
                "Hand out Mission Complete certificates (free on secretcodesociety.com).",
                "Action project: choose one thing your class can do to help animals and make a plan.",
            ]),
        ]
    for head, items in plan:
        out.append(Paragraph(head, st["h3"]))
        out += bullets(items, st)
    return out


def hunt(m, edition, st):
    out = []
    if m.get("hunt"):
        out.append(Paragraph(m["hunt"][0], st["h1"]))
        out.append(Paragraph("Code Keeper: ______________________________ &nbsp;&nbsp; Team: ______________", st["body"]))
        out.append(Spacer(1, 6))
        rows = m["hunt"][1]
    elif m["slug"] == "museum":
        title = "Gallery Hunt" if edition == "jmdavis" else "Museum Hunt"
        out.append(Paragraph(f"{title}: Field Notes", st["h1"]))
        out.append(Paragraph("Code Keeper: ______________________________ &nbsp;&nbsp; Team: ______________", st["body"]))
        out.append(Spacer(1, 6))
        if edition == "jmdavis":
            rows = [
                ("Mason Hotel panel", "In what year did J.M. and Addie Davis come to Claremore?"),
                ("Stein collection", "Find a stein with a picture on it. What does the picture show?"),
                ("World War I posters", "Find a poster with the year 1917. What does it ask people to do?"),
                ("John Rogers statues", "Write the name of one statue and the story you think it tells."),
                ("Music boxes", "Find the music box made in 1888. How many tunes does it play?"),
                ("Cherokee exhibit", "Find Sequoyah. What did he create for the Cherokee language?"),
                ("Outlaw & lawman gallery", "Find a badge. Sketch it in the space below."),
            ]
        else:
            rows = [
                ("Something old", "Find an object more than 100 years old. What is it, and how old?"),
                ("A poster or sign", "Find a poster or sign from the past. What does it ask people to do?"),
                ("A statue", "Find a statue or carving. What story do you think it tells?"),
                ("Something musical", "Find an object that makes music. How do you think it works?"),
                ("Another way to write", "Find writing in another language or script. Where is it from?"),
                ("Records and evidence", "Find a record, ledger, map or letter. What can it teach us?"),
                ("Make a key", "Find a year on any label. Make a key number from it, Handler-style."),
            ]
    else:
        out.append(Paragraph("Zoo Observation: Field Notes", st["h1"]))
        out.append(Paragraph("Code Keeper: ______________________________ &nbsp;&nbsp; Team: ______________", st["body"]))
        out.append(Spacer(1, 6))
        rows = [
            ("Giraffe", "How does its long neck help it? Watch how it eats."),
            ("Octopus or sea animal", "How does it hide or move? Draw what you see."),
            ("Elephant", "Count the jobs you see the trunk doing."),
            ("Bees or insects", "How do insects work together? What are they doing?"),
            ("Sloth or tree animal", "How does it hold on? How fast does it move?"),
            ("Owl or night animal", "What helps it see or hear in the dark?"),
            ("Tortoise or reptile", "How does its shell or skin protect it?"),
        ]
    data = [[Paragraph(f"<b>{a}</b>", st["cellb"]), Paragraph(b, st["cell"]), ""] for a, b in rows]
    t = Table(data, colWidths=[1.45 * inch, 2.35 * inch, W - 2 * M - 3.8 * inch],
              rowHeights=[0.96 * inch] * len(rows))
    t.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.8, INK),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("BACKGROUND", (0, 0), (0, -1), PAPER),
        ("LEFTPADDING", (0, 0), (-1, -1), 6), ("TOPPADDING", (0, 0), (-1, -1), 6),
    ]))
    out.append(t)
    return out


def agent_log(m, st):
    out = [Paragraph("Code Keeper Log", st["h1"]),
           Paragraph(f"Mission {m['mission_no']}: {m['mission']} &nbsp;&nbsp;•&nbsp;&nbsp; "
                     "Code Keeper: ______________________________", st["body"]),
           Paragraph("For each episode, write the key number, set your dial so A lines up with it, "
                     "then write the letter that sits above each number.", st["small"]),
           Spacer(1, 8)]
    rows = []
    for i, e in enumerate(m["episodes"], 1):
        rows.append([Paragraph(f"<b>{m['file_label']} {i:02d}</b><br/>{e['title']}", st["cell"]),
                     Paragraph("A = ____", st["type"]),
                     Boxes(e["code"], size=24)])
    t = Table(rows, colWidths=[1.75 * inch, 0.95 * inch, W - 2 * M - 2.7 * inch],
              rowHeights=[0.72 * inch] * 7)
    t.setStyle(TableStyle([
        ("LINEBELOW", (0, 0), (-1, -1), 0.6, colors.HexColor("#b8ab8f")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))
    out.append(t)
    out.append(Spacer(1, 14))
    out.append(Paragraph("Final passphrase", st["h2"]))
    out.append(Paragraph(m["passphrase_rule"], st["body"]))
    n = len(m["passphrase"].replace(" ", ""))
    out.append(Boxes([""] * n, size=30))
    return out


def answer_key(m, st, edition="site"):
    out = [Paragraph("Answer key", st["h2"])]
    data = [[Paragraph("<b>Episode</b>", st["cellb"]), Paragraph("<b>Key</b>", st["cellb"]),
             Paragraph("<b>Code</b>", st["cellb"]), Paragraph("<b>Answer</b>", st["cellb"])]]
    for i, e in enumerate(m["episodes"], 1):
        data.append([Paragraph(f"{i:02d} {e['title']}", st["cell"]), Paragraph(f"A = {e['key']}", st["cell"]),
                     Paragraph(" · ".join(map(str, e["code"])), st["cell"]),
                     Paragraph(f"<b>{e['word']}</b>", st["cellb"])])
    t = Table(data, colWidths=[2.3 * inch, 0.75 * inch, 2.4 * inch, W - 2 * M - 5.45 * inch])
    t.setStyle(TableStyle([
        ("LINEBELOW", (0, 0), (-1, -1), 0.5, colors.HexColor("#b8ab8f")),
        ("BACKGROUND", (0, 0), (-1, 0), PAPER), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))
    out.append(t)
    out.append(Spacer(1, 4))
    out.append(Paragraph(f"Passphrase: <b>{m['passphrase']}</b>. {m['passphrase_rule']}", st["body"]))
    if m["slug"] == "museum" and edition == "jmdavis":
        out.append(Paragraph("Gallery Hunt answers (J.M. Davis edition): 1916; the 1888 music box plays "
                             "six tunes; Sequoyah created the Cherokee syllabary. Other answers vary.",
                             st["small"]))
    return out


def build_guide(m, edition, path):
    st = styles(m["accent"])
    A = st["A"]
    venue = ("the J.M. Davis Arms &amp; Historical Museum, Claremore, Oklahoma"
             if edition == "jmdavis" else None)

    def page(c, doc):
        c.saveState()
        c.setFillColor(A); c.rect(0, H - 10, W, 10, fill=1, stroke=0)
        c.setFont("MontXB", 7.5); c.setFillColor(MUTED)
        c.drawString(M, 0.45 * inch, f"SECRET CODE SOCIETY  •  MISSION {m['mission_no']}: "
                     f"{m['mission'].upper()}  •  EDUCATOR GUIDE")
        c.drawRightString(W - M, 0.45 * inch, f"secretcodesociety.com   {doc.page}")
        c.restoreState()

    def cover(c, doc):
        c.saveState()
        c.setFillColor(INK); c.rect(0, H - 4.6 * inch, W, 4.6 * inch, fill=1, stroke=0)
        c.setFillColor(A); c.rect(0, H - 4.6 * inch - 8, W, 8, fill=1, stroke=0)
        c.setFont("MontXB", 10); c.setFillColor(BRASS)
        c.drawString(M, H - 0.9 * inch, "SECRET CODE SOCIETY  •  EDUCATOR GUIDE")
        c.setFillColor(colors.HexColor("#f2e6c9"))
        maxw = W - 2 * M - 2.55 * inch
        fs = 44
        while pdfmetrics.stringWidth(m["mission"], "Anton", fs) > maxw and fs > 30: fs -= 1
        c.setFont("Anton", fs)
        c.drawString(M, H - 1.75 * inch, f"Mission {m['mission_no']}:")
        c.drawString(M, H - 1.75 * inch - fs * 1.15, m["mission"])
        c.setFont("MontSB", 13); c.setFillColor(BRASS)
        line = m["series"] + (f", presented by {m['presented_by']}" if m.get("presented_by") else "")
        c.drawString(M, H - 2.95 * inch, line)
        c.setFont("Mont", 11); c.setFillColor(colors.HexColor("#d8cdb3"))
        c.drawString(M, H - 3.35 * inch, f"Hosted by {m['host']}  •  Grades 2–5")
        c.drawString(M, H - 3.62 * inch, "7 episodes, under 1 minute each")
        if venue:
            c.setFont("MontXB", 10); c.setFillColor(BRASS)
            c.drawString(M, H - 4.1 * inch, "SCHOOL VISIT EDITION: J.M. DAVIS ARMS & HISTORICAL MUSEUM")
        img = S + m.get("host_img", "img/handler.jpg" if m["slug"] == "museum" else "img/keeper_wren.jpg")
        r = 1.15 * inch
        c.drawImage(img, W - M - 2 * r, H - 3.55 * inch, 2 * r, 2 * r, mask="auto")
        c.setStrokeColor(BRASS); c.setLineWidth(3); c.rect(W - M - 2 * r, H - 3.55 * inch, 2 * r, 2 * r)
        c.setFillColor(colors.HexColor("#f6eed9")); c.rect(0, 0, W, 0.9 * inch, fill=1, stroke=0)
        c.setFont("MontXB", 8); c.setFillColor(MUTED)
        c.drawString(M, 0.45 * inch, "Free for home and classroom use  •  secretcodesociety.com  •  info@secretcodesociety.com")
        c.restoreState()

    doc = BaseDocTemplate(path, pagesize=letter, leftMargin=M, rightMargin=M,
                          topMargin=0.75 * inch, bottomMargin=0.8 * inch,
                          title=f"Secret Code Society, Mission {m['mission_no']}: {m['mission']}, Educator Guide",
                          author="Secret Code Society")
    fr_cover = Frame(M, 0.9 * inch, W - 2 * M, H - 4.6 * inch - 1.2 * inch, id="c")
    fr = Frame(M, 0.75 * inch, W - 2 * M, H - 1.55 * inch, id="f")
    doc.addPageTemplates([PageTemplate("cover", [fr_cover], onPage=cover),
                          PageTemplate("page", [fr], onPage=page)])
    s = [NextPageTemplate("page")]

    # cover body
    s.append(Paragraph("The mission", st["h2"]))
    s.append(Paragraph(m["story"], st["body"]))
    if venue:
        s.append(Paragraph(f"This edition is written for school groups visiting {venue}, where the "
                           "episodes were filmed.", st["body"]))
    quick = [["What students do", "Watch, decode, discuss, and close the case"],
             ["Time", "5 minutes per episode, or one 45-minute class"],
             ["Materials", "A printable decoder (free online), a pencil, and the Code Keeper Log in this guide"],
             ["Watch", "youtube.com/@SecretCodeSociety"],
             ["Access", "Closed captions on every episode; pause and replay as often as needed"]]
    t = Table([[Paragraph(f"<b>{a}</b>", st["cellb"]), Paragraph(b, st["cell"])] for a, b in quick],
              colWidths=[1.5 * inch, W - 2 * M - 1.5 * inch])
    t.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, -1), 0.5, colors.HexColor("#b8ab8f")),
                           ("VALIGN", (0, 0), (-1, -1), "TOP")]))
    s.append(Spacer(1, 4)); s.append(t)
    s.append(PageBreak())

    # how it works
    s.append(Paragraph("How the mission works", st["h1"]))
    s.append(Rule(A))
    s.append(Paragraph(
        f"Each episode is under a minute. {m['host']} shares one true story, hides a key number in "
        "a fact, then shows a coded clue. Students set their decoders to the key and decode a word. "
        "That word names the next stop. After seven episodes, the decoded words reveal the final "
        "passphrase.", st["body"]))
    s.append(Paragraph("Using the decoder", st["h2"]))
    s += bullets([
        "The outer ring has the letters A to Z. The inner wheel has the numbers 1 to 26.",
        "Turn the inner wheel until the key number sits right under the letter A. That is what "
        "“A = 5” means.",
        "For each number in the code, find it on the inner wheel and write the letter above it.",
    ], st)
    s.append(Paragraph("Worked example, key A = 5:", st["h3"]))
    s.append(Boxes([15, 9, 9, 20, 9, 22], size=28, show_letters="KEEPER"))
    s.append(Paragraph("With A over 5, the letter over 15 is K, over 9 is E, over 20 is P, and over 22 is R.",
                       st["small"]))
    s.append(Paragraph("No decoder handy? Write A to Z in a row, then write the numbers under it, "
                       "starting with the key under A and wrapping from 26 back to 1.", st["small"]))
    s.append(Paragraph("Learning goals", st["h2"]))
    s += bullets(m["goals"], st)
    s.append(PageBreak())

    # episodes
    s.append(Paragraph("Episode guide", st["h1"]))
    s.append(Rule(A))
    for i, e in enumerate(m["episodes"], 1):
        block = [Paragraph(f"{m['file_label']} {i:02d}: {e['title']}", st["h3"]),
                 Paragraph(e["about"], st["body"]),
                 Paragraph(f"<b>Key number:</b> {e['number']} &nbsp; <b>Code:</b> "
                           f"<font name='Type'>{' · '.join(map(str, e['code']))}</font> &nbsp; "
                           f"<b>Answer:</b> {e['word']}", st["body"]),
                 Paragraph("<b>Talk about it:</b> " + " &nbsp;•&nbsp; ".join(e["qs"]), st["small"]),
                 Spacer(1, 6)]
        s.append(KeepTogether(block))
    s.append(Spacer(1, 10))

    s.append(Paragraph("Notes for educators", st["h2"]))
    for head, txt in m["sensitivity"]:
        s.append(Paragraph(f"<b>{head}.</b> {txt}", st["notes"]))
    s.append(Spacer(1, 6))
    if edition == "jmdavis":
        s.append(PageBreak())
    s += visit_plan(m, edition, st)
    s.append(PageBreak())

    s += agent_log(m, st)
    s.append(PageBreak())
    s += hunt(m, edition, st)
    s.append(PageBreak())

    s.append(Paragraph("Extension activities", st["h1"]))
    s.append(Rule(A))
    s += bullets([
        "<b>Make your own clue.</b> Pick a secret word and a key number from a true fact you "
        "learned. Encode it and trade with a partner.",
        "<b>Spot the pattern.</b> With A = 1, every letter's number is its place in the alphabet. "
        "What happens to each number when the key goes up by one? Why does 27 wrap back to 1?",
        "<b>Codes in history.</b> Research one real code or writing system and present how it worked "
        "and who used it.",
        m.get("extension") or ("<b>Object stories.</b> Choose an object from home that is older than you. Write its museum "
         "label: what it is, when it was made, and the story it tells."
         if m["slug"] == "museum" else
         "<b>Adaptation design.</b> Invent an animal for your schoolyard. Give it three adaptations "
         "and explain how each one helps it survive."),
    ], st)
    s.append(Spacer(1, 8))
    s += answer_key(m, st, edition)
    s.append(Spacer(1, 8))
    s.append(Paragraph("More missions, printable decoders and certificates: secretcodesociety.com. "
                       "Questions or a school group request: info@secretcodesociety.com.", st["small"]))
    doc.build(s)


def build_certificate(m, path):
    from reportlab.lib.pagesizes import landscape
    c_w, c_h = landscape(letter)
    from reportlab.pdfgen import canvas
    A = colors.HexColor(m["accent"])
    c = canvas.Canvas(path, pagesize=(c_w, c_h))
    c.setTitle(f"Secret Code Society Mission {m['mission_no']} certificate")
    c.setFillColor(colors.HexColor("#fbf6ea")); c.rect(0, 0, c_w, c_h, fill=1, stroke=0)
    c.setStrokeColor(INK); c.setLineWidth(3); c.rect(0.45 * inch, 0.45 * inch, c_w - 0.9 * inch, c_h - 0.9 * inch)
    c.setStrokeColor(BRASS); c.setLineWidth(1.5); c.rect(0.6 * inch, 0.6 * inch, c_w - 1.2 * inch, c_h - 1.2 * inch)
    c.setFillColor(A); c.rect(0.6 * inch, c_h - 1.35 * inch, c_w - 1.2 * inch, 0.12 * inch, fill=1, stroke=0)
    c.setFont("MontXB", 12); c.setFillColor(MUTED)
    c.drawCentredString(c_w / 2, c_h - 1.75 * inch, "SECRET CODE SOCIETY")
    c.setFont("Anton", 50); c.setFillColor(INK)
    c.drawCentredString(c_w / 2, c_h - 2.6 * inch, "MISSION COMPLETE")
    c.setFont("Mont", 14); c.setFillColor(INK)
    c.drawCentredString(c_w / 2, c_h - 3.15 * inch, "This certifies that Code Keeper")
    c.setStrokeColor(INK); c.setLineWidth(1); c.line(c_w / 2 - 3 * inch, c_h - 4.05 * inch, c_w / 2 + 3 * inch, c_h - 4.05 * inch)
    c.setFont("Mont", 14)
    c.drawCentredString(c_w / 2, c_h - 4.55 * inch,
                        f"cracked every code in Mission {m['mission_no']}: {m['mission']}")
    c.setFont("MontSB", 12); c.setFillColor(MUTED)
    sub = m["series"] + (f", presented by {m['presented_by']}" if m.get("presented_by") else "")
    c.drawCentredString(c_w / 2, c_h - 4.9 * inch, sub)
    c.setFont("Type", 22); c.setFillColor(A)
    c.drawCentredString(c_w / 2, c_h - 5.6 * inch, f"PASSPHRASE: {m['passphrase']}")
    c.setFont("Mont", 11); c.setFillColor(INK)
    y = 1.25 * inch
    c.line(1.3 * inch, y, 4.3 * inch, y); c.drawString(1.3 * inch, y - 16, "Date")
    c.line(c_w - 4.3 * inch, y, c_w - 1.3 * inch, y)
    c.drawString(c_w - 4.3 * inch, y - 16, f"{m['host']}, Secret Code Society")
    img = S + m.get("host_img", "img/handler.jpg" if m["slug"] == "museum" else "img/keeper_wren.jpg")
    c.drawImage(img, c_w / 2 - 0.55 * inch, 0.8 * inch, 1.1 * inch, 1.1 * inch, mask="auto")
    c.showPage(); c.save()


if __name__ == "__main__":
    out = sys.argv[1]
    if len(sys.argv) > 2 and sys.argv[2] == "library":
        build_guide(LIBRARY, "site", f"{out}/mission-3-library-educator-guide.pdf")
        build_certificate(LIBRARY, f"{out}/mission-3-certificate.pdf")
        print("built library")
        sys.exit()
    build_guide(MUSEUM, "jmdavis", f"{out}/SCS_Mission1_Educator_Guide_JM_Davis_Visit.pdf")
    build_guide(MUSEUM, "site", f"{out}/mission-1-museum-educator-guide.pdf")
    build_guide(ZOO, "site", f"{out}/mission-2-zoo-educator-guide.pdf")
    build_certificate(MUSEUM, f"{out}/mission-1-certificate.pdf")
    build_certificate(ZOO, f"{out}/mission-2-certificate.pdf")
    print("built")
