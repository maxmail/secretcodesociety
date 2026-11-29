"""Generates the mission and educator pages. Run from the site folder: python3 _build_pages.py"""
import hashlib
import html

def h(w):
    return hashlib.sha256(("scs:" + w).encode()).hexdigest()[:16]

CUR = ' aria-current="page"'


def header(current, bg, body_class=""):
    nav = [("/#missions", "Missions", "missions"), ("/#try", "Try the decoder", "try"),
           ("/educators/", "Educators", "educators"), ("/#venues", "For venues", "venues")]
    links = "\n".join(
        f'        <a href="{u}"{CUR if k == current else ""}>{t}</a>' for u, t, k in nav)
    return links

HEAD = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="{og}">
<link rel="icon" href="/img/favicon.png">
<link rel="stylesheet" href="/css/site.css">
<script defer src="/_vercel/insights/script.js"></script>
</head>
<body class="{body_class}">
"""

TOP = """  <div class="wrap">
    <div class="top">
      <a class="mark" href="/"><img src="/img/handler.jpg" alt="">Secret Code Society</a>
      <nav aria-label="Main">
{links}
      </nav>
    </div>
"""

FOOT = """
<footer>
  <div class="wrap">
    <div>&copy; <span id="yr">2026</span> Secret Code Society, a Choice Pursuits Technologies project &middot; <a href="/educators/">Educators</a> &middot; <a href="https://www.youtube.com/@SecretCodeSociety" rel="noopener">YouTube</a></div>
    <div><a href="mailto:info@secretcodesociety.com">info@secretcodesociety.com</a></div>
  </div>
</footer>
<script>document.getElementById("yr").textContent=new Date().getFullYear();</script>
{scripts}</body>
</html>
"""

MISSIONS = [
    {
        "slug": "museum", "no": 1, "name": "The Missing Ledger", "series": "The Museum Files",
        "host": "Handler", "host_img": "/img/handler.jpg", "bg": "/img/caseboard.jpg", "label": "Case file",
        "body_class": "",
        "lede": "A guest ledger from 1929 has vanished from a history museum, and a villain called The Eraser "
                "is wiping history away one page at a time. Seven episodes, filmed at a real history museum "
                "in Oklahoma.",
        "host_line": "Your briefing officer: Handler",
        "presented": None,
        "pass": "HISTORY", "pass_rule": "Write the first letter of every word you decoded, in order.",
        "files": [
            ("The Missing Ledger", "A 1929 hotel lobby and the clue that starts it all.", "HOTEL"),
            ("The Coffee Shop Clue", "A note tucked inside a family-size stein.", "INN"),
            ("The Wartime Code", "How cracking one telegram changed history.", "SPY"),
            ("Stories in Plaster", "Little statues that told big stories.", "TALE"),
            ("The Secret Song", "A music box with a code in its pins.", "OCTAVE"),
            ("The Written Code", "Sequoyah and the gift of writing.", "READ"),
            ("Case Closed", "The ledger is found, and the passphrase is yours.", "YOU"),
        ],
        "guide": "/downloads/mission-1-museum-educator-guide.pdf",
        "cert": "/downloads/mission-1-certificate.pdf",
    },
    {
        "slug": "zoo", "no": 2, "name": "The Missing Field Guide", "series": "The Zoo Files",
        "host": "Keeper Wren", "host_img": "/img/keeper_wren.jpg", "bg": "/img/zoo-caseboard.jpg",
        "label": "Zoo file", "body_class": "zoo",
        "lede": "The keepers' field guide, every page they ever wrote about the animals, has disappeared. "
                "Keeper Wren needs agents to crack codes hidden in true animal facts before The Eraser wipes "
                "them away.",
        "host_line": "Your guide: Keeper Wren",
        "presented": "Presented by Zoos4You",
        "pass": "SAVE ANIMALS",
        "pass_rule": "Write the first letter of every word you decoded, in order. Then put the final word in front.",
        "files": [
            ("The Missing Field Guide", "A giraffe's neck holds the first number.", "AQUARIUM"),
            ("Eight Arms", "The clever octopus and its three hearts.", "NOSE"),
            ("The Giant's Nose", "Elephants, trunks and a very long wait for a baby.", "INSECTS"),
            ("The Waggle Dance", "Honeybees talk in a secret dance.", "MOTH"),
            ("Slow and Steady", "Sloths, green fur and tiny moths.", "AWAKE"),
            ("Eyes in the Dark", "Owls, silent wings and a 270-degree turn.", "LIFE"),
            ("Case Closed", "The field guide is found, and the mission is revealed.", "SAVE"),
        ],
        "guide": "/downloads/mission-2-zoo-educator-guide.pdf",
        "cert": "/downloads/mission-2-certificate.pdf",
    },
    {
        "slug": "library", "no": 3, "name": "The Book of Lost Codes", "series": "The Library Files",
        "host": "Librarian Quill", "host_img": "/img/quill.jpg", "bg": "/img/library-caseboard.jpg",
        "label": "Library file", "body_class": "library",
        "lede": "The rarest book in the Old Oak Library has vanished from its glass case, and the only clue is "
                "a dog-eared bookmark. Librarian Quill and Hoot the owl need agents to crack codes hidden in "
                "how libraries really work.",
        "host_line": "Your guide: Librarian Quill",
        "presented": None,
        "pass": "BORROW RETURN",
        "pass_rule": "Write the first letter of every word you decoded, in order. Then add the final word at the end.",
        "files": [
            ("The Missing Bookmark", "A rare book vanishes, leaving one dog-eared bookmark.", "BADGE"),
            ("The Number Trail", "Call numbers lead the way to the ocean shelf.", "OCEANS"),
            ("Fact or Fiction?", "A pirate story and the two halves of every library.", "REAL"),
            ("The Catalog Clue", "Card catalogs, search screens and the 13-digit ISBN.", "RECORD"),
            ("Ask the Expert", "The reference desk, and a wise owl named Hoot.", "OWL"),
            ("The Oldest Secret", "Clay tablets, scrolls and the printing press.", "WRITING"),
            ("Case Closed", "The book comes back, and the passphrase is yours.", "RETURN"),
        ],
        "guide": "/downloads/mission-3-library-educator-guide.pdf",
        "cert": "/downloads/mission-3-certificate.pdf",
    },
]


def mission_page(m):
    e = html.escape
    title = f"Mission {m['no']}: {m['name']} | Secret Code Society"
    desc = f"{m['series']} with {m['host']}: seven short episodes, a free decoder, an answer checker and a free educator guide."
    out = HEAD.format(title=e(title), desc=e(desc), og=m["host_img"], body_class=m["body_class"])
    out += f'<header class="phero" style="--bg:url({m["bg"]})">\n'
    out += TOP.format(links=header("missions", m["bg"]))
    pres = f'\n        <span class="presented">{m["presented"]}</span>' if m["presented"] else ""
    out += f"""    <div class="phero-inner">
      <div>
        <p class="crumb"><a href="/#missions">Missions</a> / Mission {m['no']}</p>
        <h1><small>MISSION {m['no']} &middot; {e(m['series']).upper()}</small>{e(m['name'])}</h1>{pres}
        <p class="lede">{e(m['lede'])}</p>
        <div class="actions" style="display:flex;gap:.9rem;flex-wrap:wrap;margin-top:1.6rem">
          <a class="btn btn-primary" href="https://www.youtube.com/@SecretCodeSociety" rel="noopener">Watch the episodes</a>
          <a class="btn btn-ghost" href="/downloads/secret-code-society-decoder.pdf" download>Download the decoder</a>
        </div>
      </div>
      <div class="host">
        <img src="{m['host_img']}" alt="{e(m['host'])}, host of {e(m['series'])}" width="640" height="640">
        <p>{e(m['host_line'])}</p>
      </div>
    </div>
  </div>
</header>

<main>
<section class="season" aria-labelledby="files-h">
  <div class="wrap">
    <h2 id="files-h">The {len(m['files'])} {m['label'].lower()}s</h2>
    <p class="intro">Watch them in order. Each one ends with a coded clue, and the answer tells you where to search next.</p>
    <ol class="files">
"""
    for i, (t, d, _) in enumerate(m["files"], 1):
        out += f'      <li><span class="n">{m["label"]} {i:02d}</span><strong>{e(t)}</strong>{e(d)}</li>\n'
    out += """    </ol>
  </div>
</section>

<section class="lab" aria-labelledby="check-h">
  <div class="wrap">
    <h2 id="check-h">Check your work, agent</h2>
    <p class="intro">Decoded a clue? Check it here. Your answers stay on your device.</p>
    <div class="checkers">
      <div class="card">
        <h3>Check a clue</h3>
        <form data-check="" data-ok="Correct! That word points to your next stop." data-no="Not quite. Check the key number and count again.">
          <label for="ep">Episode</label>
          <select id="ep">
"""
    for i, (t, _, w) in enumerate(m["files"], 1):
        out += f'            <option value="{h(w)}">{m["label"]} {i:02d}: {e(t)}</option>\n'
    pw = m["pass"].replace(" ", "")
    out += f"""          </select>
          <div class="answer">
            <label class="sr" for="clue">Your decoded word</label>
            <input id="clue" autocomplete="off" maxlength="16" placeholder="Decoded word">
            <button type="submit">Check</button>
          </div>
        </form>
        <div class="status" role="status"></div>
      </div>
      <div class="card">
        <h3>Final passphrase</h3>
        <p style="font-family:var(--body);margin-top:0">{e(m['pass_rule'])}</p>
        <form data-check="{h(pw)}" data-ok="Mission complete! Print your certificate below." data-no="Not yet. Check each decoded word and try again.">
          <div class="answer">
            <label class="sr" for="pass">Passphrase</label>
            <input id="pass" autocomplete="off" maxlength="20" placeholder="Passphrase">
            <button type="submit">Close the case</button>
          </div>
        </form>
        <div class="status" role="status"></div>
      </div>
    </div>

    <h2 style="margin-top:4rem">Your mission kit</h2>
    <div class="kit">
      <a href="/downloads/secret-code-society-decoder.pdf" download><strong>Decoder</strong><span>Print on cardstock, cut out both wheels and join them with a paper brad.</span><em>PDF &middot; 2 pages</em></a>
      <a href="{m['cert']}" download><strong>Certificate</strong><span>Solved the passphrase? Print your Mission Complete certificate.</span><em>PDF &middot; 1 page</em></a>
      <a href="{m['guide']}" download><strong>Educator guide</strong><span>Lesson plan, discussion questions, Agent Log, field-trip sheet and answer key.</span><em>PDF &middot; 7 pages</em></a>
    </div>
  </div>
</section>
</main>
"""
    out += FOOT.format(scripts='<script src="/js/checker.js"></script>\n')
    return out


def educators_page():
    e = html.escape
    out = HEAD.format(title="Free educator guides | Secret Code Society",
                      desc="Free educator guides for Secret Code Society missions: lesson plans, discussion questions, "
                           "student Agent Logs, field-trip sheets and answer keys for grades 3 to 8.",
                      og="/img/handler.jpg", body_class="")
    out += '<header class="phero" style="--bg:url(/img/caseboard.jpg)">\n'
    out += TOP.format(links=header("educators", ""))
    out += """    <div class="phero-inner">
      <div>
        <p class="crumb"><a href="/">Home</a> / Educators</p>
        <h1><small>FREE FOR CLASSROOMS &middot; GRADES 3&ndash;8</small>Educator guides</h1>
        <p class="lede">Every mission comes with a free guide you can print and teach from tomorrow. Episodes are under a minute each, so a mission fits one class period or a week of lesson starters.</p>
      </div>
      <div class="host">
        <img src="/img/decoder.jpg" alt="A gold 3D-printed Secret Code Society decoder wheel" width="900" height="900">
        <p>One decoder works for every mission</p>
      </div>
    </div>
  </div>
</header>

<main>
<section aria-labelledby="guides-h">
  <div class="wrap">
    <h2 id="guides-h">Choose a guide</h2>
    <p class="intro">Each guide includes the same seven tools.</p>
    <ul class="intro" style="columns:2;max-width:760px;padding-left:1.1rem">
      <li>How the mission works</li><li>Decoder how-to with a worked example</li>
      <li>Learning goals</li><li>Episode-by-episode guide</li>
      <li>Discussion questions</li><li>Student Agent Log</li>
      <li>Field-trip sheet and answer key</li>
    </ul>
    <div class="guides">
      <div class="guide" style="--m:#b3261e">
        <span class="tag">Mission 1 &middot; The Museum Files &middot; with Handler</span>
        <h3>The Missing Ledger</h3>
        <ul>
          <li>History: hotels and travel, World War I and codebreaking, 1800s family life, Sequoyah and the Cherokee syllabary</li>
          <li>Math: last two digits, adding digits, counting around a circle</li>
          <li>Pairs with a visit to any history museum</li>
        </ul>
        <div class="actions">
          <a class="btn btn-primary" href="/downloads/mission-1-museum-educator-guide.pdf" download>Download the guide</a>
          <a class="btn btn-ghost" href="/missions/museum/">Mission page</a>
        </div>
      </div>
      <div class="guide" style="--m:#2f6b3a">
        <span class="tag">Mission 2 &middot; The Zoo Files &middot; with Keeper Wren</span>
        <h3>The Missing Field Guide</h3>
        <ul>
          <li>Science: animal adaptations, behavior and life cycles across seven animals</li>
          <li>Math: counting, months, degrees and years, and adding digits</li>
          <li>Pairs with a trip to any zoo, aquarium or nature center</li>
        </ul>
        <div class="actions">
          <a class="btn btn-primary" href="/downloads/mission-2-zoo-educator-guide.pdf" download>Download the guide</a>
          <a class="btn btn-ghost" href="/missions/zoo/">Mission page</a>
        </div>
      </div>
      <div class="guide" style="--m:#1f4e8c">
        <span class="tag">Mission 3 &middot; The Library Files &middot; with Librarian Quill</span>
        <h3>The Book of Lost Codes</h3>
        <ul>
          <li>Library skills: library cards, call numbers, fiction and nonfiction, the catalog and the reference desk</li>
          <li>History: clay tablets, scrolls, the printing press and Ben Franklin's lending library</li>
          <li>Pairs with a visit to any school or public library</li>
        </ul>
        <div class="actions">
          <a class="btn btn-primary" href="/downloads/mission-3-library-educator-guide.pdf" download>Download the guide</a>
          <a class="btn btn-ghost" href="/missions/library/">Mission page</a>
        </div>
      </div>
    </div>
  </div>
</section>

<section class="lab" aria-labelledby="run-h">
  <div class="wrap">
    <h2 id="run-h">Three ways to run a mission</h2>
    <div class="steps">
      <div class="step"><h3 style="color:var(--ink)">Lesson starters</h3><p style="color:#5a4f3c">Play one episode a day. Students decode the clue in their Agent Log while you take attendance.</p></div>
      <div class="step"><h3 style="color:var(--ink)">One class period</h3><p style="color:#5a4f3c">Watch all seven episodes in about 45 minutes, decoding as you go, and finish with the passphrase.</p></div>
      <div class="step"><h3 style="color:var(--ink)">Field trip</h3><p style="color:#5a4f3c">Watch episodes 1 and 2 before the trip, then use the field-trip sheet on site to find the real objects, animals and shelves.</p></div>
    </div>
    <p style="margin-top:2.5rem"><a class="btn btn-primary" href="/downloads/secret-code-society-decoder.pdf" download>Download the decoder</a></p>
  </div>
</section>

<section aria-labelledby="faq-h">
  <div class="wrap">
    <h2 id="faq-h">Questions from educators</h2>
    <dl class="faq">
      <dt>Is it free?</dt>
      <dd>Yes. The episodes, decoder, guides and certificates are free for home and classroom use.</dd>
      <dt>What grades is it for?</dt>
      <dd>Grades 3 to 8. Younger students can decode in pairs; older students can design their own clues with the extension activities.</dd>
      <dt>Do students need their own decoder?</dt>
      <dd>It helps. Print the two-page decoder on cardstock and join the wheels with a paper brad. Students can also write the alphabet in a row with the numbers underneath.</dd>
      <dt>Are the episodes captioned?</dt>
      <dd>Yes. Every episode has closed captions, and each one is under a minute, so it's easy to pause and replay.</dd>
      <dt>Can you bring a mission to our school group or venue?</dt>
      <dd>We'd love to hear from you. Email <a href="mailto:info@secretcodesociety.com">info@secretcodesociety.com</a>.</dd>
    </dl>
  </div>
</section>
</main>
"""
    out += FOOT.format(scripts="")
    return out


if __name__ == "__main__":
    for m in MISSIONS:
        import os
        os.makedirs(f"missions/{m['slug']}", exist_ok=True)
        open(f"missions/{m['slug']}/index.html", "w").write(mission_page(m))
    open("educators/index.html", "w").write(educators_page())
    print("pages written")
