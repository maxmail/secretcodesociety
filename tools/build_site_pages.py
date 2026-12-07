"""Generates the mission, educator and Keepers pages. Run from the site folder: python3 ../tools/build_site_pages.py
Link-preview images come from ../tools/make_og_images.py."""
import hashlib
import html

def h(w):
    return hashlib.sha256(("scs:" + w).encode()).hexdigest()[:16]

CUR = ' aria-current="page"'
SITE = "https://secretcodesociety.com"


def og(name):
    return f"{SITE}/img/og/{name}.jpg"


def header(current, bg, body_class=""):
    nav = [("/keepers/", "Keepers", "keepers"), ("/#missions", "Missions", "missions"), ("/#try", "Try the decoder", "try"),
           ("/educators/", "Educators", "educators"), ("/#venues", "For venues", "venues"), ("/log/", "My log", "log")]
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
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Secret Code Society">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="{og}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{title}">
<meta name="twitter:card" content="summary_large_image">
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
        "slug": "museum", "embed": True, "playlist": "PLAEHEA8HZM04", "videos": ['xDxtzUY_DQc', 'WJAbFLX9_Lc', 'n2-RgmfZplQ', 'i3AD1rv8S3s', '2WYUSlHqeT0', 'cVArW-B_N_k', 'huJxh79KwjY'], "agent": "handler", "no": 1, "name": "The Missing Ledger", "series": "The Museum Files",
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
        "board": [
            "Good work. Next, we search the old coffee shop where Mr. Davis kept his steins. Open Case File 02.",
            "The Eraser is heading for a wall of World War One posters. Open Case File 03.",
            "Someone has been watching us. Next stop: a gallery of little plaster statues. Open Case File 04.",
            "Every statue has a story. Now listen closely, because the next clue is hidden in a song. Open Case File 05.",
            "The music box gave up its secret. Next, a code that's really a way of writing. Open Case File 06.",
            "One case left, Code Keeper. Let's find that ledger. Open Case File 07.",
            "The ledger is safe, and you're the reason. Now build your passphrase below.",
        ],
        "pass_example": (["CAT", "OWL", "DOG"], "COD"),
        "guide": "/downloads/mission-1-museum-educator-guide.pdf",
        "cert": "/downloads/mission-1-certificate.pdf",
    },
    {
        "slug": "zoo", "embed": True, "playlist": "PLEa-T6icvY2k", "videos": ['XR6eZLalmPw', 'FvtwiVIfEXM', 'jV5isVZn1YY', 'Ih3f8mKtypw', 'KbPQN5Qd_tM', 'YnWEAbov-Wc', 'x2mU25XCbKg'], "agent": "wren", "no": 2, "name": "The Missing Field Guide", "series": "The Zoo Files",
        "host": "Keeper Wren", "host_img": "/img/keeper_wren.jpg", "bg": "/img/zoo-caseboard.jpg",
        "label": "Zoo file", "body_class": "zoo",
        "lede": "The keepers' field guide, every page they ever wrote about the animals, has disappeared. "
                "Keeper Wren needs Code Keepers to crack codes hidden in true animal facts before The Eraser wipes "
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
        "slug": "library", "embed": True, "playlist": "PLT0UrGcZ_Odo", "videos": ['IsiXRgLF4h0', 'ZWsAYXhbP-0', 'NaR3uxRajNI', 'St3C9BWSO-c', 'Til6N6xeg9Q', 'uLjkqzrYze8', 'fsADvBnl1Kg'], "agent": "quill", "no": 3, "name": "The Book of Lost Codes", "series": "The Library Files",
        "host": "Librarian Quill", "host_img": "/img/quill.jpg", "bg": "/img/library-caseboard.jpg",
        "label": "Library file", "body_class": "library",
        "lede": "The rarest book in the Old Oak Library has vanished from its glass case, and the only clue is "
                "a dog-eared bookmark. Librarian Quill and Hoot the owl need Code Keepers to crack codes hidden in "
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


def player_block(playlist, v0, first):
    """Tap-to-load embedded player (see js/player.js). Opens <div class="watch">; caller closes it."""
    e = html.escape
    return f"""    <div class="watch">
      <div class="player" id="player" data-playlist="{playlist}">
        <div class="screen" id="screen">
          <button type="button" class="facade" id="facade" aria-label="Play {e(first)}">
            <img id="poster" src="https://i.ytimg.com/vi/{v0}/hqdefault.jpg" alt="" width="480" height="360">
            <span class="bigplay" aria-hidden="true">&#9654;</span>
          </button>
        </div>
        <p class="nowplaying" id="nowplaying" aria-live="polite">{e(first)}</p>
        <div class="player-actions">
          <button type="button" class="btn btn-primary" id="nextfile">Next file &#9654;</button>
          <a class="btn btn-ghost" id="openyt" href="https://www.youtube.com/watch?v={v0}&amp;list={playlist}" target="_blank" rel="noopener">Open in YouTube</a>
        </div>
        <p class="player-note">Use the full-screen button in the player corner. Tap Decoder to crack the code.</p>
      </div>
"""


def decoder_panel(opts, ok, no):
    """Floating Decoder button and slide-up panel (see js/decoder.js)."""
    return f"""
<button type="button" class="decoder-toggle" id="decoder-toggle" aria-controls="decoder-panel" aria-expanded="false">
  <svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="10" fill="none" stroke="currentColor" stroke-width="2.4"/><circle cx="12" cy="12" r="4" fill="currentColor"/><path d="M12 2v4M12 18v4M2 12h4M18 12h4" stroke="currentColor" stroke-width="2.4"/></svg>
  Decoder
</button>
<aside class="decoder-panel" id="decoder-panel" aria-label="Decoder" hidden>
  <div class="dhead">
    <strong>Decoder</strong>
    <button type="button" class="dclose" aria-label="Close the decoder">&times;</button>
  </div>
  <div class="dbody">
    <div class="dwheel"></div>
    <div class="dcontrols">
      <p class="dhelp">Turn until the key number sits under A. Then read the letter above each number.</p>
      <div class="keyrow">
        <button type="button" class="minus" aria-label="Turn dial back one">&minus;</button>
        <div class="keyval" aria-live="polite">A = 1</div>
        <button type="button" class="plus" aria-label="Turn dial forward one">+</button>
      </div>
      <div>
        <form data-check="" data-ok="{ok}" data-no="{no}">
          <label class="sr" for="ep2">Episode</label>
          <select id="ep2">{opts}</select>
          <div class="answer">
            <label class="sr" for="clue2">Your decoded word</label>
            <input id="clue2" autocomplete="off" autocapitalize="characters" maxlength="16" placeholder="Decoded word">
            <button type="submit">Check</button>
          </div>
        </form>
        <div class="status" role="status"></div>
      </div>
    </div>
  </div>
</aside>
"""


def board_block(m):
    """Interactive case board: one pinned card per file, Handler's note after each solve, passphrase tiles."""
    e = html.escape
    n = len(m["files"])
    out = f"""
    <section class="board" id="board" aria-labelledby="board-h">
      <h2 id="board-h">Your case board</h2>
      <p class="intro">Every clue you crack gets pinned here, with a note from {e(m['host'])} about where to go next. The first letter of each word goes into your passphrase.</p>
      <ol class="pins">
"""
    for i, ((t, _, w), note) in enumerate(zip(m["files"], m["board"]), 1):
        blank = " ".join("_" * len(w))
        out += f"""        <li class="pin" data-h="{h(w)}">
          <span class="n">{m['label']} {i:02d}</span>
          <strong>{e(t)}</strong>
          <span class="word" data-blank="{blank}">{blank}</span>
          <p class="msg" hidden>{e(note)}</p>
          <button type="button" class="check-this">Check this clue</button>
        </li>
"""
    ex_words, ex_pass = m["pass_example"]
    ex = "".join(f'<span class="exw"><b>{w[0]}</b>{w[1:]}</span>' for w in ex_words)
    tiles = "".join(f'<span class="tile" data-h="{h(w)}"><b>?</b><small>{i:02d}</small></span>' for i, (_, _, w) in enumerate(m["files"], 1))
    out += f"""      </ol>
      <div class="phrase">
        <h3>Building the passphrase</h3>
        <p>{e(m['pass_rule'])} Your passphrase has {n} letters, one from each file.</p>
        <div class="example" aria-label="Example with practice words">
          <span class="exlabel">How it works (practice words, not the real answers):</span>
          <div class="exrow">{ex}<span class="arrow" aria-hidden="true">&rarr;</span><span class="expass">{ex_pass}</span></div>
        </div>
        <div class="tiles" aria-label="Your passphrase so far">{tiles}</div>
        <p class="phrase-status" aria-live="polite"></p>
      </div>
    </section>
"""
    return out


def mission_page(m):
    e = html.escape
    title = f"Mission {m['no']}: {m['name']} | Secret Code Society"
    desc = f"{m['series']} with {m['host']}: seven short episodes, a free decoder, an answer checker and a free educator guide."
    out = HEAD.format(title=e(title), desc=e(desc), url=f"{SITE}/missions/{m['slug']}/", og=og("mission-" + m["slug"]), body_class=m["body_class"])
    out += f'<header class="phero" style="--bg:url({m["bg"]})">\n'
    out += TOP.format(links=header("missions", m["bg"]))
    pres = f'\n        <span class="presented">{m["presented"]}</span>' if m["presented"] else ""
    out += f"""    <div class="phero-inner">
      <div>
        <p class="crumb"><a href="/#missions">Missions</a> / Mission {m['no']}</p>
        <h1><small>MISSION {m['no']} &middot; {e(m['series']).upper()}</small>{e(m['name'])}</h1>{pres}
        <p class="lede">{e(m['lede'])}</p>
        <div class="actions" style="display:flex;gap:.9rem;flex-wrap:wrap;margin-top:1.6rem">
          {'<a class="btn btn-primary" href="#files-h">Watch the episodes</a>' if m.get("embed") else f'<a class="btn btn-primary" href="https://www.youtube.com/playlist?list={m["playlist"]}" target="_blank" rel="noopener">Watch the episodes</a>'}
          <a class="btn btn-ghost" href="/downloads/secret-code-society-decoder.pdf" download>Download the decoder</a>
        </div>
        <p class="meet">New here? <a href="/keepers/#{m['agent']}">Watch {e(m['host'])}'s Keeper File</a> to find out why this mission matters.</p>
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
    <p class="intro">{"Watch them in order, right here. Tap any file to play it." if m.get("embed") else "Watch them in order. Tap a file to play it on YouTube; the next one plays after it."} Each one ends with a coded clue, and the answer tells you where to search next.</p>
    <div class="progress" data-progress="{len(m['files'])}" data-final="{h(m['pass'].replace(' ', ''))}" aria-live="polite">
      <div class="progress-bar"><span></span></div>
      <p class="progress-text">0 of {len(m['files'])} clues decoded</p>
    </div>
"""
    if m.get("embed"):
        v0 = m["videos"][0]
        out += player_block(m["playlist"], v0, f"{m['label']} 01: {m['files'][0][0]}")
    out += """    <ol class="files">
"""
    for i, (t, d, _) in enumerate(m["files"], 1):
        url = f"https://www.youtube.com/watch?v={m['videos'][i - 1]}&amp;list={m['playlist']}"
        vid = m["videos"][i - 1]
        if m.get("embed"):
            out += (f'      <li data-h="{h(m["files"][i - 1][2])}"><a href="{url}" target="_blank" rel="noopener" data-vid="{vid}" data-i="{i - 1}" data-title="{m["label"]} {i:02d}: {e(t)}"><span class="n">{m["label"]} {i:02d}</span>'
                    f'<strong>{e(t)}</strong>{e(d)}<span class="play" aria-hidden="true">&#9654; Play</span></a></li>\n')
        else:
            out += (f'      <li data-h="{h(m["files"][i - 1][2])}"><a href="{url}" target="_blank" rel="noopener"><span class="n">{m["label"]} {i:02d}</span>'
                    f'<strong>{e(t)}</strong>{e(d)}<span class="play" aria-hidden="true">&#9654; Watch</span>'
                    f'<span class="sr"> (opens YouTube in a new tab)</span></a></li>\n')
    out += """    </ol>
""" + ("    </div>\n" if m.get("embed") else "") + """  </div>
</section>

<section class="lab" aria-labelledby="check-h">
  <div class="wrap">
    <h2 id="check-h">Check your work, Code Keeper</h2>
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
""" + (board_block(m) if m.get("board") else "") + """
    <details class="hint">
      <summary>Stuck? Get a hint</summary>
      <ol>
        <li>Listen for the <strong>key number</strong> near the end of the episode. Pause and replay if you need to.</li>
        <li>Turn your decoder until that number sits right under the letter <strong>A</strong>.</li>
        <li>For each number on the code card, find it on the number wheel and write down the letter above it.</li>
        <li>Still stuck? Work with a buddy, or try the <a href="/#try">practice clue</a> first.</li>
      </ol>
    </details>

    <h2 style="margin-top:4rem">Your mission kit</h2>
    <div class="kit">
      <a href="/downloads/secret-code-society-decoder.pdf" download><strong>Decoder</strong><span>Print on cardstock, cut out both wheels and join them with a paper brad.</span><em>PDF &middot; 2 pages</em></a>
      <a href="{m['cert']}" download><strong>Certificate</strong><span>Solved the passphrase? Print your Mission Complete certificate.</span><em>PDF &middot; 1 page</em></a>
      <a href="{m['guide']}" download><strong>Educator guide</strong><span>Lesson plan, discussion questions, Code Keeper Log, field-trip sheet and answer key.</span><em>PDF &middot; 7 pages</em></a>
    </div>
  </div>
</section>
</main>
"""
    if m.get("embed"):
        opts = "".join(f'<option value="{h(w)}">{m["label"]} {i:02d}: {e(t)}</option>' for i, (t, _, w) in enumerate(m["files"], 1))
        out += decoder_panel(opts, "Correct! That word points to your next stop.", "Not quite. Check the key number and count again.")
    extra = '<script src="/js/player.js"></script>\n<script src="/js/decoder.js"></script>\n' if m.get("embed") else ""
    if m.get("board"):
        extra += '<script src="/js/board.js"></script>\n'
    out += FOOT.format(scripts='<script src="/js/checker.js"></script>\n' + extra)
    return out


def educators_page():
    e = html.escape
    out = HEAD.format(title="Free educator guides | Secret Code Society",
                      desc="Free educator guides for Secret Code Society missions: lesson plans, discussion questions, "
                           "student Code Keeper Logs, field-trip sheets and answer keys for grades 2 to 5.",
                      url=f"{SITE}/educators/", og=og("educators"), body_class="")
    out += '<header class="phero" style="--bg:url(/img/caseboard.jpg)">\n'
    out += TOP.format(links=header("educators", ""))
    out += """    <div class="phero-inner">
      <div>
        <p class="crumb"><a href="/">Home</a> / Educators</p>
        <h1><small>FREE FOR CLASSROOMS &middot; GRADES 2&ndash;5</small>Educator guides</h1>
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
      <li>Discussion questions</li><li>Student Code Keeper Log</li>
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
    <p class="intro"><strong>Start with Day 0.</strong> Before Mission 1, play the three <a href="/keepers/">Keeper Files</a> (about a minute each). Students meet Handler, Keeper Wren and Librarian Quill, decode one word from each, and take the Code Keeper's Oath. Print the free <a href="/downloads/code-keeper-id-cards.pdf" download>Code Keeper ID cards</a> for students to fill in once they affirm the oath.</p>
    <div class="steps">
      <div class="step"><h3 style="color:var(--ink)">Lesson starters</h3><p style="color:#5a4f3c">Play one episode a day. Students decode the clue in their Code Keeper Log while you take attendance.</p></div>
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
      <dd>Grades 2 to 5. Second graders do best decoding in pairs. Older or advanced students can design their own clues with the extension activities.</dd>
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

AGENT_PL = "PLSGc3oVCrX6s"
YT = f"https://www.youtube.com/playlist?list={AGENT_PL}"

AGENTS = [
    {"id": "handler", "video": "gRl5Jbtr_9k", "no": 1, "name": "Handler", "role": "Chief of the Secret Code Society",
     "img": "/img/handler.jpg", "flash": "/img/agent-handler.jpg",
     "flash_alt": "A boy at a desk at night, working out a code from old letters",
     "mission": ("museum", 1, "The Museum Files"), "first": "Age 10",
     "story": "When Handler was a boy, he found a dusty box of old letters in his grandmother's attic, all "
              "written in a code nobody could read. It took him a whole summer, one letter at a time, but he "
              "cracked it, and found a family story no one had heard in a hundred years.",
     "why": "A story nobody remembers is a story that's lost."},
    {"id": "wren", "video": "l_geoBsHgVc", "no": 2, "name": "Keeper Wren", "role": "Zookeeper and field-guide keeper",
     "img": "/img/keeper_wren.jpg", "flash": "/img/agent-wren.jpg",
     "flash_alt": "Little green frogs sitting on a lily pad in a creek",
     "mission": ("zoo", 2, "The Zoo Files"), "first": "Age 8",
     "story": "As a girl, Wren sketched every animal she met by the creek behind her house. Her favorites were "
              "the little green frogs. Then one summer the creek dried up, and the frogs were gone. That's when "
              "she decided to spend her life helping people really see animals.",
     "why": "When people really see animals, they want to protect them."},
    {"id": "quill", "video": "onAckEpO_tU", "no": 3, "name": "Librarian Quill", "role": "Librarian, with Hoot the owl",
     "img": "/img/quill.jpg", "flash": "/img/agent-quill.jpg",
     "flash_alt": "A barn owl at a rainy library window at night",
     "mission": ("library", 3, "The Library Files"), "first": "Read it 3 times",
     "story": "Reading was hard for Quill when she was little. Then a kind librarian handed her a book of codes "
              "and said, reading is just cracking a code. Years later, on a stormy night, an owl tapped at her "
              "library window with a note tied to his leg. His name is Hoot, and the note was signed "
              "“A Friend.” Who sent it is still a mystery.",
     "why": "Reading is just cracking a code. You can do this."},
]


def keepers_page():
    e = html.escape
    out = HEAD.format(title="Meet the Keepers | Secret Code Society",
                      desc="Meet Handler, Keeper Wren and Librarian Quill. Watch the three Keeper Files, decode one word "
                           "from each, and take the Code Keeper's Oath. Free printable Code Keeper ID cards.",
                      url=f"{SITE}/keepers/", og=og("keepers"), body_class="")
    out += '<header class="phero" style="--bg:url(/img/caseboard.jpg)">\n'
    out += TOP.format(links=header("keepers", ""))
    out += f"""    <div class="phero-inner">
      <div>
        <p class="crumb"><a href="/">Home</a> / Keepers</p>
        <h1><small>START HERE &middot; THE KEEPER FILES</small>Meet the Keepers</h1>
        <p class="lede">Before your first mission, open the three Keeper Files. Meet the Code Keepers who lead the Secret Code Society, find out why they joined, and who they're up against. Each file ends with one coded word. Crack all three and you can take the Code Keeper's Oath.</p>
        <div class="actions" style="display:flex;gap:.9rem;flex-wrap:wrap;margin-top:1.6rem">
          <a class="btn btn-primary" href="{YT}" target="_blank" rel="noopener">Watch the Keeper Files</a>
          <a class="btn btn-ghost" href="#oath">Take the oath</a>
        </div>
      </div>
      <div class="host trio">
        <img src="/img/handler.jpg" alt="" width="640" height="640">
        <img src="/img/keeper_wren.jpg" alt="" width="640" height="640">
        <img src="/img/quill.jpg" alt="" width="640" height="640">
      </div>
    </div>
  </div>
</header>

<main>
<section class="season" aria-labelledby="files-h">
  <div class="wrap">
    <h2 id="files-h">The three Keeper Files</h2>
    <p class="intro">Watch them in order, right here. About a minute each.</p>
    <div class="progress" data-progress="3" data-final="{h('LOOKTHINKREMEMBER')}" data-final-label="Oath affirmed" aria-live="polite">
      <div class="progress-bar"><span></span></div>
      <p class="progress-text">0 of 3 oath words decoded</p>
    </div>
"""
    out += player_block(AGENT_PL, AGENTS[0]["video"], "Keeper File 01: Handler")
    out += '    <ol class="files">\n'
    for i, (a, word) in enumerate(zip(AGENTS, ("REMEMBER", "LOOK", "THINK"))):
        url = f"https://www.youtube.com/watch?v={a['video']}&amp;list={AGENT_PL}"
        out += (f'      <li data-h="{h(word)}"><a href="{url}" target="_blank" rel="noopener" data-vid="{a["video"]}" data-i="{i}" data-title="Keeper File {a["no"]:02d}: {e(a["name"])}">'
                f'<span class="n">Keeper File {a["no"]:02d}</span><strong>{e(a["name"])}</strong>{e(a["role"])}'
                f'<span class="play" aria-hidden="true">&#9654; Play</span></a></li>\n')
    out += """    </ol>
    </div>
    <div class="dossiers">
"""
    for a, word in zip(AGENTS, ("REMEMBER", "LOOK", "THINK")):
        slug, mno, series = a["mission"]
        out += f"""      <article class="dossier" id="{a['id']}" data-h="{h(word)}">
        <div class="dossier-pics">
          <img class="portrait" src="{a['img']}" alt="{e(a['name'])}" width="640" height="640" loading="lazy">
          <img class="flash" src="{a['flash']}" alt="{e(a['flash_alt'])}" width="600" height="800" loading="lazy">
        </div>
        <div class="dossier-body">
          <span class="n">Keeper File {a['no']:02d}</span>
          <h3>{e(a['name'])}</h3>
          <p class="role">{e(a['role'])}</p>
          <p>{e(a['story'])}</p>
          <blockquote>&ldquo;{e(a['why'])}&rdquo;</blockquote>
          <dl class="facts">
            <div><dt>Hosts</dt><dd><a href="/missions/{slug}/">Mission {mno} &middot; {e(series)}</a></dd></div>
            <div><dt>Clue</dt><dd>Listen for the number in the file</dd></div>
          </dl>
          <a class="btn btn-ghost" href="https://www.youtube.com/watch?v={a['video']}&amp;list={AGENT_PL}" target="_blank" rel="noopener" data-vid="{a['video']}" data-i="{a['no'] - 1}">&#9654; Watch Keeper File {a['no']:02d}</a>
        </div>
      </article>
"""
    out += """    </div>

    <article class="wanted" aria-labelledby="eraser-h">
      <img src="/img/agent-eraser.jpg" alt="A dim, empty archive room lit by one lamp" width="600" height="800" loading="lazy">
      <div>
        <span class="n">Wanted</span>
        <h3 id="eraser-h">The Eraser</h3>
        <p>Nobody knows who The Eraser is. Nobody has ever seen him. He leaves notes behind, and every note says the same thing in a different way: he wants the world to forget its stories, its animals and its books.</p>
        <p class="note">&ldquo;THE WORLD WILL FORGET.&rdquo;</p>
        <p>That's why the Secret Code Society needs Code Keepers like you.</p>
      </div>
    </article>
  </div>
</section>

<section class="lab" id="oath" aria-labelledby="oath-h">
  <div class="wrap">
    <h2 id="oath-h">Take the Code Keeper's Oath</h2>
    <p class="intro">Each Keeper File ends with a code card. Set your decoder, crack the word, and check it here. Your answers stay on your device.</p>
    <div class="checkers">
      <div class="card">
        <h3>Check a word</h3>
        <form data-check="" data-ok="Correct! That's one word of the oath." data-no="Not quite. Check the key number and count again.">
          <label for="ep">Keeper File</label>
          <select id="ep">
"""
    for a, w in zip(AGENTS, ("REMEMBER", "LOOK", "THINK")):
        out += f'            <option value="{h(w)}">Keeper File {a["no"]:02d}: {e(a["name"])}</option>\n'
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
        <h3>Say the oath</h3>
        <p style="font-family:var(--body);margin-top:0">Put your three words in the order Librarian Quill says them in the oath, then click “I affirm!”</p>
        <form data-check="{h('LOOKTHINKREMEMBER')}" data-reveal="sworn" data-ok="Oath affirmed. Welcome to the Society, Code Keeper! Print your Code Keeper ID card below." data-no="Not yet. Listen to the end of Keeper File 03 for the order.">
          <div class="answer">
            <label class="sr" for="pass">The three words</label>
            <input id="pass" autocomplete="off" maxlength="24" placeholder="Three words">
            <button type="submit">I affirm!</button>
          </div>
        </form>
        <div class="status" role="status"></div>
      </div>
    </div>
    <div id="sworn" class="sworn" hidden>
      <p class="oath">&ldquo;I will look closely, think carefully, and never let the world forget.&rdquo;</p>
      <a class="btn btn-primary" href="/downloads/code-keeper-id-cards.pdf" download>Print your Code Keeper ID card</a>
      <a class="btn btn-ghost dark" href="/#missions">Start Mission 1</a>
    </div>
  </div>
</section>
</main>
"""
    opts = "".join(f'<option value="{h(w)}">Keeper File {a["no"]:02d}: {e(a["name"])}</option>' for a, w in zip(AGENTS, ("REMEMBER", "LOOK", "THINK")))
    out += decoder_panel(opts, "Correct! That's one word of the oath.", "Not quite. Check the key number and count again.")
    out += FOOT.format(scripts='<script src="/js/checker.js"></script>\n<script src="/js/player.js"></script>\n<script src="/js/decoder.js"></script>\n')
    return out


def log_page():
    """My Code Keeper Log: oath, missions, certificates, all read from this device's saved progress."""
    import json
    e = html.escape
    data = {
        "keepers": {"path": "/keepers/", "files": [h(w) for w in ("REMEMBER", "LOOK", "THINK")], "final": h("LOOKTHINKREMEMBER")},
        "missions": [{"path": f"/missions/{m['slug']}/", "no": m["no"], "name": m["name"], "series": m["series"],
                      "label": m["label"], "files": [h(w) for _, _, w in m["files"]],
                      "titles": [t for t, _, _ in m["files"]],
                      "final": h(m["pass"].replace(" ", "")), "cert": m["cert"]} for m in MISSIONS],
    }
    out = HEAD.format(title="My Code Keeper Log | Secret Code Society",
                      desc="Your Code Keeper Log: the oath, the missions you've solved and the certificates you've earned. Saved on this device, printable for home or class.",
                      url=f"{SITE}/log/", og=og("keepers"), body_class="")
    out += '<header class="phero" style="--bg:url(/img/caseboard.jpg)">\n'
    out += TOP.format(links=header("log", ""))
    out += """    <div class="phero-inner">
      <div>
        <p class="crumb"><a href="/">Home</a> / My log</p>
        <h1><small>YOUR RECORD &middot; SAVED ON THIS DEVICE</small>My Code Keeper Log</h1>
        <p class="lede">Everything you've cracked, all in one place: your oath, your missions, your decoded words and the certificates you've earned. Print it to keep a record at home or in class.</p>
        <div class="actions" style="display:flex;gap:.9rem;flex-wrap:wrap;margin-top:1.6rem">
          <button type="button" class="btn btn-primary" id="printlog">Print my log</button>
          <a class="btn btn-ghost" href="/#missions">Find a mission</a>
        </div>
      </div>
      <div class="host">
        <img src="/img/handler.jpg" alt="Handler" width="640" height="640">
        <p>Keep up the good work, Code Keeper</p>
      </div>
    </div>
  </div>
</header>

<main>
<section class="lab logpage" aria-labelledby="log-h">
  <div class="wrap">
    <div class="loghead">
      <h2 id="log-h">Code Keeper Log</h2>
      <label class="logname">Code Keeper name <input id="kname" maxlength="40" autocomplete="off" placeholder="Your name"></label>
      <p class="printdate">Printed <span id="pdate"></span></p>
    </div>
    <div class="logcard" id="log-oath"></div>
    <div id="log-missions"></div>
    <p class="lognote">Your log is saved in this browser only, so it shows the progress made on this device. Nothing is sent anywhere. Using a school computer? Print your log before you leave.</p>
  </div>
</section>
</main>
<script id="logdata" type="application/json">""" + json.dumps(data) + """</script>
"""
    out += FOOT.format(scripts='<script src="/js/log.js"></script>\n')
    return out


if __name__ == "__main__":
    import os
    for m in MISSIONS:
        os.makedirs(f"missions/{m['slug']}", exist_ok=True)
        open(f"missions/{m['slug']}/index.html", "w").write(mission_page(m))
    open("educators/index.html", "w").write(educators_page())
    os.makedirs("keepers", exist_ok=True)
    open("keepers/index.html", "w").write(keepers_page())
    os.makedirs("log", exist_ok=True)
    open("log/index.html", "w").write(log_page())
    print("pages written")
