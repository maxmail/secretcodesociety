// Keeper Vault. A Keeper number from a Starter Kit unlocks the Keeper-Only
// file list. The page only holds a hash of each number plus a copy of the list
// encrypted with it (see tools/make_vault.py). Once opened, this device
// remembers the number.
(function () {
  var form = document.getElementById("vault-form");
  var input = document.getElementById("keeper");
  var status = document.getElementById("vault-status");
  var REMEMBER = "scs:keeper";

  function norm(s) { return (s || "").toUpperCase().replace(/[^A-Z0-9]/g, ""); }
  function hex(buf) { return Array.from(new Uint8Array(buf)).map(function (b) { return b.toString(16).padStart(2, "0"); }).join(""); }
  function esc(s) { var d = document.createElement("div"); d.textContent = s; return d.innerHTML; }

  var vaultData = null;
  function getVault() {
    if (vaultData) return Promise.resolve(vaultData);
    return fetch("/vault/vault.json", { cache: "no-cache" }).then(function (r) { return r.json(); })
      .then(function (d) { vaultData = d; return d; });
  }

  async function open(code) {
    var n = norm(code);
    var enc = new TextEncoder();
    var id = hex(await crypto.subtle.digest("SHA-256", enc.encode("scs-vault:" + n))).slice(0, 20);
    var data = await getVault();
    var blob = data.entries[id];
    if (!blob) return null;
    var raw = Uint8Array.from(atob(blob), function (c) { return c.charCodeAt(0); });
    var base = await crypto.subtle.importKey("raw", enc.encode(n), "PBKDF2", false, ["deriveKey"]);
    var key = await crypto.subtle.deriveKey({ name: "PBKDF2", salt: enc.encode(id), iterations: data.iter, hash: "SHA-256" },
      base, { name: "AES-GCM", length: 256 }, false, ["decrypt"]);
    var plain = await crypto.subtle.decrypt({ name: "AES-GCM", iv: raw.slice(0, 12) }, key, raw.slice(12));
    return JSON.parse(new TextDecoder().decode(plain));
  }

  function load(src) {
    var s = document.createElement("script");
    s.src = src; s.async = false;
    document.body.appendChild(s);
  }

  function show(payload) {
    var files = payload.files;
    var playable = files.filter(function (f) { return f.vid; });
    var box = document.getElementById("vault-files");
    var items = files.map(function (f, i) {
      var title = esc(f.title);
      if (!f.vid) {
        return '<li data-h="' + f.check + '"><span class="n">Keeper-Only ' + String(i + 1).padStart(2, "0") + '</span>' +
          '<strong>' + title.replace(/^Keeper-Only File \d+: /, "") + '</strong>Hosted by ' + esc(f.host) +
          '<span class="play soon" aria-hidden="true">Arriving soon</span></li>';
      }
      var url = "https://www.youtube.com/watch?v=" + f.vid;
      return '<li data-h="' + f.check + '"><a href="' + url + '" target="_blank" rel="noopener" data-vid="' + f.vid +
        '" data-i="' + playable.indexOf(f) + '" data-title="' + title + '"><span class="n">Keeper-Only ' + String(i + 1).padStart(2, "0") +
        '</span><strong>' + title.replace(/^Keeper-Only File \d+: /, "") + '</strong>Hosted by ' + esc(f.host) +
        '<span class="play" aria-hidden="true">&#9654; Play</span></a></li>';
    }).join("");

    if (playable.length) {
      var v0 = playable[0].vid, t0 = esc(playable[0].title);
      box.innerHTML = '<div class="watch"><div class="player" id="player" data-playlist="">' +
        '<div class="screen" id="screen"><button type="button" class="facade" id="facade" aria-label="Play ' + t0 + '">' +
        '<img id="poster" src="https://i.ytimg.com/vi/' + v0 + '/hqdefault.jpg" alt="" width="480" height="360">' +
        '<span class="bigplay" aria-hidden="true">&#9654;</span></button></div>' +
        '<p class="nowplaying" id="nowplaying" aria-live="polite">' + t0 + '</p>' +
        '<div class="player-actions"><button type="button" class="btn btn-primary" id="nextfile">Next file &#9654;</button>' +
        '<a class="btn btn-ghost" id="openyt" href="https://www.youtube.com/watch?v=' + v0 + '" target="_blank" rel="noopener">Open in YouTube</a></div>' +
        '<p class="player-note">Use the full-screen button in the player corner. Tap Decoder to crack the code.</p></div>' +
        '<ol class="files">' + items + '</ol></div>';
    } else {
      box.innerHTML = '<ol class="files">' + items + '</ol>';
    }

    var opts = files.map(function (f, i) {
      return '<option value="' + f.check + '">Keeper-Only ' + String(i + 1).padStart(2, "0") + ": " + esc(f.title.replace(/^Keeper-Only File \d+: /, "")) + "</option>";
    }).join("");
    document.querySelectorAll("form[data-check] select").forEach(function (sel) { sel.innerHTML = opts; });
    var prog = document.querySelector("[data-progress]");
    prog.setAttribute("data-progress", files.length);

    document.getElementById("unlock").hidden = true;
    document.getElementById("vault-open").hidden = false;
    document.getElementById("vault-check").hidden = false;
    document.getElementById("decoder-toggle").hidden = false;
    load("/js/checker.js");
    if (playable.length) load("/js/player.js");
    load("/js/decoder.js");
  }

  form.addEventListener("submit", async function (e) {
    e.preventDefault();
    var code = input.value;
    if (!norm(code)) { status.className = "status no"; status.textContent = "Type the Keeper number from your kit."; return; }
    status.className = "status"; status.textContent = "Checking...";
    try {
      var payload = await open(code);
      if (!payload) { status.className = "status no"; status.textContent = "That number isn't in the vault. Check the back of your decoder and try again."; return; }
      try { localStorage.setItem(REMEMBER, norm(code)); } catch (err) {}
      show(payload);
    } catch (err) {
      status.className = "status no"; status.textContent = "The vault didn't open. Check your connection and try again.";
    }
  });

  // returning Code Keeper: open automatically
  var saved = null;
  try { saved = localStorage.getItem(REMEMBER); } catch (err) {}
  if (saved) open(saved).then(function (p) { if (p) show(p); }).catch(function () {});
})();
