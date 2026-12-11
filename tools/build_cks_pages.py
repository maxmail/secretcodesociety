"""Builds the codekeepersociety.com pages into site-cks/.
Run from the repo root: python3 tools/build_cks_pages.py
The pages are plain static HTML; this script only keeps the header, footer and
answer hashes consistent. Edit the text here, not in the generated files."""
import hashlib
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "site-cks")
SITE = "https://codekeepersociety.com"
SCS = "https://secretcodesociety.com"
EMAIL = "info@secretcodesociety.com"


def h(word):  # same scheme as site-cks/js/cks.js and the Secret Code Society checker
    return hashlib.sha256(("scs:" + word).encode()).hexdigest()[:16]


NAV = [("/kit/", "Starter Kit", "kit"), ("/vault/", "Keeper Vault", "vault"), ("/711/", "The 711 Files", "711"),
       ("/711/#archive", "Archive", "archive")]


def page(path, current, title, desc, body, og="og/home.jpg", noindex=False, scripts=("cks.js",)):
    url = SITE + path
    nav = "\n".join(f'        <a href="{u}"{" aria-current=\"page\"" if k == current else ""}>{t}</a>' for u, t, k in NAV)
    robots = '\n<meta name="robots" content="noindex">' if noindex else ""
    js = "\n".join(f'<script src="/js/{s}"></script>' for s in scripts)
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Code Keeper Society">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="{SITE}/img/{og}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">{robots}
<meta name="theme-color" content="#0f0e0d">
<link rel="icon" href="/img/favicon.png">
<link rel="stylesheet" href="/css/cks.css">
<script defer src="/_vercel/insights/script.js"></script>
</head>
<body>
{body.replace("{{NAV}}", nav)}
<footer>
  <div class="wrap">
    <div>&copy; <span id="yr">2026</span> Code Keeper Society, a Choice Pursuits Technologies project &middot; Free lessons for grades 2&ndash;5 at <a href="{SCS}/">Secret Code Society</a></div>
    <div><a href="mailto:{EMAIL}">{EMAIL}</a> &middot; No accounts, no sign-ups, no tracking cookies.</div>
  </div>
</footer>
<script>document.getElementById("yr").textContent=new Date().getFullYear();</script>
{js}
</body>
</html>
"""
    dest = os.path.join(OUT, path.strip("/"), "index.html") if path != "/404" else os.path.join(OUT, "404.html")
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with open(dest, "w", encoding="utf-8") as f:
        f.write(html)
    print("wrote", os.path.relpath(dest, ROOT))


TOP = """    <div class="top">
      <a class="mark" href="/"><b>Code <span>Keeper Society</span></b><small>WE KEEP WHAT'S WORTH REMEMBERING</small></a>
      <nav aria-label="Main">
{{NAV}}
      </nav>
    </div>"""


def hero(bg, inner):
    return f"""<header class="hero" style="--bg:url(/img/{bg})">
  <div class="wrap">
{TOP}
    <div class="hero-inner">
{inner}
    </div>
  </div>
</header>"""


# ---------------------------------------------------------------- home
HOME = hero("archive.jpg", """      <p class="eyebrow">Est. 2026 &middot; Claremore, Oklahoma</p>
      <h1>Some secrets were<br><em>meant to be kept.</em></h1>
      <p class="lede">The Code Keeper Society protects what is worth remembering: true history, real documents and the codes people risked everything to send. Crack them yourself.</p>
      <div class="actions">
        <a class="btn btn-primary" href="/711/">Open The 711 Files</a>
        <a class="btn btn-ghost" href="/kit/">The Starter Kit</a>
      </div>""") + """
<main>
<section aria-labelledby="doors-h">
  <div class="wrap">
    <p class="eyebrow">Two ways in</p>
    <h2 id="doors-h">Choose your door</h2>
    <div class="doors">
      <a class="door family" href="/kit/">
        <img src="/img/decoder.jpg" alt="A gold Code Keeper decoder wheel" width="900" height="900" style="aspect-ratio:16/9">
        <div class="body">
          <span class="tag">Grades 2&ndash;5 &middot; families</span>
          <h3>The Starter Kit</h3>
          <p>A real decoder, a Keeper ID card and a sealed TOP SECRET dossier. Your Keeper number opens bonus files in the Keeper Vault.</p>
          <span class="go">See what's inside &rarr;</span>
        </div>
      </a>
      <a class="door" href="/711/">
        <img src="/img/file01.jpg" alt="A sealed 18th-century letter beside a candle" width="1600" height="900">
        <div class="body">
          <span class="tag">Cipher Division &middot; ages 12 and up</span>
          <h3>The 711 Files</h3>
          <p>New York, 1780. Washington's spies are writing in numbers, and a courier has gone missing. Six files. Real codebook. One passphrase.</p>
          <span class="go">Enter the archive &rarr;</span>
        </div>
      </a>
    </div>
  </div>
</section>

<section class="paper" aria-labelledby="rules-h">
  <div class="wrap">
    <p class="eyebrow">How we work</p>
    <h2 id="rules-h">The Keeper's rules</h2>
    <ol class="rules">
      <li><h3>Real history</h3><p class="muted">Every file is built on documented events and real people. Sources are listed with each file.</p></li>
      <li><h3>Real documents</h3><p class="muted">You decode with the actual codebooks and letters, scanned from public archives.</p></li>
      <li><h3>Drama is labeled</h3><p class="muted">When we imagine a scene or a line, it is marked as a dramatization. Always.</p></li>
    </ol>
    <p style="margin-top:2.5rem">Looking for the free video missions for younger Code Keepers? They live at <a href="https://secretcodesociety.com/">Secret Code Society</a>, along with printable decoders and educator guides.</p>
  </div>
</section>
</main>"""

# ---------------------------------------------------------------- kit
KIT = hero("caseboard.jpg", """      <p class="crumb"><a href="/">Home</a> / Starter Kit</p>
      <p class="eyebrow">For Code Keepers in grades 2&ndash;5</p>
      <h1>The Code Keeper<br><em>Starter Kit</em></h1>
      <p class="lede">Everything a new Code Keeper needs to take the oath, crack the codes and open the Keeper Vault. Every mission stays free on YouTube. The kit adds the real thing you can hold.</p>""") + f"""
<main>
<section class="paper" aria-labelledby="in-h">
  <div class="wrap">
    <p class="eyebrow">Inside the box</p>
    <h2 id="in-h">What's in the kit</h2>
    <ul class="contents">
      <li><strong>Decoder</strong><span>A real decoder wheel. Turn the key number under A and read the letters.</span></li>
      <li><strong>Keeper ID card</strong><span>With a unique Keeper number that matches the sticker on the back of the decoder.</span></li>
      <li><strong>Sealed dossier</strong><span>A TOP SECRET envelope with a physical clue card you can only solve with your decoder.</span></li>
      <li><strong>Welcome letter</strong><span>A personal letter from Handler, the chief of the Society.</span></li>
      <li><strong>Certificate</strong><span>For the Code Keeper who cracks every Keeper-Only file.</span></li>
      <li><strong>Keeper Vault access</strong><span>Your Keeper number opens bonus Keeper-Only files on this site.</span></li>
    </ul>
    <p class="notice">The Starter Kit isn't on sale yet. Want to know when it is, or order kits for a class or museum visit? Email <a href="mailto:{EMAIL}?subject=Starter%20Kit">{EMAIL}</a>.</p>
  </div>
</section>
<section aria-labelledby="have-h">
  <div class="wrap split">
    <div>
      <p class="eyebrow">Already have a kit?</p>
      <h2 id="have-h">Open the Keeper Vault</h2>
      <p>Your Keeper number is on the back of your decoder and on the card in your sealed dossier. Type it into the vault to unlock the Keeper-Only files.</p>
      <div class="actions"><a class="btn btn-primary" href="/vault/">Go to the vault</a></div>
    </div>
    <img class="portrait" src="/img/decoder.jpg" alt="A gold decoder wheel" width="900" height="900" style="max-width:340px;justify-self:center">
  </div>
</section>
</main>"""

# ---------------------------------------------------------------- vault
VAULT = hero("caseboard.jpg", """      <p class="crumb"><a href="/">Home</a> / Keeper Vault</p>
      <p class="eyebrow">Keeper-Only files &middot; Starter Kit</p>
      <h1>The Keeper <em>Vault</em></h1>
      <p class="lede">Some files are only for Code Keepers with a real decoder. Your Keeper number is on the back of your decoder and on the card in your sealed dossier.</p>""") + """
<main>
<section class="paper" id="unlock" aria-labelledby="unlock-h">
  <div class="wrap">
    <h2 id="unlock-h">Open the vault</h2>
    <div class="check vault-form">
      <h4>Keeper number</h4>
      <form id="vault-form">
        <div class="answer">
          <label class="sr" for="keeper">Keeper number</label>
          <input id="keeper" autocomplete="off" autocapitalize="characters" maxlength="12" placeholder="OWL-1234">
          <button type="submit">Open</button>
        </div>
      </form>
      <div class="status" id="vault-status" role="status"></div>
      <p class="muted" style="font-size:.92rem;margin-bottom:0">Keeper numbers come with the Code Keeper Starter Kit. Once the vault opens, this device remembers it. No account needed.</p>
    </div>
    <p style="margin-top:2rem">No kit yet? <a href="/kit/">See what's in the Starter Kit</a>.</p>
  </div>
</section>

<section id="vault-open" aria-labelledby="files-h" hidden>
  <div class="wrap">
    <p class="eyebrow">Unlocked</p>
    <h2 id="files-h">Keeper-Only files</h2>
    <p class="muted">Watch, decode, then check your word below. New files appear here as they're released.</p>
    <div class="progress" data-progress="4" aria-live="polite"><div class="progress-bar"><span></span></div><p class="progress-text">0 of 4 clues decoded</p></div>
    <div id="vault-files"></div>
  </div>
</section>

<section class="paper" id="vault-check" aria-labelledby="check-h" hidden>
  <div class="wrap">
    <h2 id="check-h">Check your word, Code Keeper</h2>
    <div class="check">
      <form data-check="" data-ok="Correct! Nice decoding, Code Keeper." data-no="Not quite. Check your key number and the code, then count again.">
        <label for="ep">File</label>
        <select id="ep"></select>
        <div class="answer">
          <label class="sr" for="clue">Your decoded word</label>
          <input id="clue" autocomplete="off" maxlength="16" placeholder="Decoded word">
          <button type="submit">Check</button>
        </div>
      </form>
      <div class="status" role="status"></div>
    </div>
  </div>
</section>
</main>"""

# ---------------------------------------------------------------- 711
F01 = f"{h('712')} {h('CLINTON')} {h('SIRHENRYCLINTON')} {h('HENRYCLINTON')}"
NEWPORT = h("NEWPORT")

FILES = [
    ("00", "The Stakes", "file00.jpg", "Coming soon", "Why a war could be lost on a single letter, and why the men who wrote them used numbers instead of names."),
    ("01", "Agent 711", "file01.jpg", "Coming soon", "July 1780. A merchant writes a warning he was told to destroy. It names the British commander, and the courier who never arrived."),
]


def file_cards():
    out = []
    for n, t, img, st, blurb in FILES:
        out.append(f"""      <li id="file-{n}"{' data-h="' + F01 + '"' if n == "01" else ""}>
        <img src="/img/{img}" alt="" width="1600" height="900" loading="lazy">
        <div class="fb"><span class="n">FILE {n}</span><strong>{t}</strong><span class="st">{blurb}</span>
        <span class="stamp">{st.upper()}</span>{'<span class="solved-mark">&#10003; Decoded</span>' if n == "01" else ""}
        {'<a href="#archive">Open the File 01 archive &rarr;</a>' if n == "01" else ""}</div>
      </li>""")
    for n in ("02", "03", "04", "05"):
        out.append(f"""      <li class="sealed"><div class="fb"><span class="n">FILE {n}</span><strong>Sealed</strong>
        <span class="st">This file opens when the one before it is released.</span><span class="stamp">CLASSIFIED</span></div></li>""")
    return "\n".join(out)


S711 = hero("street.jpg", """      <p class="crumb"><a href="/">Home</a> / Cipher Division / The 711 Files</p>
      <p class="eyebrow">Cipher Division &middot; Mission 01 &middot; Ages 12 and up</p>
      <h1>The <em>711</em> Files</h1>
      <p class="lede">In 1779, Washington's spy ring gave every important word a number. Washington himself was 711. Six files, the real codebook, and a passphrase that changes how you see the whole war.</p>
      <div class="actions">
        <a class="btn btn-primary" href="#archive">Open the Archive</a>
        <a class="btn btn-ghost" href="#files">See the files</a>
      </div>""") + f"""
<main>
<section aria-labelledby="vesper-h">
  <div class="wrap split">
    <div>
      <p class="eyebrow">Your handler</p>
      <h2 id="vesper-h">"I'm Vesper. Cipher Division."</h2>
      <p>Vesper runs the archive. She'll put the real letters in front of you, hand you the page of the codebook you need, and ask you what the people who wrote them had to ask themselves: hide it, or burn it?</p>
      <p class="muted">Every file is about three minutes. Pause when Vesper tells you to, decode the line, and check your answer here.</p>
    </div>
    <div><img class="portrait" src="/img/vesper.jpg" alt="Vesper, a cryptanalyst, in a dim archive" width="1600" height="900"><p class="caption">Vesper is a fictional host. The history is real.</p></div>
  </div>
</section>

<section id="files" style="background:var(--panel)" aria-labelledby="files-h">
  <div class="wrap">
    <p class="eyebrow">Mission 01</p>
    <h2 id="files-h">The files</h2>
    <ul class="files">
{file_cards()}
    </ul>
  </div>
</section>

<section id="archive" aria-labelledby="arch-h">
  <div class="wrap">
    <p class="eyebrow">The Archive &middot; File 01</p>
    <h2 id="arch-h">Burn it, or keep it.</h2>
    <p class="muted">Everything Vesper showed you in File 01, on paper. The letter is a dramatization built only from real codebook numbers. The scans below are the real thing.</p>

    <article class="doc" id="letter">
      <h3>The letter <span class="tag-drama">DRAMATIZATION</span></h3>
      <p class="meta">New York City &middot; July 1780 &middot; from 723 (Samuel Culper Jr.)</p>
      <div class="cipher" id="cipher-text">712 is to 38 625 592 of 755 at PIYRQLV in 734.<br>591 this 356 634 711 by 724.<span class="sig">Destroy after reading.</span></div>
      <div class="actions" style="margin-top:.6rem">
        <button type="button" class="btn btn-ghost" style="color:#1a1612" onclick="window.print()">Keep it (print)</button>
        <button type="button" class="btn btn-ghost" style="color:#1a1612" id="burn">Burn it</button>
      </div>
      <p id="ashes" hidden style="font-family:var(--type)">Burned. But you still remember the last number: 724.</p>

      <h3 style="margin-top:2rem">Codebook page</h3>
      <p class="meta">Tallmadge's codebook, 1779. Three of these are decoys.</p>
      <table class="book">
        <tr><th>NO.</th><th>WORD</th><th>NO.</th><th>WORD</th></tr>
        <tr><td>38</td><td>attack</td><td>711</td><td>General Washington</td></tr>
        <tr><td>356</td><td>letter</td><td>712</td><td>Clinton</td></tr>
        <tr><td>591</td><td>send</td><td>723</td><td>Samuel Culper Jr.</td></tr>
        <tr><td>592</td><td>ships</td><td>724</td><td>Austin Roe</td></tr>
        <tr><td>625</td><td>the</td><td>727</td><td>New York</td></tr>
        <tr><td>634</td><td>to</td><td>734</td><td>Rhode Island</td></tr>
        <tr><td>709</td><td>yesterday</td><td>755</td><td>France</td></tr>
      </table>

      <details>
        <summary style="cursor:pointer;font-weight:700;color:var(--blood)">Hard mode: the swap alphabet</summary>
        <p>One word isn't in the book, so Townsend scrambled its letters. Find each code letter on the bottom row and read the plain letter above it.</p>
        <div class="swap"><div>abcdefghijklmnopqrstuvwxyz</div><div>efghijabcdompqrklnuvwxyzst</div></div>
        <p class="meta" style="margin-top:.6rem">Top row: plain letter. Bottom row: what the Culper Ring wrote. From page 4 of the real codebook.</p>
      </details>

      <div class="check">
        <h4>File 01: who is the letter about?</h4>
        <form data-check="{F01}" data-reveal="f01-ok" data-ok="Confirmed." data-no="Not quite. Find 712 in the codebook.">
          <div class="answer">
            <label class="sr" for="a01">Your answer</label>
            <input id="a01" autocomplete="off" maxlength="24" placeholder="Number or name">
            <button type="submit">Check</button>
          </div>
        </form>
        <div class="status" role="status"></div>
        <p id="f01-ok" hidden>712 is Sir Henry Clinton, the British commander in New York. The warning says he is going after the French ships in Rhode Island. And 724, the courier who was meant to carry it, is still missing. File 02 picks up his trail.</p>
      </div>
      <div class="check">
        <h4>Hard mode: where exactly?</h4>
        <form data-check="{NEWPORT}" data-ok="Cracked. The French fleet had just landed there." data-no="Not yet. Use the swap alphabet on PIYRQLV.">
          <div class="answer">
            <label class="sr" for="a01h">Decoded place</label>
            <input id="a01h" autocomplete="off" maxlength="16" placeholder="Place name">
            <button type="submit">Check</button>
          </div>
        </form>
        <div class="status" role="status"></div>
      </div>
    </article>

    <article class="doc">
      <h3>The real documents <span class="tag-real">REAL</span></h3>
      <p class="meta">Public-domain scans. Tap one to open it full size.</p>
      <div class="scans">
        <a href="/img/codebook-p1.jpg" target="_blank" rel="noopener"><img src="/img/codebook-p1.jpg" alt="First page of the Culper codebook" loading="lazy" width="1061" height="1600">The Culper codebook, page 1 (1779). Library of Congress, George Washington Papers.</a>
        <a href="/img/codebook-p4.jpg" target="_blank" rel="noopener"><img src="/img/codebook-p4.jpg" alt="Codebook page with the swap alphabet" loading="lazy">The codebook's swap alphabet. Library of Congress, George Washington Papers.</a>
        <a href="/img/woodhull-1779-p1.jpg" target="_blank" rel="noopener"><img src="/img/woodhull-1779-p1.jpg" alt="Abraham Woodhull's coded letter of August 15, 1779" loading="lazy">Culper Sr. (Abraham Woodhull) to Tallmadge, Setauket, August 15, 1779: the courier "was under the necessity to destroy the same, or be detected." Library of Congress.</a>
        <a href="/img/clinton-smart.jpg" target="_blank" rel="noopener"><img src="/img/clinton-smart.jpg" alt="Miniature portrait of Sir Henry Clinton" loading="lazy">712: Sir Henry Clinton, miniature by John Smart.</a>
      </div>
      <p class="meta" style="margin-top:1.4rem">Further reading: <a href="https://mountvernon.org/education/primary-source-collections/primary-source-collections/article/culper-code-book">Mount Vernon, the Culper Code Book</a> &middot; <a href="https://founders.archives.gov/documents/Washington/03-27-02-0219">Founders Online, Tallmadge to Washington, July 22, 1780</a></p>
    </article>
  </div>
</section>
</main>
<script>
document.getElementById("burn").addEventListener("click",function(){{var c=document.getElementById("cipher-text");c.style.transition="opacity 1.6s, filter 1.6s";c.style.filter="sepia(1) blur(3px)";c.style.opacity="0.08";this.disabled=true;setTimeout(function(){{document.getElementById("ashes").hidden=false}},1400)}});
</script>"""

NOTFOUND = hero("archive.jpg", """      <p class="eyebrow">Error 404</p>
      <h1>This page was <em>burned.</em></h1>
      <p class="lede">Or it never existed. Either way, it isn't in the archive.</p>
      <div class="actions"><a class="btn btn-primary" href="/">Back to the Society</a><a class="btn btn-ghost" href="/711/">The 711 Files</a></div>""")

if __name__ == "__main__":
    page("/", "", "Code Keeper Society | Some secrets were meant to be kept",
         "True history, real documents and real codes. The Code Keeper Starter Kit for grades 2-5, and The 711 Files from the Cipher Division for ages 12 and up.", HOME)
    page("/kit/", "kit", "The Code Keeper Starter Kit | Code Keeper Society",
         "A real decoder, a Keeper ID card, a sealed TOP SECRET dossier and access to the Keeper Vault. For Code Keepers in grades 2-5.", KIT, og="og/kit.jpg")
    page("/vault/", "vault", "Keeper Vault | Code Keeper Society",
         "Keeper-Only bonus files for Code Keepers with a Starter Kit. Enter the Keeper number from your kit to open the vault.", VAULT,
         og="og/kit.jpg", noindex=True, scripts=("cks.js", "vault.js"))
    page("/711/", "711", "The 711 Files | Cipher Division | Code Keeper Society",
         "New York, 1780. Washington's spies wrote in numbers. Decode the real Culper codebook in six files from the Cipher Division. Ages 12 and up.", S711,
         og="og/711.jpg")
    page("/404", "", "Not found | Code Keeper Society", "This page isn't in the archive.", NOTFOUND, noindex=True, scripts=())
