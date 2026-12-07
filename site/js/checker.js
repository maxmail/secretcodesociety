// Secret Code Society answer checker. Answers are stored as short hashes so
// Code Keepers can't peek at the page source for the solution.
// Solved clues are remembered on this device only (localStorage), so the
// progress bar and check marks survive a page reload. Nothing is sent anywhere.
(function () {
  var KEY = "scs:solved:" + location.pathname.replace(/\/+$/, "/");

  function load() {
    try { return JSON.parse(localStorage.getItem(KEY) || "[]"); } catch (e) { return []; }
  }
  function save(list) {
    try { localStorage.setItem(KEY, JSON.stringify(list)); } catch (e) { /* private mode: just skip */ }
  }
  var solved = load();

  function norm(s) { return (s || "").toUpperCase().replace(/[^A-Z]/g, ""); }
  async function hash(word) {
    var data = new TextEncoder().encode("scs:" + word);
    var buf = await crypto.subtle.digest("SHA-256", data);
    return Array.from(new Uint8Array(buf)).map(function (b) { return b.toString(16).padStart(2, "0"); }).join("").slice(0, 16);
  }

  function render() {
    // check marks on the file list and the dropdown
    document.querySelectorAll("[data-h]").forEach(function (el) {
      el.classList.toggle("solved", solved.indexOf(el.getAttribute("data-h")) !== -1);
    });
    document.querySelectorAll("form[data-check] select option").forEach(function (o) {
      var base = o.getAttribute("data-label") || o.textContent;
      o.setAttribute("data-label", base);
      o.textContent = (solved.indexOf(o.value) !== -1 ? "✓ " : "") + base;
    });
    // progress bar
    document.querySelectorAll("[data-progress]").forEach(function (box) {
      var total = +box.getAttribute("data-progress");
      var final = box.getAttribute("data-final");
      var seen = {}, done = 0;
      document.querySelectorAll("[data-h]").forEach(function (el) {
        var k = el.getAttribute("data-h");
        if (!seen[k] && solved.indexOf(k) !== -1) done++;
        seen[k] = true;
      });
      var closed = final && solved.indexOf(final) !== -1;
      var unit = total === 3 ? "oath words" : "clues";
      box.querySelector(".progress-bar span").style.width = (closed ? 100 : Math.round(done / total * 100)) + "%";
      box.classList.toggle("done", !!closed);
      try { localStorage.setItem("scs:summary:" + location.pathname.replace(/\/+$/, "/"), JSON.stringify({ done: done, total: total, closed: !!closed })); } catch (e) {}
      box.querySelector(".progress-text").textContent = closed
        ? "✓ " + (box.getAttribute("data-final-label") || "Case closed!") + " " + done + " of " + total + " " + unit + " decoded."
        : done + " of " + total + " " + unit + " decoded" + (done === total ? ". Now try the final step!" : "");
    });
    // a reveal (like the oath) stays open once earned
    document.querySelectorAll("form[data-reveal]").forEach(function (form) {
      if (solved.indexOf(form.getAttribute("data-check")) !== -1) {
        var el = document.getElementById(form.getAttribute("data-reveal"));
        if (el) el.hidden = false;
      }
    });
  }

  document.querySelectorAll("form[data-check]").forEach(function (form) {
    var out = form.parentNode.querySelector(".status");
    form.addEventListener("submit", async function (e) {
      e.preventDefault();
      var input = form.querySelector("input");
      var sel = form.querySelector("select");
      var want = sel ? sel.value : form.getAttribute("data-check");
      var g = norm(input.value);
      if (!g) { out.className = "status no"; out.textContent = "Type what you decoded, then check it."; return; }
      var ok = (await hash(g)) === want;
      if (ok) {
        out.className = "status ok";
        out.textContent = form.getAttribute("data-ok") || "Correct, Code Keeper!";
        if (solved.indexOf(want) === -1) { solved.push(want); save(solved); }
        // remember the decoded word itself (for the case board and the Code Keeper Log)
        try {
          var WK = "scs:words:" + location.pathname.replace(/\/+$/, "/");
          var words = JSON.parse(localStorage.getItem(WK) || "{}");
          words[want] = g;
          localStorage.setItem(WK, JSON.stringify(words));
        } catch (err) { /* private mode */ }
        document.dispatchEvent(new CustomEvent("scs:solved", { detail: { hash: want, word: g } }));
        var rv = form.getAttribute("data-reveal");
        if (rv && document.getElementById(rv)) document.getElementById(rv).hidden = false;
        render();
      } else {
        out.className = "status no";
        out.textContent = form.getAttribute("data-no") || "Not quite. Check your key number and try again.";
      }
    });
  });

  render();
})();
