// Secret Code Society answer checker. Answers are stored as short hashes so
// agents can't peek at the page source for the solution.
(function () {
  function norm(s) { return (s || "").toUpperCase().replace(/[^A-Z]/g, ""); }
  async function hash(word) {
    var data = new TextEncoder().encode("scs:" + word);
    var buf = await crypto.subtle.digest("SHA-256", data);
    return Array.from(new Uint8Array(buf)).map(function (b) { return b.toString(16).padStart(2, "0"); }).join("").slice(0, 16);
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
        var rv = form.getAttribute("data-reveal");
        if (rv && document.getElementById(rv)) document.getElementById(rv).hidden = false;
      } else {
        out.className = "status no";
        out.textContent = form.getAttribute("data-no") || "Not quite. Check your key number and try again.";
      }
    });
  });
})();
