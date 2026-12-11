// Keeper Vault. A Keeper number from a Starter Kit unlocks the Keeper-Only
// file list. The page only holds a hash of each number plus a copy of the list
// encrypted with it (see tools/make_vault.py). Once opened, this device
// remembers the number. Same scheme as the Secret Code Society vault.
(function () {
  var form = document.getElementById("vault-form");
  var input = document.getElementById("keeper");
  var status = document.getElementById("vault-status");
  var REMEMBER = "cks:keeper";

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
    var n = norm(code), enc = new TextEncoder();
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

  function show(payload) {
    var files = payload.files;
    var short = function (t) { return t.replace(/^Keeper-Only File \d+: /, ""); };
    var first = files.filter(function (f) { return f.vid; })[0];
    var items = files.map(function (f, i) {
      var n = '<span class="n">KEEPER-ONLY ' + String(i + 1).padStart(2, "0") + "</span>";
      var t = "<strong>" + esc(short(f.title)) + "</strong>";
      if (!f.vid) return '<li data-h="' + f.check + '">' + n + t + '<span class="play">Arriving soon</span></li>';
      return '<li data-h="' + f.check + '"><a href="https://www.youtube.com/watch?v=' + f.vid + '" data-vid="' + f.vid +
        '" data-title="' + esc(f.title) + '">' + n + t + '<span class="play">&#9654; Play</span></a></li>';
    }).join("");
    var player = first
      ? '<div class="player"><div class="screen" id="screen"><button type="button" class="facade" data-vid="' + first.vid +
        '" data-title="' + esc(first.title) + '" aria-label="Play ' + esc(first.title) + '"><img src="https://i.ytimg.com/vi/' + first.vid +
        '/hqdefault.jpg" alt=""><span class="bigplay" aria-hidden="true">&#9654;</span></button></div>' +
        '<p class="nowplaying" id="nowplaying">' + esc(first.title) + '</p>' +
        '<div class="player-actions"><a class="btn btn-ghost" id="openyt" href="https://www.youtube.com/watch?v=' + first.vid +
        '" target="_blank" rel="noopener">Open in YouTube</a></div></div>'
      : '<div class="card-dark"><p>The first Keeper-Only file is being prepared. Check back soon.</p></div>';
    document.getElementById("vault-files").innerHTML = '<div class="watch">' + player + '<ol class="vault-list">' + items + "</ol></div>";
    document.getElementById("ep").innerHTML = files.map(function (f, i) {
      return '<option value="' + f.check + '">Keeper-Only ' + String(i + 1).padStart(2, "0") + ": " + esc(short(f.title)) + "</option>";
    }).join("");
    document.querySelector("[data-progress]").setAttribute("data-progress", files.length);
    document.getElementById("unlock").hidden = true;
    document.getElementById("vault-open").hidden = false;
    document.getElementById("vault-check").hidden = false;
    if (window.cksRender) window.cksRender();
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

  var saved = null;
  try { saved = localStorage.getItem(REMEMBER) || localStorage.getItem("scs:keeper"); } catch (err) {}
  if (saved) open(saved).then(function (p) { if (p) show(p); }).catch(function () {});
})();
