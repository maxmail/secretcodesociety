// Case board: pins each decoded word, marks the file complete, shows Handler's next-step note,
// and builds the passphrase one letter at a time. Reads the same on-device progress as checker.js.
(function () {
  var board = document.getElementById("board");
  if (!board) return;
  var path = location.pathname.replace(/\/+$/, "/");
  var SK = "scs:solved:" + path, WK = "scs:words:" + path;

  function read(key, dflt) {
    try { return JSON.parse(localStorage.getItem(key) || dflt); } catch (e) { return JSON.parse(dflt); }
  }

  function render(justSolved) {
    var solved = read(SK, "[]"), words = read(WK, "{}");
    var pins = board.querySelectorAll(".pin");
    var nextOpen = null;
    pins.forEach(function (pin) {
      var hsh = pin.getAttribute("data-h");
      var done = solved.indexOf(hsh) !== -1;
      var word = words[hsh];
      pin.classList.toggle("done", done);
      var w = pin.querySelector(".word");
      if (done) {
        if (word) {
          w.innerHTML = "<b>" + word.charAt(0) + "</b>" + word.slice(1);
        } else {
          w.textContent = "DECODED";
        }
        pin.querySelector(".msg").hidden = false;
        pin.querySelector(".check-this").hidden = true;
      } else {
        w.textContent = w.getAttribute("data-blank");
        pin.querySelector(".msg").hidden = true;
        pin.querySelector(".check-this").hidden = false;
        if (!nextOpen) nextOpen = pin;
      }
      pin.classList.toggle("next", false);
      if (justSolved && justSolved === hsh) {
        pin.classList.add("pinned");
        setTimeout(function () { pin.classList.remove("pinned"); }, 900);
      }
    });
    if (nextOpen) nextOpen.classList.add("next");

    // passphrase tiles
    var filled = 0;
    board.querySelectorAll(".tile").forEach(function (t) {
      var hsh = t.getAttribute("data-h");
      var word = words[hsh];
      var done = solved.indexOf(hsh) !== -1;
      var letter = t.querySelector("b");
      if (done && word) { letter.textContent = word.charAt(0); filled++; }
      else if (done) { letter.textContent = "✓"; filled++; }
      else { letter.textContent = "?"; }
      t.classList.toggle("done", done);
    });
    var note = board.querySelector(".phrase-status");
    var total = board.querySelectorAll(".tile").length;
    if (note) {
      note.textContent = filled === total
        ? "All " + total + " letters found. Type your passphrase in the Final passphrase box above and close the case!"
        : filled + " of " + total + " letters found.";
    }
  }

  // "Check this clue" jumps to the checker with that file already picked
  board.addEventListener("click", function (e) {
    var btn = e.target.closest(".check-this");
    if (!btn) return;
    var hsh = btn.closest(".pin").getAttribute("data-h");
    var sel = document.getElementById("ep");
    if (sel) {
      sel.value = hsh;
      var card = sel.closest(".card");
      card.scrollIntoView({ behavior: "smooth", block: "center" });
      var input = card.querySelector("input");
      setTimeout(function () { input.focus({ preventScroll: true }); }, 450);
    }
  });

  document.addEventListener("scs:solved", function (e) { render(e.detail && e.detail.hash); });
  render();
})();
