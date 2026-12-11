// Code Keeper Society: answer checker and tap-to-load video player.
// Answers are stored as short hashes so nobody can read them in the page
// source. Solved answers are remembered on this device only (localStorage).
// Nothing is sent anywhere.
(function () {
  var KEY = "cks:solved";
  function load() { try { return JSON.parse(localStorage.getItem(KEY) || "[]"); } catch (e) { return []; } }
  function save(l) { try { localStorage.setItem(KEY, JSON.stringify(l)); } catch (e) {} }
  var solved = load();

  function norm(s) { return (s || "").toUpperCase().replace(/[^A-Z0-9]/g, ""); }
  async function hash(w) {
    var buf = await crypto.subtle.digest("SHA-256", new TextEncoder().encode("scs:" + w));
    return Array.from(new Uint8Array(buf)).map(function (b) { return b.toString(16).padStart(2, "0"); }).join("").slice(0, 16);
  }
  function render() {
    document.querySelectorAll("[data-h]").forEach(function (el) {
      var hs = el.getAttribute("data-h").split(" ");
      el.classList.toggle("solved", hs.some(function (h) { return solved.indexOf(h) !== -1; }));
    });
    document.querySelectorAll("[data-progress]").forEach(function (box) {
      var total = +box.getAttribute("data-progress"), done = 0;
      document.querySelectorAll(".vault-list [data-h]").forEach(function (el) { if (el.classList.contains("solved")) done++; });
      box.querySelector(".progress-bar span").style.width = Math.round(done / total * 100) + "%";
      box.querySelector(".progress-text").textContent = done + " of " + total + " clues decoded";
    });
  }
  window.cksRender = render;

  document.addEventListener("submit", async function (e) {
    var form = e.target.closest("form[data-check]");
    if (!form) return;
    e.preventDefault();
    var out = form.parentNode.querySelector(".status");
    var sel = form.querySelector("select");
    var want = (sel ? sel.value : form.getAttribute("data-check")).split(" ");
    var g = norm(form.querySelector("input").value);
    if (!g) { out.className = "status no"; out.textContent = "Type what you decoded, then check it."; return; }
    var h = await hash(g);
    if (want.indexOf(h) !== -1) {
      out.className = "status ok";
      out.textContent = form.getAttribute("data-ok") || "Correct.";
      if (solved.indexOf(h) === -1) { solved.push(h); save(solved); }
      var rv = form.getAttribute("data-reveal");
      if (rv && document.getElementById(rv)) document.getElementById(rv).hidden = false;
      render();
    } else {
      out.className = "status no";
      out.textContent = form.getAttribute("data-no") || "Not quite. Check the book and try again.";
    }
  });

  // reveals stay open once earned
  document.querySelectorAll("form[data-reveal]").forEach(function (f) {
    var hs = f.getAttribute("data-check").split(" ");
    if (hs.some(function (h) { return solved.indexOf(h) !== -1; })) {
      var el = document.getElementById(f.getAttribute("data-reveal")); if (el) el.hidden = false;
    }
  });

  // tap-to-load YouTube (privacy-enhanced). <button data-vid="ID" data-title="..."> inside .screen
  document.addEventListener("click", function (e) {
    var b = e.target.closest("[data-vid]");
    if (!b) return;
    var screen = document.getElementById(b.getAttribute("data-screen") || "screen");
    if (!screen) return;
    e.preventDefault();
    var f = document.createElement("iframe");
    f.src = "https://www.youtube-nocookie.com/embed/" + b.getAttribute("data-vid") + "?autoplay=1&rel=0&playsinline=1";
    f.title = b.getAttribute("data-title") || "Video";
    f.allow = "autoplay; encrypted-media; picture-in-picture; fullscreen";
    f.setAttribute("allowfullscreen", "");
    f.setAttribute("referrerpolicy", "strict-origin-when-cross-origin");
    screen.innerHTML = ""; screen.appendChild(f);
    var now = document.getElementById("nowplaying"); if (now) now.textContent = f.title;
    var yt = document.getElementById("openyt"); if (yt) yt.href = "https://www.youtube.com/watch?v=" + b.getAttribute("data-vid");
    if (window.innerWidth < 860) screen.scrollIntoView({ behavior: "smooth", block: "start" });
  });

  render();
})();
